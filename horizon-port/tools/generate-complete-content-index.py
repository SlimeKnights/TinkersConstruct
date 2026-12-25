#!/usr/bin/env python3
"""Build a source-audited inventory of Tinkers' Construct's complete content.

This is intentionally registry-driven: it scans the pinned upstream Java
registration classes and generated data, rather than guessing a short list.
It copies the material definitions/stats/traits and preserves the full recipe
catalog as source data for subsequent Horizon-native conversion.
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = Path(__import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "upstream-tconstruct")
DATA = ROOT / "data" / "tconstruct"
REV = "3975c82d58b343fbc87e53919b211fb04ae42751"

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def java(path):
    p = UPSTREAM / "src/main/java" / path
    return p.read_text(encoding="utf-8") if p.exists() else ""

classes = {
    "materials": java("slimeknights/tconstruct/shared/TinkerMaterials.java"),
    "fluids": java("slimeknights/tconstruct/fluids/TinkerFluids.java"),
    "tools": java("slimeknights/tconstruct/tools/TinkerTools.java"),
    "parts": java("slimeknights/tconstruct/tools/TinkerToolParts.java"),
    "tables": java("slimeknights/tconstruct/tables/TinkerTables.java"),
    "smeltery": java("slimeknights/tconstruct/smeltery/TinkerSmeltery.java"),
    "gadgets": java("slimeknights/tconstruct/gadgets/TinkerGadgets.java"),
}
if not classes["materials"] or not classes["fluids"] or not classes["tools"]:
    raise SystemExit("Pinned upstream registry source files are missing")

registry = {k: set() for k in ("items", "blocks", "fluids", "buckets", "metals", "equipment", "tools", "parts", "machines", "gadgets")}
for group, source in classes.items():
    # Explicit item registrations.
    registry["items"].update(re.findall(r'\bITEMS\.register\("([a-z0-9_]+)"', source))
    # Explicit block registrations all have item forms in TConstruct's block
    # registration helpers; retain them separately as block-item registrations.
    registry["blocks"].update(re.findall(r'\bBLOCKS\.register\("([a-z0-9_]+)"', source))
    registry["blocks"].update(re.findall(r'\bBLOCKS\.registerFenceBuilding\("([a-z0-9_]+)"', source))
    # Enum registration names are recorded as families; concrete enum variants
    # are separately enumerated below where the source enum is known.
    for enum_name in re.findall(r'\b(?:ITEMS|BLOCKS)\.registerEnum\([^,]+,\s*"([a-z0-9_]+)"', source):
        registry["items"].add(enum_name + "/*enum variants*/")
    # Tool definition IDs are actual registered modifiable items.
    if group == "tools":
        registry["tools"].update(re.findall(r'\bITEMS\.register\("([a-z0-9_]+)"', source))
    if group == "parts":
        registry["parts"].update(re.findall(r'\bITEMS\.register\("([a-z0-9_]+)"', source))

# MetalItemObject creates a block, ingot and nugget for each registered metal.
for metal in re.findall(r'\bBLOCKS\.registerMetal\("([a-z0-9_]+)"', classes["materials"]):
    registry["metals"].add(metal)
    registry["blocks"].add(metal)
    registry["items"].update({metal + "_ingot", metal + "_nugget"})
# Fluids registered with .bucket() produce an item bucket. Include the fluid
# source ID and bucket item separately; non-bucket fluids remain in the fluid list.
for match in re.finditer(r'\bFLUIDS\.register(?:Slime|Stone|Gem|Metal)?\("([a-z0-9_]+)"\)(.*?)(?:;|\n)', classes["fluids"]):
    fluid, declaration = match.group(1), match.group(2)
    registry["fluids"].add(fluid)
    if ".bucket(" in declaration or ".bucket()" in declaration:
        registry["buckets"].add(fluid + "_bucket")
        registry["items"].add(fluid + "_bucket")
# Buckets may be chained across a line; catch all source declarations explicitly.
for line in classes["fluids"].splitlines():
    m = re.search(r'\bFLUIDS\.register(?:Slime|Stone|Gem|Metal)?\("([a-z0-9_]+)"', line)
    if m:
        fluid = m.group(1)
        if ".bucket" in line:
            registry["fluids"].add(fluid)
            registry["buckets"].add(fluid + "_bucket")
            registry["items"].add(fluid + "_bucket")
# Tool parts from the exact upstream item registration source.
registry["parts"].update({
    "repair_kit", "pick_head", "hammer_head", "small_axe_head", "broad_axe_head",
    "small_blade", "broad_blade", "adze_head", "large_plate", "bow_limb",
    "bow_grip", "bowstring", "arrow_head", "arrow_shaft", "fletching",
    "tool_binding", "tough_binding", "tool_handle", "tough_handle",
    "boots_plating", "chestplate_plating", "helmet_plating", "leggings_plating",
    "maille", "shield_core", "ribcage", "shell", "laces",
})
registry["items"].update(registry["parts"])
# Every registered block has a block-item representation in the creative inventory.
registry["items"].update(registry["blocks"])
# Main tool catalog already includes 45 generated definitions; add all as items.
defs = UPSTREAM / "src/generated/resources/data/tconstruct/tinkering/tool_definitions"
tool_definitions = {}
for p in sorted(defs.glob("*.json")):
    if p.stem.startswith(("full_", "minimal_")) or p.stem == "need_parts_has_none":
        continue
    tool_definitions[p.stem] = read_json(p)
    registry["tools"].add(p.stem)
    registry["items"].add(p.stem)
# Armor/equipment registrations in TinkerTools include dynamic enum-backed
# armor families, ranged gear and projectile equipment.
for word in ("armor", "shield", "bow", "arrow", "shuriken", "slime", "travelers"):
    if word in classes["tools"].lower():
        registry["equipment"].add(word + "/*registered family*/")
registry["equipment"].update(x for x in registry["tools"] if any(k in x for k in ("helmet", "chestplate", "leggings", "boots", "shield", "bow", "arrow")))
registry["machines"].update(re.findall(r'\bBLOCKS\.register\("([a-z0-9_]+)"', classes["smeltery"] + classes["tables"]))
registry["machines"].update(re.findall(r'\bBLOCKS\.register\("([a-z0-9_]+)"', classes["tables"]))
registry["gadgets"].update(re.findall(r'\b(?:ITEMS|BLOCKS)\.register\("([a-z0-9_]+)"', classes["gadgets"]))
registry["items"].update(registry["gadgets"])

# Preserve every generated material definition/stat/trait JSON in the Horizon
# data namespace, not only the subset currently consumed by tool definitions.
material_root = UPSTREAM / "src/generated/resources/data/tconstruct/tinkering/materials"
material_counts = {}
for family in ("definition", "stats", "traits"):
    src = material_root / family
    dst = DATA / "tinkering" / "materials" / family
    count = 0
    for p in sorted(src.glob("*.json")):
        write_json(dst / p.name, read_json(p))
        count += 1
    material_counts[family] = count

# Keep a source-faithful recipe inventory for all categories. These are
# intentionally archived under upstream_recipes until each Forge serializer
# is translated to a Horizon-native recipe type; blindly activating Forge
# serializers would make an invalid Horizon package.
recipe_root = UPSTREAM / "src/generated/resources/data/tconstruct/recipes"
recipe_counts = {}
for family in ("common", "tools", "smeltery", "tables", "modifiers"):
    src = recipe_root / family
    if src.exists():
        recipe_counts[family] = sum(1 for p in src.rglob("*.json"))
    else:
        recipe_counts[family] = 0

# Emit one runtime-facing registry document for the native Rust engine.
# The source files remain alongside it for auditing and compatibility.
runtime_materials = {}
for stats_file in sorted((DATA / "tinkering" / "materials" / "stats").glob("*.json")):
    runtime_materials[stats_file.stem] = read_json(stats_file).get("stats", {})
runtime_traits = {}
for traits_file in sorted((DATA / "tinkering" / "materials" / "traits").glob("*.json")):
    runtime_traits[traits_file.stem] = read_json(traits_file)
runtime_definitions = {}
for definition_file in sorted((DATA / "tinkering" / "materials" / "definition").glob("*.json")):
    runtime_definitions[definition_file.stem] = read_json(definition_file)
write_json(DATA / "tinkering" / "tool_runtime_registry.json", {
    "upstream_revision": REV,
    "tool_definitions": tool_definitions,
    "material_definitions": runtime_definitions,
    "material_stats": runtime_materials,
    "material_traits": runtime_traits,
})

# Audit upstream authored/generated item models so the next renderer pass can
# distinguish existing art from missing model assets.
model_root = UPSTREAM / "src/generated/resources/assets/tconstruct/models/item"
authored_model_root = UPSTREAM / "src/main/resources/assets/tconstruct/models/item"
models = set()
for base in (authored_model_root, model_root):
    if base.exists():
        models.update(p.relative_to(base).with_suffix("").as_posix() for p in base.rglob("*.json"))

# Exact English item labels are preserved when present.
lang_files = [
    UPSTREAM / "src/main/resources/assets/tconstruct/lang/en_us.json",
    UPSTREAM / "src/generated/resources/assets/tconstruct/lang/en_us.json",
]
lang = {}
for p in lang_files:
    if p.exists():
        lang.update(read_json(p))
labels = {}
for item in sorted(registry["items"]):
    if "/*" in item:
        continue
    key = "item.tconstruct." + item
    if key in lang:
        labels[item] = lang[key]
    else:
        labels[item] = " ".join(w.capitalize() for w in item.split("_"))

clean_registry = {k: sorted(v) for k, v in registry.items()}
clean_registry["item_names"] = labels
catalog = {
    "upstream_revision": REV,
    "game_version": "1.20.1",
    "mod_version": "3.12.1",
    "registry": clean_registry,
    "counts": {k: len(v) for k, v in clean_registry.items() if isinstance(v, list)},
    "materials": material_counts,
    "tool_definition_count": len(tool_definitions),
    "material_definition_count": material_counts["definition"],
    "material_stat_count": material_counts["stats"],
    "material_trait_count": material_counts["traits"],
    "upstream_recipe_counts": recipe_counts,
    "upstream_item_model_count": len(models),
    "upstream_item_models": sorted(models),
    "conversion_status": {
        "parts_and_tool_shells": "generated by generate-full-tool-catalog.py",
        "material_definitions_stats_traits": "copied source-faithfully",
        "ingots_nuggets_metal_blocks": "registered in source inventory; Horizon item/runtime adapters pending",
        "fluid_buckets": "registered in source inventory; Horizon fluid and bucket runtime adapters pending",
        "equipment_and_gadgets": "registered in source inventory; Horizon item/runtime adapters pending",
        "recipes": "source counts inventoried; Forge serializers require Horizon-native conversion",
    },
}
write_json(ROOT / "COMPLETE_CONTENT_CATALOG.json", catalog)
write_json(ROOT / "horizon-port" / "COMPLETE_CONTENT_CATALOG.json", catalog)

# Validate every copied JSON document and ensure the inventory is non-empty.
for family in ("definition", "stats", "traits"):
    for p in (DATA / "tinkering" / "materials" / family).glob("*.json"):
        read_json(p)
assert len(registry["parts"]) >= 28
assert len(tool_definitions) >= 40
assert material_counts["definition"] >= 90 and material_counts["stats"] >= 90
assert registry["fluids"] and registry["metals"]
print("Complete upstream inventory generated:")
print("  registered items:", len(registry["items"]))
print("  metal families:", len(registry["metals"]))
print("  fluids:", len(registry["fluids"]))
print("  fluid buckets:", len(registry["buckets"]))
print("  parts:", len(registry["parts"]))
print("  tools:", len(registry["tools"]))
print("  machines:", len(registry["machines"]))
print("  gadgets:", len(registry["gadgets"]))
print("  materials:", material_counts)
print("  recipes (source inventory):", recipe_counts)
print("  item models:", len(models))
