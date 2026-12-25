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

def material_texture(texture, preferred_material="iron"):
    """Resolve a material texture template to an authored PNG variant."""
    namespace, resource = texture.split(":", 1) if ":" in texture else ("minecraft", texture)
    texture_dir = ASSETS.parent / namespace / "textures" / Path(resource).parent
    stem = Path(resource).name
    direct = texture_dir / f"{stem}.png"
    if direct.is_file():
        chosen = direct
    else:
        candidates = sorted(texture_dir.glob(stem + "_tconstruct_*.png"))
        if not candidates:
            raise SystemExit(f"No authored texture or material variants found for {texture}")
        preferred = texture_dir / f"{stem}_tconstruct_{preferred_material}.png"
        chosen = preferred if preferred.is_file() else candidates[0]
    relative = chosen.relative_to(ASSETS.parent / namespace / "textures").with_suffix("")
    return f"{namespace}:{relative.as_posix()}"

def static_compat_model(name, source_model, *, tool=False):
    """Bake an iron-material preview from TConstruct's dynamic Forge model.

    Horizon does not implement TConstruct's custom material/tool model loaders
    yet. These static layers use the actual upstream material PNGs, not vanilla
    item artwork. Dynamic per-part material rendering remains a later runtime task.
    """
    textures = source_model.get("textures", {})
    if tool:
        layers = []
        for part in source_model.get("parts", []):
            key = part.get("name")
            texture = textures.get(key)
            if texture:
                layers.append(material_texture(texture))
        if not layers:
            layers = [material_texture(v) for k, v in textures.items()
                      if isinstance(v, str) and k not in ("particle",)]
    else:
        texture = textures.get("texture") or textures.get("layer0")
        if not texture:
            raise SystemExit(f"No source texture found for part model {name}")
        layers = [material_texture(texture)]
    if not layers:
        raise SystemExit(f"No renderable upstream texture layers found for {name}")
    parent = "minecraft:item/handheld" if tool else "minecraft:item/generated"
    model = {"parent": parent, "textures": {f"layer{i}": tex for i, tex in enumerate(layers)}}
    out = ASSETS / "models/item/horizon_static" / f"{name}.json"
    write(out, model)
    return f"tconstruct:item/horizon_static/{name}"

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
# Complete registry from upstream TinkerToolParts, including parts not used
# by a currently enabled tool definition (bows, ammo, armor, and slimesuit).
parts.update({
    "repair_kit", "helmet_plating", "chestplate_plating", "leggings_plating",
    "boots_plating", "maille", "laces", "shell", "ribcage", "shield_core",
    "bow_limb", "bow_grip", "bowstring", "arrow_head", "arrow_shaft",
    "fletching", "large_plate", "fake_ingot",
})

# Preserve every upstream material stat file and build a per-item stat index.
# This gives each part its complete material-specific stats, not a guessed
# generic durability value. Statless parts are explicitly marked as such.
PART_STAT_TYPES = {
    "pick_head": "head", "hammer_head": "head", "small_axe_head": "head",
    "broad_axe_head": "head", "small_blade": "head", "broad_blade": "head",
    "adze_head": "head", "large_plate": "head",
    "tool_handle": "handle", "tough_handle": "handle",
    "bow_limb": "limb", "bow_grip": "grip",
    "tool_binding": "binding", "tough_binding": "binding",
    "boots_plating": "plating_boots", "chestplate_plating": "plating_chestplate",
    "helmet_plating": "plating_helmet", "leggings_plating": "plating_leggings",
    "bowstring": "bowstring", "arrow_head": "arrow_head",
    "arrow_shaft": "arrow_shaft", "fletching": "fletching",
    "maille": "maille", "shield_core": "shield_core",
    "repair_kit": "repair_kit", "ribcage": "ribcage",
    "shell": "shell", "laces": "laces",
}
UPSTREAM_STATS = UPSTREAM / "src/generated/resources/data/tconstruct/tinkering/materials/stats"
stats_dir = DATA / "tinkering/materials/stats"
material_stats = {}
for stats_file in sorted(UPSTREAM_STATS.glob("*.json")):
    stats = json.loads(stats_file.read_text(encoding="utf-8"))
    material_stats[stats_file.stem] = stats.get("stats", {})
    write(stats_dir / stats_file.name, stats)

part_stats = {}
for part in sorted(parts):
    stat_type = PART_STAT_TYPES.get(part)
    by_material = {}
    if stat_type:
        key = f"tconstruct:{stat_type}"
        for material, stats in material_stats.items():
            if key in stats:
                by_material[material] = stats[key]
    part_stats[part] = {
        "item_name": title(part),
        "stat_type": stat_type,
        "statless": not bool(by_material),
        "material_stats": by_material,
    }
write(DATA / "tinkering/part_stats.json", {
    "upstream_revision": "3975c82d58b343fbc87e53919b211fb04ae42751",
    "parts": part_stats,
    "materials_with_stats": sorted(material_stats),
})

# Never substitute vanilla item models. Every part/tool points at the
# original Tinkers' Construct item model imported from the pinned upstream tree.
# Horizon's renderer still needs support for TConstruct's dynamic tool loader,
# but the package now references the real authored model assets, not vanilla.
for name in sorted(parts):
    model_file = ASSETS / "models/item" / f"{name}.json"
    if not model_file.is_file():
        raise SystemExit(f"Missing upstream part model: {model_file}")
    write(DATA / "horizon/item" / f"{name}.json", item_entry(name, 64, "minecraft:iron_ingot"))
    source_model = json.loads(model_file.read_text(encoding="utf-8"))
    static_model = static_compat_model(name, source_model, tool=False)
    write(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": static_model}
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
    source_model = json.loads(model_file.read_text(encoding="utf-8"))
    static_model = static_compat_model(name, source_model, tool=True)
    write(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": static_model}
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
    "material_stat_count": len(material_stats),
    "part_stat_types": PART_STAT_TYPES,
    "source_definitions": [f"data/tconstruct/tinkering/tool_definitions/{x}.json" for x in sorted(tool_defs)],
    "rendering_note": "Tool and part item references use Horizon-compatible static layered models built from original upstream iron-material TConstruct textures. Dynamic per-material tool rendering and Forge/Mantle recipe/runtime adapters are still required."
})
print(f"Generated complete upstream catalog: {len(tool_defs)} tool definitions, {len(parts)} unique parts, and {len(material_stats)} material stat files.")
