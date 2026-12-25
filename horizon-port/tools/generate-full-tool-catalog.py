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

def item_entry(name, max_stack_size, fallback_template):
    """Keep the base item behavior required by Horizon's schema.

    The visible model is independently overridden to the original upstream
    TConstruct model below, so this template does not select a vanilla texture.
    """
    path = DATA / "horizon/item" / f"{name}.json"
    existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    template = existing.get("template", fallback_template)
    return {"template": template, "max_stack_size": max_stack_size}

def fallback_tool_template(name):
    key = name.lower()
    if any(x in key for x in ("helmet", "head_armor")):
        return "minecraft:iron_helmet"
    if any(x in key for x in ("chestplate", "chest_armor")):
        return "minecraft:iron_chestplate"
    if any(x in key for x in ("leggings", "leg_armor")):
        return "minecraft:iron_leggings"
    if any(x in key for x in ("boots", "feet_armor")):
        return "minecraft:iron_boots"
    if "shield" in key:
        return "minecraft:shield"
    if "bow" in key:
        return "minecraft:bow"
    if "crossbow" in key:
        return "minecraft:crossbow"
    if "trident" in key:
        return "minecraft:trident"
    if any(x in key for x in ("sword", "blade", "cleaver", "dagger")):
        return "minecraft:iron_sword"
    if any(x in key for x in ("axe", "kama", "scythe")):
        return "minecraft:iron_axe"
    if any(x in key for x in ("shovel", "excavator", "mattock")):
        return "minecraft:iron_shovel"
    if any(x in key for x in ("hoe",)):
        return "minecraft:iron_hoe"
    return "minecraft:iron_pickaxe"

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

# Never substitute vanilla item models. Every part/tool points at the
# original Tinkers' Construct item model imported from the pinned upstream tree.
# Horizon's renderer still needs support for TConstruct's dynamic tool loader,
# but the package now references the real authored model assets, not vanilla.
for name in sorted(parts):
    model_file = ASSETS / "models/item" / f"{name}.json"
    if not model_file.is_file():
        raise SystemExit(f"Missing upstream part model: {model_file}")
    write(DATA / "horizon/item" / f"{name}.json", item_entry(name, 64, "minecraft:iron_ingot"))
    write(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": f"tconstruct:item/{name}"}
    })
# Some upstream tool-definition IDs intentionally differ from their authored
# item-model IDs. Resolve those against the original TConstruct model assets;
# this is an alias to an upstream model, never a vanilla fallback.
TOOL_MODEL_ALIASES = {
    "slime_chestplate": "slimy_chestplate",
}

for name in sorted(tool_defs):
    model_id = TOOL_MODEL_ALIASES.get(name, name)
    model_file = ASSETS / "models/item" / f"{model_id}.json"
    if not model_file.is_file():
        raise SystemExit(f"Missing original upstream tool model for {name}: {model_file}")
    write(DATA / "horizon/item" / f"{name}.json", item_entry(name, 1, fallback_tool_template(name)))
    write(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": f"tconstruct:item/{model_id}"}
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
    "rendering_note": "All tool and part item model references point to original imported Tinkers Construct models and textures; Horizon-native support for the upstream dynamic tool loader and Forge/Mantle recipe/runtime adapters are still required."
})
print(f"Generated complete upstream catalog: {len(tool_defs)} tool definitions and {len(parts)} unique part IDs.")
