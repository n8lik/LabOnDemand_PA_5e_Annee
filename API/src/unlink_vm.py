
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
            f"Équipement '{name}' introuvable ou nom ambigu."
        )

    return matches[0]


def find_port(node, interface):
    for port in node.get("ports", []):
        if port["name"].lower() == interface.lower():
            return (
                node["node_id"],
                port["adapter_number"],
                port["port_number"]
            )

    raise ValueError(
        f"Interface '{interface}' introuvable sur {node['name']}."
    )


def main():
    parser = argparse.ArgumentParser(
        description="Supprimer un lien GNS3 entre deux équipements"
    )

    parser.add_argument("vm1")
    parser.add_argument("port1")
    parser.add_argument("vm2")
    parser.add_argument("port2")

    parser.add_argument(
        "--yes",
        action="store_true",
        help="Supprimer sans confirmation"
    )

    args = parser.parse_args()

    # Récupérer le projet de test
    projects = api("GET", "/projects")

    project = next(
        (p for p in projects if p["name"] == project_name()),
        None
    )

    if project is None:
        raise ValueError(
            f"Projet introuvable : {project_name()}"
        )

    project_id = project["project_id"]

    # Charger les équipements et les liens
    nodes = api("GET", f"/projects/{project_id}/nodes")
    links = api("GET", f"/projects/{project_id}/links")

    node1 = find_node(nodes, args.vm1)
    node2 = find_node(nodes, args.vm2)

    endpoint1 = find_port(node1, args.port1)
    endpoint2 = find_port(node2, args.port2)

    # Retrouver le lien exact, indépendamment du sens
    matches = []

    for link in links:
        endpoints = {
            (
                e["node_id"],
                e["adapter_number"],
                e["port_number"]
            )
            for e in link["nodes"]
        }

        if endpoints == {endpoint1, endpoint2}:
            matches.append(link)

    if not matches:
        raise ValueError(
            "Aucun lien trouvé entre ces deux interfaces."
        )

    if len(matches) > 1:
        raise ValueError(
            "Plusieurs liens correspondent : suppression annulée."
        )

    link = matches[0]
    link_id = link["link_id"]

    print("\n=== Suppression d'un lien GNS3 ===")
    print(f"Projet  : {project_name()}")
    print(f"Lien    : {args.vm1}:{args.port1} "
          f"<--> {args.vm2}:{args.port2}")
    print(f"Link ID : {link_id}")

    if not args.yes:
        confirmation = input(
            "\nSupprimer ce lien ? [oui/N] : "
        )

        if confirmation.strip().lower() != "oui":
            print("[INFO] Suppression annulée.")
            return

    # Supprimer uniquement le lien
    api(
        "DELETE",
        f"/projects/{project_id}/links/{link_id}"
    )

    # Vérifier que le lien a disparu
    remaining = api(
        "GET",
        f"/projects/{project_id}/links"
    )

    if any(l["link_id"] == link_id for l in remaining):
        raise RuntimeError(
            "Le lien apparaît toujours dans GNS3."
        )

    print("[OK] Lien supprimé avec succès.")
    print("[OK] Les équipements ont été conservés.")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        RuntimeError,
        requests.RequestException
    ) as error:
        sys.exit(f"[ERREUR] {error}")
