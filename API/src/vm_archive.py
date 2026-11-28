"""Sauvegarder l'état persistant d'un nœud QEMU GNS3 dans un JSON."""

import argparse
import base64
import hashlib
import json
import os
import shutil
import stat
import tempfile
from pathlib import Path, PurePosixPath
from uuid import UUID, uuid4
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

import requests

if __package__:
    from .gns3_config import api_url, project_name
else:
    from gns3_config import api_url, project_name

CHUNK = 1024 * 1024
JSON_HEADER = '{"schema_version":1,"format":"gns3-qemu-zip-base64","chunks":[\n'
TIMEOUT = (10, 1800)
DISK_KEYS = tuple(f"hd{letter}_disk_image" for letter in "abcd")


def copy_member(source, destination, member, name):
    parts = PurePosixPath(name).parts
    if not parts or name.startswith("/") or ".." in parts or "\\" in name:
        raise ValueError(f"Chemin d'archive non pris en charge : {name}")
    if stat.S_ISLNK(source.getinfo(member).external_attr >> 16):
        raise ValueError(f"Lien symbolique non portable : {member}")
    with source.open(member) as original, destination.open(name, "w", force_zip64=True) as output:
        shutil.copyfileobj(original, output, CHUNK)


def find_qemu_node(nodes, node_id):
    for node in nodes:
        if node["node_id"] == node_id and node["node_type"] == "qemu":
            return node
    raise ValueError(f"VM QEMU introuvable dans le projet : {node_id}")


def include_images(source, output, properties, members):
    # Un nom unique évite que GNS3 réutilise une image homonyme à l'import.
    image_names = {}
    archive_id = uuid4().hex
    for key, image in properties.items():
        if not key.endswith("image") or not image:
            continue
        if image not in image_names:
            candidates = (f"images/QEMU/{image}", f"images/qemu/{image}")
            member = next((name for name in candidates if name in members), None)
            if member is None or PurePosixPath(image).name != image:
                raise ValueError(f"Image requise absente de l'export : {image}")
            with source.open(member) as disk:
                header = disk.read(20)
            if header.startswith(b"QFI\xfb") and int.from_bytes(header[8:16], "big"):
                raise ValueError(f"L'image {image} dépend elle-même d'une image externe.")
            name = f"lod-{archive_id}-{len(image_names)}{Path(image).suffix}"
            copy_member(source, output, member, f"images/QEMU/{name}")
            image_names[image] = name
        properties[key] = image_names[image]


def archive_vm(source_path, destination_path, node_id):
    with ZipFile(source_path) as source, ZipFile(destination_path, "w", ZIP_DEFLATED) as output:
        project = json.loads(source.read("project.gns3"))
        topology = project["topology"]
        node = find_qemu_node(topology["nodes"], node_id)

        properties = node["properties"]
        disks = [key for key in DISK_KEYS if properties.get(key)]
        if not disks:
            raise ValueError("La VM sélectionnée n'a aucun disque QEMU configuré.")

        members = set(source.namelist())
        prefix = f"project-files/qemu/{node_id}/"
        if properties.get("linked_clone"):
            for key in disks:
                overlay = f"{prefix}{key.removesuffix('_image')}.qcow2"
                if overlay not in members:
                    raise ValueError(f"Disque de travail absent de l'export GNS3 : {overlay}")

        include_images(source, output, properties, members)
        for name in sorted(members):
            if name.startswith(prefix) and not name.endswith("/"):
                copy_member(source, output, name, name)

        # Une restauration d'un disque direct démarre à partir d'un clone privé.
        properties["linked_clone"] = True
        topology.update(nodes=[node], links=[], drawings=[], computes=[])
        project.update(name=f"{node['name']}-restauree", auto_start=False, auto_open=False)
        output.writestr("project.gns3", json.dumps(project, ensure_ascii=False))


def pack_json(archive_path, snapshot_path):
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=snapshot_path.parent, prefix=".lod-")
    try:
        with os.fdopen(descriptor, "w", encoding="ascii") as output, archive_path.open("rb") as archive:
            output.write(JSON_HEADER)
            digest = hashlib.sha256()
            separator = ""
            while chunk := archive.read(CHUNK):
                digest.update(chunk)
                output.write(separator + '"' + base64.b64encode(chunk).decode("ascii") + '"')
                separator = ",\n"
            output.write(f'\n],"sha256":"{digest.hexdigest()}"}}\n')
        os.replace(temporary, snapshot_path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def unpack_json(snapshot_path, archive_path):
    with snapshot_path.open(encoding="ascii") as snapshot, archive_path.open("wb") as archive:
        if snapshot.readline(len(JSON_HEADER) + 1) != JSON_HEADER:
            raise ValueError("Format d'archive JSON inconnu.")
        digest = hashlib.sha256()
        while True:
            line = snapshot.readline(CHUNK * 2)
            if line.startswith('],"sha256":'):
                footer = json.loads("{" + line[2:])
                if footer.get("sha256") != digest.hexdigest() or snapshot.read(1):
                    raise ValueError("Le contrôle SHA-256 de la sauvegarde a échoué.")
                return
            if not line.endswith("\n"):
                raise ValueError("Archive JSON tronquée ou modifiée.")
            chunk = base64.b64decode(json.loads(line.rstrip("\n").removesuffix(",")), validate=True)
            digest.update(chunk)
            archive.write(chunk)


def request_json(method, url, **kwargs):
    response = requests.request(method, url, timeout=TIMEOUT, **kwargs)
    response.raise_for_status()
    return response.json()


def project_url(args):
    if args.project is not None:
        return f"{args.api}/projects/{args.project}"

    name = project_name()
    projects = request_json("GET", f"{args.api}/projects")
    matches = [project for project in projects if project["name"] == name]
    if len(matches) != 1:
        raise ValueError(f"Projet introuvable ou ambigu : {name}. Indiquez --project.")
    return f"{args.api}/projects/{matches[0]['project_id']}"


def backup(args, workspace):
    url = project_url(args)
    project = request_json("GET", url)
    nodes = request_json("GET", f"{url}/nodes")
    node = find_qemu_node(nodes, args.node)
    if project["status"] != "closed" and any(
        item.get("status") != "stopped" for item in nodes
    ):
        raise ValueError("Arrêtez proprement les VM et stoppez les nœuds du projet avant l'export.")

    exported = workspace / "project.zip"
    with requests.get(
        f"{url}/export", params={"include_images": "yes", "compression": "zip"},
        stream=True, timeout=TIMEOUT,
    ) as response:
        response.raise_for_status()
        with exported.open("wb") as output:
            for chunk in response.iter_content(CHUNK):
                output.write(chunk)

    isolated = workspace / "vm.zip"
    archive_vm(exported, isolated, args.node)
    pack_json(isolated, args.snapshot)
    print(f"Sauvegarde de {node['name']} : {args.snapshot}")


def restore(args, workspace):
    archive = workspace / "vm.zip"
    unpack_json(args.snapshot, archive)
    with ZipFile(archive) as contents:
        contents.getinfo("project.gns3")

    computes = request_json("GET", f"{args.api}/computes")
    if {compute["compute_id"] for compute in computes} != {"local"}:
        raise ValueError("La restauration est prévue pour un serveur avec le compute local seul.")

    project_id = uuid4()
    with archive.open("rb") as payload:
        project = request_json(
            "POST", f"{args.api}/projects/{project_id}/import", data=payload,
            headers={"Content-Type": "application/octet-stream"},
        )
    print(f"Projet restauré : {project['name']} ({project_id})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", help="Remplacer l’adresse GNS3 du .env")
    commands = parser.add_subparsers(dest="action", required=True)
    save = commands.add_parser("backup")
    save.add_argument("--project", type=UUID, help="UUID d’un autre projet que celui du .env")
    save.add_argument("--node", type=lambda value: str(UUID(value)), required=True)
    save.set_defaults(handler=backup)
    load = commands.add_parser("restore")
    load.set_defaults(handler=restore)
    for command in (save, load):
        command.add_argument("--snapshot", type=Path, required=True)
    args = parser.parse_args()
    args.api = args.api.rstrip("/") if args.api else api_url()
    try:
        if args.action == "backup":
            args.snapshot.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(
            prefix=".lod-gns3-", dir=args.snapshot.parent
        ) as temporary:
            args.handler(args, Path(temporary))
    except (OSError, ValueError, KeyError, BadZipFile, requests.RequestException) as error:
        parser.exit(1, f"Erreur : {error}\n")


if __name__ == "__main__":
    main()
