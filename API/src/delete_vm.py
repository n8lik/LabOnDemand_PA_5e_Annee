
import argparse
import sys
import time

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
        timeout=30,
        **kwargs
    )

    if not response.ok:
        print(f"[API {response.status_code}] {response.text}")

    response.raise_for_status()

    if not response.content:
        return None

    return response.json()


def main():
    parser = argparse.ArgumentParser(
        description="Supprimer un équipement GNS3 par son nom"
    )

    parser.add_argument(
        "name",
        nargs="?",
        help="Nom exact de l'équipement à supprimer"
    )

    parser.add_argument(
        "--yes",
        action="store_true",
        help="Supprimer sans confirmation"
    )

    args = parser.parse_args()

    # 1. Rechercher le projet autorisé
    projects = api("GET", "/projects")

    matches = [
        p for p in projects
        if p["name"] == project_name()
    ]

    if len(matches) != 1:
        raise ValueError(
            f"Projet introuvable ou ambigu : {project_name()}"
        )

    project_id = matches[0]["project_id"]

    # 2. Récupérer tous les équipements
    nodes = api(
        "GET",
        f"/projects/{project_id}/nodes"
    )

    if not nodes:
        print("[INFO] Aucun équipement dans le projet.")
        return

    # 3. Afficher les équipements disponibles
    print("\n=== LAB ON DEMAND ===")
    print(f"Projet : {project_name()}\n")

    for index, node in enumerate(nodes, start=1):
        print(
            f"[{index}] {node['name']} "
            f"({node['node_type']}) "
            f"[{node['status']}]"
        )

    # 4. Sélectionner l'équipement
    if args.name:
        name = args.name
    else:
        choice = input(
            "\nNuméro de l'équipement à supprimer : "
        ).strip()

        if not choice.isdigit():
            raise ValueError("Choix invalide.")

        number = int(choice)

        if not 1 <= number <= len(nodes):
            raise ValueError("Numéro inexistant.")

        name = nodes[number - 1]["name"]

    selected = [
        n for n in nodes
        if n["name"] == name
    ]

    if len(selected) != 1:
        raise ValueError(
            f"Équipement introuvable ou nom ambigu : {name}"
        )

    node = selected[0]
    node_id = node["node_id"]

    # 5. Afficher la suppression prévue
    print("\n=== SUPPRESSION ===")
    print(f"Nom     : {node['name']}")
    print(f"Type    : {node['node_type']}")
    print(f"État    : {node['status']}")
    print(f"Node ID : {node_id}")

    if not args.yes:
        confirmation = input(
            "\nConfirmer la suppression ? [oui/N] : "
        ).strip().lower()

        if confirmation != "oui":
            print("[INFO] Suppression annulée.")
            return


    # 6. Arrêter uniquement les équipements qui le nécessitent
    STOP_REQUIRED = {
        "qemu",
        "docker",
        "vpcs",
        "dynamips",
        "iou",
        "virtualbox",
        "vmware",
    }

    if node["node_type"] in STOP_REQUIRED:
        if node["status"] != "stopped":
            print("[INFO] Arrêt de l'équipement...")

            api(
                "POST",
                f"/projects/{project_id}/nodes/{node_id}/stop"
            )

            for _ in range(30):
                current = api(
                    "GET",
                    f"/projects/{project_id}/nodes/{node_id}"
                )

                if current["status"] == "stopped":
                    break

                time.sleep(1)
            else:
                raise RuntimeError(
                    "Arrêt non confirmé : suppression annulée."
                )
    else:
        print(
            f"[INFO] {node['node_type']} : "
            "suppression sans arrêt préalable."
        )

    # 7. Supprimer le nœud
    api(
        "DELETE",
        f"/projects/{project_id}/nodes/{node_id}"
    )

    # 8. Vérifier la suppression
    remaining = api(
        "GET",
        f"/projects/{project_id}/nodes"
    )

    if any(n["node_id"] == node_id for n in remaining):
        raise RuntimeError(
            "L'équipement existe toujours après suppression."
        )

    print(f"\n[OK] Équipement supprimé : {name}")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        RuntimeError,
        requests.RequestException
    ) as error:
        sys.exit(f"[ERREUR] {error}")
