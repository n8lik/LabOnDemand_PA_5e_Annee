from ..imports import environ, requests
from .projects import ensure_project_open


def create_vm_from_template(
    *,
    template_id: str,
    name: str,
    x: int = 0,
    y: int = 0,
) -> dict:
    gns3_api_url = environ["GNS3_API"].rstrip("/")
    project_id = environ["GNS3_PROJECT_ID"]
    ensure_project_open(project_id)
    url = f"{gns3_api_url}/projects/{project_id}/templates/{template_id}"

    response = requests.post(
        url,
        json={"name": name, "x": x, "y": y},
        timeout=15,
    )
    response.raise_for_status()
    return response.json()


def list_templates() -> list[dict[str, str]]:
    gns3_api_url = environ["GNS3_API"].rstrip("/")
    response = requests.get(f"{gns3_api_url}/templates", timeout=15)
    response.raise_for_status()

    return [
        {
            "name": template["name"],
            "template_id": template["template_id"],
            "template_type": template["template_type"],
        }
        for template in response.json()
    ]


def list_vms() -> list[dict]:
    gns3_api_url = environ["GNS3_API"].rstrip("/")
    project_id = environ["GNS3_PROJECT_ID"]
    ensure_project_open(project_id)

    response = requests.get(
        f"{gns3_api_url}/projects/{project_id}/nodes",
        timeout=15,
    )
    response.raise_for_status()

    return [
        {
            "node_id": node["node_id"],
            "name": node["name"],
            "node_type": node["node_type"],
            "status": node.get("status"),
        }
        for node in response.json()
    ]


def delete_vm(node_id: str) -> None:
    gns3_api_url = environ["GNS3_API"].rstrip("/")
    project_id = environ["GNS3_PROJECT_ID"]
    ensure_project_open(project_id)

    response = requests.delete(
        f"{gns3_api_url}/projects/{project_id}/nodes/{node_id}",
        timeout=15,
    )
    response.raise_for_status()


def link_ports(source: dict, destination: dict) -> dict:
    gns3_api_url = environ["GNS3_API"].rstrip("/")
    project_id = environ["GNS3_PROJECT_ID"]
    ensure_project_open(project_id)

    response = requests.post(
        f"{gns3_api_url}/projects/{project_id}/links",
        json={"nodes": [source, destination]},
        timeout=15,
    )
    response.raise_for_status()
    return response.json()


def unlink_ports(link_id: str) -> None:
    gns3_api_url = environ["GNS3_API"].rstrip("/")
    project_id = environ["GNS3_PROJECT_ID"]
    ensure_project_open(project_id)

    response = requests.delete(
        f"{gns3_api_url}/projects/{project_id}/links/{link_id}",
        timeout=15,
    )
    response.raise_for_status()


def set_vm_power(node_id: str, *, start: bool) -> None:
    gns3_api_url = environ["GNS3_API"].rstrip("/")
    project_id = environ["GNS3_PROJECT_ID"]
    ensure_project_open(project_id)

    if start:
        action = "start"
    else:
        action = "stop"

    response = requests.post(
        f"{gns3_api_url}/projects/{project_id}/nodes/{node_id}/{action}",
        json={},
        timeout=30,
    )
    response.raise_for_status()
