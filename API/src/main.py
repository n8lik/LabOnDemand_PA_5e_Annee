"""API HTTP locale pour piloter les nœuds et les sauvegardes du lab."""

import tempfile
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from types import SimpleNamespace
from typing import Literal
from uuid import UUID

import requests
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from . import vm_archive
from .create_vm import api
from .gns3_config import api_url, project_name
from .link_vm import connect_ports
from .menu import ROOT

EXPORTS = ROOT / "Saves" / "Exports"
LAB_LOCK = Lock()
VM_TYPES = {"qemu", "virtualbox", "vmware", "docker", "iou", "dynamips"}

app = FastAPI(title="Lab on Demand", docs_url="/api/docs", openapi_url="/api/openapi.json",
              redoc_url=None, swagger_ui_oauth2_redirect_url="/api/docs/oauth2-redirect")


@app.exception_handler(requests.RequestException)
def gns3_error(_: Request, error: requests.RequestException):
    status = error.response.status_code if error.response is not None else 502
    message = {
        404: "Nœud, projet ou template introuvable dans GNS3.",
        409: "GNS3 a refusé l’opération dans cet état.",
    }
    return JSONResponse({"detail": message.get(status, "GNS3 est inaccessible ou a refusé la requête.")},
                        status_code=status if status in message else 502)


@app.exception_handler(ValueError)
def invalid_operation(_: Request, error: ValueError):
    return JSONResponse({"detail": str(error)}, status_code=409)


class NewNode(BaseModel):
    name: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9_. -]*$")
    template_id: UUID


class PowerAction(BaseModel):
    action: Literal["start", "stop"]


class LinkEndpoint(BaseModel):
    node_id: UUID
    port: str = Field(min_length=1, max_length=128)


class NewLink(BaseModel):
    source: LinkEndpoint
    destination: LinkEndpoint


def project_path():
    projects = [p for p in api("GET", "/projects") if p["name"] == project_name()]
    if len(projects) != 1:
        raise ValueError("Projet GNS3 introuvable ou ambigu.")
    return f"/projects/{projects[0]['project_id']}"


def open_project(path):
    if api("GET", path)["status"] == "closed":
        api("POST", path + "/open")


def node_summary(node):
    return {
        "id": node["node_id"], "name": node["name"], "type": node["node_type"],
        "status": node.get("status", "stopped"), "console": node.get("console"),
        "ports": [port["name"] for port in node.get("ports", [])],
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/nodes")
def nodes():
    topology = api("GET", project_path() + "/nodes")
    return {
        "project": project_name(),
        "items": [node_summary(node) for node in sorted(topology, key=lambda node: node["name"].casefold())
                  if node["node_type"] in VM_TYPES],
    }


@app.get("/api/v1/templates")
def templates():
    return [{"id": t["template_id"], "name": t["name"], "type": t["template_type"]}
            for t in sorted(api("GET", "/templates"), key=lambda t: t["name"].casefold())
            if t["template_type"] in VM_TYPES and not t.get("builtin")]


@app.post("/api/v1/nodes", status_code=201)
def create_node(payload: NewNode):
    with LAB_LOCK:
        project = project_path()
        known = templates()
        if not any(item["id"] == str(payload.template_id) for item in known):
            raise HTTPException(status_code=404, detail="Template de VM introuvable.")
        items = api("GET", project + "/nodes")
        name = payload.name.strip()
        if any(item["name"].casefold() == name.casefold() for item in items):
            raise HTTPException(status_code=409, detail="Une VM porte déjà ce nom dans le projet.")
        open_project(project)
        index = len(items)
        node = api("POST", f"{project}/templates/{payload.template_id}",
                   json={"name": name, "x": (index % 6) * 160, "y": (index // 6) * 120})
        return node_summary(node)


@app.post("/api/v1/nodes/{node_id}/power")
def set_power(node_id: UUID, payload: PowerAction):
    with LAB_LOCK:
        project = project_path()
        path = f"{project}/nodes/{node_id}"
        node = api("GET", path)
        if node["node_type"] not in VM_TYPES:
            raise HTTPException(status_code=409, detail="Ce nœud n’est pas une VM.")
        desired = "started" if payload.action == "start" else "stopped"
        if node.get("status", "stopped") != desired:
            open_project(project)
            api("POST", path + "/" + payload.action)
            node = api("GET", path)
        return node_summary(node)


@app.get("/api/v1/topology")
def topology():
    return [node_summary(node) for node in api("GET", project_path() + "/nodes")]


@app.delete("/api/v1/nodes/{node_id}", status_code=204)
def delete_node(node_id: UUID):
    with LAB_LOCK:
        path = f"{project_path()}/nodes/{node_id}"
        node = api("GET", path)
        if node.get("status") != "stopped":
            raise HTTPException(status_code=409, detail="Arrête cet équipement avant de le supprimer.")
        api("DELETE", path)


@app.post("/api/v1/links", status_code=201)
def create_link(payload: NewLink):
    with LAB_LOCK:
        project = project_path()
        nodes = {node["node_id"]: node for node in api("GET", project + "/nodes")}
        source = nodes.get(str(payload.source.node_id))
        destination = nodes.get(str(payload.destination.node_id))
        if source is None or destination is None:
            raise HTTPException(status_code=404, detail="Équipement introuvable dans le projet.")
        open_project(project)
        return connect_ports(
            api, project, source, payload.source.port, destination, payload.destination.port,
        )


@app.post("/api/v1/nodes/{node_id}/exports", status_code=201)
def export_node(node_id: UUID):
    with LAB_LOCK:
        project = project_path()
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        EXPORTS.mkdir(parents=True, exist_ok=True)
        destination = EXPORTS / f"{node_id}-{stamp}.json"
        with tempfile.TemporaryDirectory(prefix=".lod-export-", dir=EXPORTS) as stage:
            vm_archive.backup(SimpleNamespace(
                api=api_url(), project=project.rsplit("/", 1)[-1],
                node=str(node_id), snapshot=destination,
            ), Path(stage))
        return {"filename": destination.name}
