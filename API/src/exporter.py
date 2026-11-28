
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Saves" / "Exports"
OUTPUT = SOURCE / "templates"

MASTERS = {
    "CP-MGMT-R82": "CP-MGMT-R82-master.qcow2",
    "CP-GW1-R82": "CP-GW1-R82-master.qcow2",
    "CP-GW2-R82": "CP-GW2-R82-master.qcow2",
}


def read(name):
    return json.loads((SOURCE / name).read_text())


def group(name):
    if name.startswith(("CP-",)):
        return "checkpoint"
    if name.startswith(("F5-",)):
        return "f5"
    if (
        name.startswith(("FortiGate", "FORTI-"))
        or name.startswith("Switch")
        or name in {"PC1", "PC2", "PC3", "PC4"}
    ):
        return "fortinet"
    raise ValueError(f"Équipement non classé : {name}")


def main():
    nodes = read("nodes.json")
    links = read("links.json")
    templates = read("templates.json")

    known_templates = {
        t["template_id"] for t in templates
    }

    by_id = {n["node_id"]: n for n in nodes}
    result = {
        k: {"schema_version": 1, "name": k,
            "nodes": [], "links": []}
        for k in ("fortinet", "checkpoint", "f5")
    }

    for node in nodes:
        name = node["name"]
        family = group(name)

        props = dict(node.get("properties") or {})

        # Ne jamais recopier l'adresse MAC d'origine.
        props.pop("mac_address", None)

        # Images autonomes préparées depuis Gaia.
        if name in MASTERS:
            props["hda_disk_image"] = MASTERS[name]
            props.pop("hda_disk_image_md5sum", None)

        template_id = node.get("template_id")
        if template_id not in known_templates:
            template_id = None

        record = {
            "id": name,
            "type": node["node_type"],
            "template_id": template_id,
            "x": node["x"],
            "y": node["y"],
            "symbol": node.get("symbol"),
            "properties": props,
        }

        if node["node_type"] == "cloud":
            record["requires_host_mapping"] = True

        result[family]["nodes"].append(record)

    for link in links:
        endpoints = link["nodes"]
        if len(endpoints) != 2:
            raise ValueError("Lien non binaire")

        a, b = endpoints
        if a["node_id"] not in by_id or b["node_id"] not in by_id:
            raise ValueError("Lien vers un nœud inconnu")

        na = by_id[a["node_id"]]["name"]
        nb = by_id[b["node_id"]]["name"]

        family = group(na)
        if group(nb) != family:
            raise ValueError(f"Lien entre deux labs : {na}, {nb}")

        result[family]["links"].append({
            "from": {
                "node": na,
                "adapter": a["adapter_number"],
                "port": a["port_number"]
            },
            "to": {
                "node": nb,
                "adapter": b["adapter_number"],
                "port": b["port_number"]
            }
        })

    OUTPUT.mkdir(exist_ok=True)

    expected = {
        "fortinet": (11, 12),
        "checkpoint": (12, 13),
        "f5": (11, 14),
    }

    for family, lab in result.items():
        counts = (len(lab["nodes"]), len(lab["links"]))
        if counts != expected[family]:
            raise ValueError(
                f"{family}: {counts} != {expected[family]}"
            )

        path = OUTPUT / f"{family}.json"
        path.write_text(json.dumps(lab, indent=2))
        print(f"[OK] {family}: {counts[0]} nœuds, "
              f"{counts[1]} liens -> {path}")


if __name__ == "__main__":
    main()
