#!/usr/bin/env python3
"""Generate Horizon's Tinkers tool parts, iron-tier recipes and creative tab."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "tconstruct"
ASSETS = ROOT / "assets" / "tconstruct"
def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
parts = {
    "adze_head": ("minecraft:iron_ingot", "Adze Head"),
    "arrow_head": ("minecraft:iron_nugget", "Arrow Head"),
    "arrow_shaft": ("minecraft:stick", "Arrow Shaft"),
    "boots_plating": ("minecraft:iron_ingot", "Boots Plating"),
    "bow_grip": ("minecraft:stick", "Bow Grip"),
    "bow_limb": ("minecraft:stick", "Bow Limb"),
    "bowstring": ("minecraft:string", "Bowstring"),
    "broad_axe_head": ("minecraft:iron_ingot", "Broad Axe Head"),
    "broad_blade": ("minecraft:iron_ingot", "Broad Blade"),
    "chestplate_plating": ("minecraft:iron_ingot", "Chestplate Plating"),
    "fletching": ("minecraft:feather", "Fletching"),
    "hammer_head": ("minecraft:iron_ingot", "Hammer Head"),
    "helmet_plating": ("minecraft:iron_ingot", "Helmet Plating"),
    "laces": ("minecraft:string", "Laces"),
    "large_plate": ("minecraft:iron_ingot", "Large Plate"),
    "leggings_plating": ("minecraft:iron_ingot", "Leggings Plating"),
    "maille": ("minecraft:iron_nugget", "Maille"),
    "pick_head": ("minecraft:iron_ingot", "Pick Head"),
    "repair_kit": ("minecraft:iron_ingot", "Repair Kit"),
    "ribcage": ("minecraft:bone", "Ribcage"),
    "shell": ("minecraft:turtle_scute", "Shell"),
    "shield_core": ("minecraft:iron_ingot", "Shield Core"),
    "small_axe_head": ("minecraft:iron_ingot", "Small Axe Head"),
    "small_blade": ("minecraft:iron_ingot", "Small Blade"),
    "tool_binding": ("minecraft:iron_nugget", "Tool Binding"),
    "tool_handle": ("minecraft:stick", "Tool Handle"),
    "tough_binding": ("minecraft:iron_ingot", "Tough Binding"),
    "tough_handle": ("minecraft:stick", "Tough Handle"),
}
tools = {
    "pickaxe": ("minecraft:iron_pickaxe", "Pickaxe"),
    "broad_axe": ("minecraft:iron_axe", "Broad Axe"),
    "cleaver": ("minecraft:iron_sword", "Cleaver"),
    "dagger": ("minecraft:iron_sword", "Dagger"),
    "excavator": ("minecraft:iron_shovel", "Excavator"),
    "hand_axe": ("minecraft:iron_axe", "Hand Axe"),
    "kama": ("minecraft:iron_hoe", "Kama"),
    "mattock": ("minecraft:iron_hoe", "Mattock"),
    "pickadze": ("minecraft:iron_pickaxe", "Pickadze"),
    "scythe": ("minecraft:iron_hoe", "Scythe"),
    "sledge_hammer": ("minecraft:iron_pickaxe", "Sledge Hammer"),
    "sword": ("minecraft:iron_sword", "Sword"),
    "throwing_axe": ("minecraft:iron_axe", "Throwing Axe"),
    "vein_hammer": ("minecraft:iron_pickaxe", "Vein Hammer"),
}
def model_for(template):
    return template.replace("minecraft:", "minecraft:item/")
for name, (template, _display) in parts.items():
    write_json(DATA / "horizon" / "item" / f"{name}.json", {
        "template": template, "components": {"minecraft:max_stack_size": 64}
    })
    write_json(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": model_for(template)}
    })
for name, (template, _display) in tools.items():
    write_json(DATA / "horizon" / "item" / f"{name}.json", {"template": template})
    write_json(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": model_for(template)}
    })
part_recipes = {
    "adze_head": (["II", "I "], "minecraft:iron_ingot"),
    "arrow_head": (["I"], "minecraft:iron_nugget"),
    "arrow_shaft": (["S"], "minecraft:stick"),
    "boots_plating": (["II", "II"], "minecraft:iron_ingot"),
    "bow_grip": (["S", "S"], "minecraft:stick"),
    "bow_limb": (["S", "S", "S"], "minecraft:stick"),
    "bowstring": (["S", "S", "S"], "minecraft:string"),
    "broad_axe_head": (["III", "III"], "minecraft:iron_ingot"),
    "broad_blade": (["II", "II"], "minecraft:iron_ingot"),
    "chestplate_plating": (["III", "III"], "minecraft:iron_ingot"),
    "fletching": (["F", "F"], "minecraft:feather"),
    "hammer_head": (["III", "III", " I "], "minecraft:iron_ingot"),
    "helmet_plating": (["III", "I I"], "minecraft:iron_ingot"),
    "laces": (["S", "S"], "minecraft:string"),
    "large_plate": (["III", "III", "III"], "minecraft:iron_ingot"),
    "leggings_plating": (["III", "I I"], "minecraft:iron_ingot"),
    "maille": (["II", "II"], "minecraft:iron_nugget"),
    "pick_head": (["III", " I "], "minecraft:iron_ingot"),
    "repair_kit": (["II", "I "], "minecraft:iron_ingot"),
    "ribcage": (["B", "B"], "minecraft:bone"),
    "shell": (["T", "T"], "minecraft:turtle_scute"),
    "shield_core": (["III", "I I", "III"], "minecraft:iron_ingot"),
    "small_axe_head": (["II", "I "], "minecraft:iron_ingot"),
    "small_blade": (["I", "I"], "minecraft:iron_ingot"),
    "tool_binding": (["I"], "minecraft:iron_nugget"),
    "tool_handle": (["S", "S"], "minecraft:stick"),
    "tough_binding": (["III"], "minecraft:iron_ingot"),
    "tough_handle": (["SIS"], "minecraft:stick"),
}
symbol_for = {
    "minecraft:iron_ingot": "I", "minecraft:iron_nugget": "I",
    "minecraft:stick": "S", "minecraft:string": "S",
    "minecraft:feather": "F", "minecraft:bone": "B",
    "minecraft:turtle_scute": "T",
}
recipes = {}
for name, (pattern, ingredient) in part_recipes.items():
    recipes[f"parts/{name}"] = (pattern, {symbol_for[ingredient]: {"item": ingredient}}, name)
assemblies = {
    "pickaxe": ("pick_head", "tool_binding", "tool_handle"),
    "broad_axe": ("broad_axe_head", "tough_binding", "tough_handle"),
    "cleaver": ("broad_blade", "tough_binding", "tough_handle"),
    "dagger": ("small_blade", "tool_binding", "tool_handle"),
    "excavator": ("broad_axe_head", "tough_binding", "tough_handle"),
    "hand_axe": ("small_axe_head", "tool_binding", "tool_handle"),
    "kama": ("small_blade", "tool_binding", "tool_handle"),
    "mattock": ("adze_head", "tool_binding", "tool_handle"),
    "pickadze": ("adze_head", "tool_binding", "tool_handle"),
    "scythe": ("broad_blade", "tough_binding", "tough_handle"),
    "sledge_hammer": ("hammer_head", "tough_binding", "tough_handle"),
    "sword": ("small_blade", "tool_binding", "tool_handle"),
    "throwing_axe": ("small_axe_head", "tool_binding", "tool_handle"),
    "vein_hammer": ("hammer_head", "tough_binding", "tough_handle"),
}
for name, (head, binding, handle) in assemblies.items():
    recipes[f"tools/{name}"] = (
        ["H", "B", "S"],
        {"H": {"item": f"tconstruct:{head}"},
         "B": {"item": f"tconstruct:{binding}"},
         "S": {"item": f"tconstruct:{handle}"}},
        name,
    )
declared_items = set(parts) | set(tools)
for recipe_path, (pattern, key, result) in recipes.items():
    write_json(DATA / "recipe" / f"{recipe_path}.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc" if recipe_path.startswith("parts/") else "equipment",
        "pattern": pattern, "key": key,
        "result": {"id": f"tconstruct:{result}", "count": 1},
    })
tab_items = [
    "tconstruct:seared_bricks",
    *[f"tconstruct:{name}" for name in parts],
    *[f"tconstruct:{name}" for name in tools],
]
write_json(DATA / "horizon" / "creative_tab" / "tools.json", {
    "title": "itemGroup.tconstruct.tools", "icon": "tconstruct:pickaxe", "items": tab_items,
})
lang = {
    "block.tconstruct.seared_bricks": "Seared Bricks",
    "itemGroup.tconstruct.tools": "Tinkers' Construct",
}
for name, (_template, display) in parts.items():
    lang[f"item.tconstruct.{name}"] = display
for name, (_template, display) in tools.items():
    lang[f"item.tconstruct.{name}"] = f"Tinkers' {display}"
write_json(ASSETS / "lang" / "en_us.json", lang)
for path in (DATA / "horizon").rglob("*.json"):
    json.loads(path.read_text(encoding="utf-8"))
for path in (DATA / "recipe").rglob("*.json"):
    recipe = json.loads(path.read_text(encoding="utf-8"))
    result_id = recipe["result"]["id"]
    if result_id.startswith("tconstruct:") and result_id.split(":", 1)[1] not in declared_items:
        if result_id != "tconstruct:seared_bricks":
            raise SystemExit(f"{path}: undeclared result {result_id}")
    for ingredient in recipe["key"].values():
        item_id = ingredient["item"]
        if item_id.startswith("tconstruct:") and item_id.split(":", 1)[1] not in declared_items:
            raise SystemExit(f"{path}: undeclared ingredient {item_id}")
for item_id in tab_items:
    if item_id.startswith("tconstruct:") and item_id.split(":", 1)[1] not in declared_items | {"seared_bricks"}:
        raise SystemExit(f"creative tab references undeclared item {item_id}")
print(f"Generated {len(parts)} parts, {len(tools)} tool shells, {len(recipes)} recipes and one creative tab; all cross-file IDs resolve.")
