#!/usr/bin/env python3
"""Generate the complete upstream TConstruct tool/part registry inventory.

This pass deliberately preserves the pinned upstream tool-definition files and
all imported authored textures. It creates Horizon registry entries for every
tool definition and every part referenced by those definitions, rather than
maintaining a hand-written partial list. Horizon-specific render/recipe/runtime
adapters remain separate work because upstream uses Forge/Mantle dynamic
material models and recipe serializers.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream-tconstruct")
DEFS = UPSTREAM / "src/generated/resources/data/tconstruct/tinkering/tool_definitions"
DATA = ROOT / "data/tconstruct"
ASSETS = ROOT / "assets/tconstruct"

def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def item_id(value):
    if isinstance(value, str):
        return value.split(":", 1)[-1]
    if isinstance(value, dict) and isinstance(value.get("item"), str):
        return value["item"].split(":", 1)[-1]
    return None

def title(identifier):
    return " ".join(word.capitalize() for word in identifier.split("_"))

# Every authored tool definition is included; test fixtures are excluded.
tool_defs = {}
for path in sorted(DEFS.glob("*.json")):
    if path.stem.startswith("full_") or path.stem.startswith("minimal_") or path.stem == "need_parts_has_none":
        continue
    tool_defs[path.stem] = json.loads(path.read_text(encoding="utf-8"))

parts = set()
for name, definition in tool_defs.items():
    for module in definition.get("modules", []):
        if module.get("type") == "tconstruct:part_stats":
            parts.update(x for x in (item_id(v) for v in module.get("parts", [])) if x)
        if module.get("type") == "tconstruct:tool_parts":
            parts.update(x for x in (item_id(v) for v in module.get("parts", [])) if x)

# Preserve existing exact part IDs from the previous catalog while upstream
# tool definitions supply the canonical parts used by craftable tools.
parts.update({"repair_kit", "helmet_plating", "chestplate_plating", "leggings_plating",
              "boots_plating", "maille", "laces", "shell", "ribcage", "shield_core"})

# Use vanilla item templates only as a safe registry fallback. The original
# per-material TConstruct sprites remain imported; Horizon material-aware
# rendering is not falsely simulated by these fallback item models.
def template_for(identifier):
    low = identifier
    if any(x in low for x in ("bow", "string", "lace", "handle", "shaft", "grip", "limb")):
        return "minecraft:stick"
    if any(x in low for x in ("fletching", "feather")):
        return "minecraft:feather"
    if any(x in low for x in ("arrow", "binding", "maille")):
        return "minecraft:iron_nugget"
    if "repair_kit" in low:
        return "minecraft:iron_ingot"
    if any(x in low for x in ("ribcage", "shell")):
        return "minecraft:bone" if "ribcage" in low else "minecraft:turtle_scute"
    return "minecraft:iron_ingot"

# Tool item templates are only placeholders until their native multi-part
# renderers are wired. Their original model JSON/texture trees are retained.
tool_templates = {
    "pickaxe": "minecraft:iron_pickaxe", "broad_axe": "minecraft:iron_axe",
    "cleaver": "minecraft:iron_sword", "crossbow": "minecraft:crossbow",
    "dagger": "minecraft:iron_sword", "earth_staff": "minecraft:stick",
    "ender_staff": "minecraft:stick", "excavator": "minecraft:iron_shovel",
    "fishing_rod": "minecraft:fishing_rod", "flint_and_brick": "minecraft:flint_and_steel",
    "hand_axe": "minecraft:iron_axe", "ichor_staff": "minecraft:stick",
    "javelin": "minecraft:trident", "kama": "minecraft:iron_hoe",
    "longbow": "minecraft:bow", "mattock": "minecraft:iron_hoe",
    "melting_pan": "minecraft:iron_sword", "minotaur_axe": "minecraft:iron_axe",
    "pickadze": "minecraft:iron_pickaxe", "scythe": "minecraft:iron_hoe",
    "shuriken": "minecraft:snowball", "sky_staff": "minecraft:stick",
    "sledge_hammer": "minecraft:iron_pickaxe", "swasher": "minecraft:iron_sword",
    "sword": "minecraft:iron_sword", "throwing_axe": "minecraft:iron_axe",
    "vein_hammer": "minecraft:iron_pickaxe", "war_pick": "minecraft:iron_pickaxe",
    "battlesign": "minecraft:shield",
    "plate_boots": "minecraft:iron_boots", "plate_chestplate": "minecraft:iron_chestplate",
    "plate_helmet": "minecraft:iron_helmet", "plate_leggings": "minecraft:iron_leggings",
    "plate_shield": "minecraft:shield", "slime_boots": "minecraft:leather_boots",
    "slime_chestplate": "minecraft:leather_chestplate", "slime_helmet": "minecraft:leather_helmet",
    "slime_leggings": "minecraft:leather_leggings", "slime_wings": "minecraft:elytra",
    "travelers_boots": "minecraft:leather_boots", "travelers_chestplate": "minecraft:leather_chestplate",
    "travelers_helmet": "minecraft:leather_helmet", "travelers_leggings": "minecraft:leather_leggings",
    "travelers_shield": "minecraft:shield",
}
# Add any upstream definition not explicitly mapped using a conservative item.
for name in tool_defs:
    tool_templates.setdefault(name, "minecraft:iron_sword")

# Ensure catalog is exact to upstream: generate all part and tool registry IDs.
for name in sorted(parts):
    template = template_for(name)
    write(DATA / "horizon/item" / f"{name}.json", {"template": template, "max_stack_size": 64})
    write(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": template.replace("minecraft:", "minecraft:item/")}
    })
for name in sorted(tool_defs):
    template = tool_templates[name]
    write(DATA / "horizon/item" / f"{name}.json", {"template": template})
    write(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": template.replace("minecraft:", "minecraft:item/")}
    })

# Merge, do not replace, language entries from the earlier block/tool generator.
lang_path = ASSETS / "lang/en_us.json"
lang = json.loads(lang_path.read_text(encoding="utf-8")) if lang_path.exists() else {}
for name in sorted(parts):
    lang[f"item.tconstruct.{name}"] = title(name)
for name in sorted(tool_defs):
    lang[f"item.tconstruct.{name}"] = f"Tinkers' {title(name)}"
write(lang_path, lang)

# The tab lists the entire catalog, not just the first starter-tool subset.
write(DATA / "horizon/creative_tab/tools.json", {
    "title": "itemGroup.tconstruct.tools",
    "icon": "tconstruct:pickaxe",
    "items": ["tconstruct:seared_bricks"] +
             [f"tconstruct:{x}" for x in sorted(parts)] +
             [f"tconstruct:{x}" for x in sorted(tool_defs)]
})

# Machine-readable audit record makes omissions obvious in CI and review.
write(ROOT / "FULL_TOOL_CATALOG.json", {
    "upstream_revision": "3975c82d58b343fbc87e53919b211fb04ae42751",
    "tools": sorted(tool_defs),
    "parts": sorted(parts),
    "tool_count": len(tool_defs),
    "part_count": len(parts),
    "source_definitions": [f"data/tconstruct/tinkering/tool_definitions/{x}.json" for x in sorted(tool_defs)],
    "rendering_note": "Original textures/models are imported. Horizon-native material-composited rendering and Forge/Mantle recipe/runtime adapters are still required."
})
print(f"Generated complete upstream catalog: {len(tool_defs)} tool definitions and {len(parts)} unique part IDs.")
