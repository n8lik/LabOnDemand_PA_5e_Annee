
import re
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
        timeout=30,
        **kwargs
    )
    response.raise_for_status()
    return response.json() if response.content else None


def next_name(nodes, prefix):
    pattern = re.compile(rf"^{re.escape(prefix)}-(\d+)$")

    used = {
        int(match.group(1))
        for node in nodes
        if (match := pattern.fullmatch(node["name"]))
    }

    number = 1
    while number in used:
        number += 1

    return f"{prefix}-{number:02d}", number


def main():
    # 1. Récupérer les templates directement depuis GNS3
    templates = api("GET", "/templates")

    if not templates:
        sys.exit("[ERREUR] Aucun template disponible.")

    templates = sorted(
        templates,
        key=lambda t: t["name"].lower()
    )

    print("\n=== LAB ON DEMAND ===")
    print("Templates GNS3 disponibles :\n")

    for index, template in enumerate(templates, start=1):
        print(
            f"[{index}] {template['name']} "
            f"({template['template_type']})"
        )

    # 2. Choix utilisateur
    try:
        choice = int(input("\nChoisissez un template : "))
    except ValueError:
        sys.exit("[ERREUR] Entrez un nombre valide.")

    if not 1 <= choice <= len(templates):
        sys.exit("[ERREUR] Numéro de template invalide.")

    selected = templates[choice - 1]

    # 3. Rechercher ou créer le projet
    projects = api("GET", "/projects")

    project = next(
        (p for p in projects if p["name"] == project_name()),
        None
    )

    if project is None:
        project = api(
            "POST",
            "/projects",
            json={"name": project_name()}
        )

    project_id = project["project_id"]

    # 4. Choisir un nom unique
    nodes = api("GET", f"/projects/{project_id}/nodes")

    prefix = {
        "FortiGate": "FGT",
        "Check Point R82 Security Gateway": "CP-GW",
        "Check Point R82 Security Management": "CP-MGMT",
        "Ethernet switch": "SW",
        "VPCS": "PC",
        "Cloud": "CLOUD",
        "NAT": "NAT",
    }.get(
        selected["name"],
        re.sub(
            r"[^A-Z0-9]+", "-",
            selected["name"].upper()
        ).strip("-")
    )

    name, number = next_name(nodes, prefix)

   
    # 5. Créer le nœud selon son type
    if selected.get("builtin", False):
        node = api(
            "POST",
            f"/projects/{project_id}/nodes",
            json={
                "name": name,
                "compute_id": "local",
                "node_type": selected["template_type"],
                "symbol": selected.get("symbol"),
                "x": ((number - 1) % 6) * 160,
                "y": ((number - 1) // 6) * 120,
            }
        )
    else:
        node = api(
            "POST",
            f"/projects/{project_id}/templates/"
            f"{selected['template_id']}",
            json={
                "name": name,
                "x": ((number - 1) % 6) * 160,
                "y": ((number - 1) // 6) * 120,
            }
        )

    print("\n=== RÉSULTAT ===")
    print(f"[OK] Équipement : {name}")
    print(f"[OK] Type : {selected['name']}")
    print(f"[OK] Node ID : {node['node_id']}")
    print(f"[OK] Projet : {project_name()}")
    print("[INFO] Équipement non démarré.")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as error:
        sys.exit(f"[ERREUR API] {error}")
