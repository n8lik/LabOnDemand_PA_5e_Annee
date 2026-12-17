from ..imports import environ, requests


def ensure_project_open(project_id: str) -> None:
    gns3_api_url = environ["GNS3_API"].rstrip("/")
    url = f"{gns3_api_url}/projects/{project_id}"

    response = requests.get(url, timeout=15)
    response.raise_for_status()

    if response.json()["status"] == "closed":
        response = requests.post(f"{url}/open", timeout=30)
        response.raise_for_status()
