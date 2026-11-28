
import argparse
import sys
import requests

if __package__:
    from .gns3_config import api_url, project_name
else:
    from gns3_config import api_url, project_name

session = requests.Session()


def api(method, path, **kwargs):
    response = session.request(
        method,
        f"{api_url()}{path}",
        timeout=15,
        **kwargs
    )
    response.raise_for_status()
    return response.json() if response.content else None


def find_node(nodes, name):
    matches = [n for n in nodes if n["name"] == name]

    if len(matches) != 1:
        raise ValueError(
            f"Le nom '{name}' correspond à "
            f"{len(matches)} équipement(s)"
        )

    return matches[0]


def find_port(node, interface):
    # On utilise les ports réellement exposés par GNS3.
    ports = node.get("ports", [])

    for port in ports:
        if port["name"].lower() == interface.lower():
            return {
                "node_id": node["node_id"],
                "adapter_number": port["adapter_number"],
                "port_number": port["port_number"]
            }

    available = ", ".join(p["name"] for p in ports)

    raise ValueError(
        f"Interface '{interface}' absente sur {node['name']}.\n"
        f"Interfaces disponibles : {available}"
    )


def connect_ports(request, project, node1, port1, node2, port2):
    if node1["node_id"] == node2["node_id"]:
        raise ValueError("Les deux équipements doivent être différents.")
    links = request("GET", f"{project}/links")
    endpoint1 = find_port(node1, port1)
    endpoint2 = find_port(node2, port2)

    # Vérifier que les ports sont libres
    occupied = {
        (
            endpoint["node_id"],
            endpoint["adapter_number"],
            endpoint["port_number"]
        )
        for link in links
        for endpoint in link["nodes"]
    }

    for endpoint in (endpoint1, endpoint2):
        key = (
            endpoint["node_id"],
            endpoint["adapter_number"],
            endpoint["port_number"]
        )

        if key in occupied:
            raise ValueError(
                f"Interface déjà utilisée : {key}"
            )

    # Création du lien
    return request(
        "POST",
        f"{project}/links",
        json={
            "nodes": [endpoint1, endpoint2]
        }
    )

def main():
    parser = argparse.ArgumentParser(
        description="Créer un lien entre deux équipements GNS3"
    )
    parser.add_argument("vm1")
    parser.add_argument("port1")
    parser.add_argument("vm2")
    parser.add_argument("port2")
    args = parser.parse_args()

    if args.vm1 == args.vm2:
        raise ValueError("Les deux VM doivent être différentes")

    # Récupérer notre projet de test
    projects = api("GET", "/projects")

    project = next(
        (p for p in projects if p["name"] == project_name()),
        None
    )

    if project is None:
        raise ValueError("Projet de test introuvable")

    project_id = project["project_id"]

    # Récupérer les équipements et liens
    nodes = api("GET", f"/projects/{project_id}/nodes")

    node1 = find_node(nodes, args.vm1)
    node2 = find_node(nodes, args.vm2)

    result = connect_ports(api, f"/projects/{project_id}", node1, args.port1, node2, args.port2)

    print("[OK] Lien créé !")
    print(f"{args.vm1}:{args.port1} "
          f"<--> {args.vm2}:{args.port2}")
    print(f"Link ID : {result['link_id']}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, requests.RequestException) as error:
        sys.exit(f"[ERREUR] {error}")
