#!/usr/bin/env python3
"""Adapt the pinned upstream Gold material data into Horizon's data tree.

Gold is a vanilla-sourced Tinkers' material, not a new ore/block. Upstream
3.12.1 only assigns it armor/maille/repair-kit/skull stats; it does not define
gold tool-head stats. Original material and texture assets are imported by
import-upstream-assets.sh before this script runs.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "tconstruct"
ASSETS = ROOT / "assets" / "tconstruct"

definition = {"craftable": False, "hidden": False, "sortOrder": 25, "tier": 2}
stats = {
    "stats": {
        "tconstruct:maille": {},
        "tconstruct:plating_boots": {"armor": 1.0, "durability": 91},
        "tconstruct:plating_chestplate": {"armor": 4.0, "durability": 112},
        "tconstruct:plating_helmet": {"armor": 1.0, "durability": 77},
        "tconstruct:plating_leggings": {"armor": 3.0, "durability": 105},
        "tconstruct:plating_shield": {"durability": 126},
        "tconstruct:skull": {"durability": 125},
    }
}
traits = {
    "perStat": {
        "tconstruct:armor": [
            {"level": 1, "name": "tconstruct:golden"},
            {"level": 1, "name": "tconstruct:magic_protection"},
        ],
        "tconstruct:plating_shield": [
            {"level": 1, "name": "tconstruct:magic_protection"}
        ],
        "tconstruct:skull": [
            {"level": 1, "name": "tconstruct:chrysophilite"},
            {"level": 1, "name": "tconstruct:piglin_disguise"},
        ],
    }
}
def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")

write(DATA / "tinkering/materials/definition/gold.json", definition)
write(DATA / "tinkering/materials/stats/gold.json", stats)
write(DATA / "tinkering/materials/traits/gold.json", traits)

# The material's palette/generator definition and all Gold-specific original
# sprites are copied from the pinned upstream asset tree by the importer.
required = [
    ASSETS / "tinkering/materials/gold.json",
    ASSETS / "textures/item/tool/parts/maille_tconstruct_gold.png",
    ASSETS / "textures/item/tool/parts/repair_kit_tconstruct_gold.png",
    ASSETS / "textures/item/tool/armor/plate/helmet/plating_tconstruct_gold.png",
    ASSETS / "textures/item/tool/armor/plate/chestplate/plating_tconstruct_gold.png",
    ASSETS / "textures/item/tool/armor/plate/leggings/plating_tconstruct_gold.png",
    ASSETS / "textures/item/tool/armor/plate/boots/plating_tconstruct_gold.png",
    ASSETS / "textures/item/tool/armor/plate/shield/plating_tconstruct_gold.png",
    ASSETS / "textures/item/tool/armor/slime/helmet/skull_tconstruct_gold.png",
]
missing = [str(p.relative_to(ROOT)) for p in required if not p.is_file()]
if missing:
    raise SystemExit("Missing imported upstream Gold assets:\n" + "\n".join(missing))

# Check the original palette and the generated Horizon material records.
json.loads((ASSETS / "tinkering/materials/gold.json").read_text(encoding="utf-8"))
for p in (DATA / "tinkering/materials").rglob("gold.json"):
    json.loads(p.read_text(encoding="utf-8"))
print("Gold material adapted: definition, armor/maille/skull stats, traits, and 9 upstream asset checks.")
print("No Gold ore/blockstate or hand-tool head stats are generated: upstream TConstruct 3.12.1 defines none.")
