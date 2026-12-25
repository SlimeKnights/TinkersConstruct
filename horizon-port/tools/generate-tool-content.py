#!/usr/bin/env python3
"""Generate the first integrated Tinkers tool-part catalog for Horizon.

Uses Horizon's data-driven item declarations, vanilla shaped recipes and
creative tabs. This is an iron-tier starter loop, not yet material-variable
Tinkers stats or the original Part Builder machine.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "tconstruct"
ASSETS = ROOT / "assets" / "tconstruct"

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

parts = {
    "pickaxe_head": ("minecraft:iron_ingot", "Pickaxe Head"),
    "small_axe_head": ("minecraft:iron_ingot", "Small Axe Head"),
    "broad_axe_head": ("minecraft:iron_ingot", "Broad Axe Head"),
    "hammer_head": ("minecraft:iron_ingot", "Hammer Head"),
    "shovel_head": ("minecraft:iron_ingot", "Shovel Head"),
    "sword_blade": ("minecraft:iron_ingot", "Sword Blade"),
    "broad_blade": ("minecraft:iron_ingot", "Broad Blade"),
    "tool_handle": ("minecraft:stick", "Tool Handle"),
    "tough_handle": ("minecraft:stick", "Tough Handle"),
    "tool_binding": ("minecraft:iron_nugget", "Tool Binding"),
}
tools = {
    "pickaxe": ("minecraft:iron_pickaxe", "Tinkers' Pickaxe"),
    "axe": ("minecraft:iron_axe", "Tinkers' Axe"),
    "shovel": ("minecraft:iron_shovel", "Tinkers' Shovel"),
    "sword": ("minecraft:iron_sword", "Tinkers' Sword"),
    "hammer": ("minecraft:iron_pickaxe", "Tinkers' Hammer (prototype)"),
}
for name, (template, display) in parts.items():
    write_json(DATA / "horizon" / "item" / f"{name}.json", {
        "template": template,
        "components": {
            "minecraft:custom_name": {"text": display},
            "minecraft:max_stack_size": 64,
        },
    })
    model = "minecraft:item/iron_ingot" if template.endswith("iron_ingot") else (
        "minecraft:item/iron_nugget" if template.endswith("iron_nugget") else "minecraft:item/stick"
    )
    write_json(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": model}
    })
for name, (template, _display) in tools.items():
    write_json(DATA / "horizon" / "item" / f"{name}.json", {"template": template})
    write_json(ASSETS / "items" / f"{name}.json", {
        "model": {"type": "minecraft:model", "model": template.replace("minecraft:", "minecraft:item/")}
    })

recipes = {
    "parts/pickaxe_head": (["III", " I "], {"I": {"item": "minecraft:iron_ingot"}}, "pickaxe_head"),
    "parts/small_axe_head": (["II", "I "], {"I": {"item": "minecraft:iron_ingot"}}, "small_axe_head"),
    "parts/broad_axe_head": (["III", "III"], {"I": {"item": "minecraft:iron_ingot"}}, "broad_axe_head"),
    "parts/hammer_head": (["III", "III", " I "], {"I": {"item": "minecraft:iron_ingot"}}, "hammer_head"),
    "parts/shovel_head": (["I", "I"], {"I": {"item": "minecraft:iron_ingot"}}, "shovel_head"),
    "parts/sword_blade": (["I", "I"], {"I": {"item": "minecraft:iron_ingot"}}, "sword_blade"),
    "parts/broad_blade": (["II", "II"], {"I": {"item": "minecraft:iron_ingot"}}, "broad_blade"),
    "parts/tool_handle": (["S", "S"], {"S": {"item": "minecraft:stick"}}, "tool_handle"),
    "parts/tough_handle": (["SIS"], {"S": {"item": "minecraft:stick"}, "I": {"item": "minecraft:iron_ingot"}}, "tough_handle"),
    "parts/tool_binding": (["I"], {"I": {"item": "minecraft:iron_nugget"}}, "tool_binding"),
    "tools/pickaxe": (["H", "B", "S"], {"H": {"item": "tconstruct:pickaxe_head"}, "B": {"item": "tconstruct:tool_binding"}, "S": {"item": "tconstruct:tool_handle"}}, "pickaxe"),
    "tools/axe": (["H", "B", "S"], {"H": {"item": "tconstruct:small_axe_head"}, "B": {"item": "tconstruct:tool_binding"}, "S": {"item": "tconstruct:tool_handle"}}, "axe"),
    "tools/shovel": (["H", "B", "S"], {"H": {"item": "tconstruct:shovel_head"}, "B": {"item": "tconstruct:tool_binding"}, "S": {"item": "tconstruct:tool_handle"}}, "shovel"),
    "tools/sword": (["H", "B", "S"], {"H": {"item": "tconstruct:sword_blade"}, "B": {"item": "tconstruct:tool_binding"}, "S": {"item": "tconstruct:tool_handle"}}, "sword"),
    "tools/hammer": (["H", "B", "S"], {"H": {"item": "tconstruct:hammer_head"}, "B": {"item": "tconstruct:tool_binding"}, "S": {"item": "tconstruct:tough_handle"}}, "hammer"),
}
declared_items = {"pickaxe", *parts.keys(), *tools.keys()}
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
    *[f"tconstruct:{name}" for name in ("pickaxe", "axe", "shovel", "sword", "hammer")],
]
write_json(DATA / "horizon" / "creative_tab" / "tools.json", {
    "title": "itemGroup.tconstruct.tools", "icon": "tconstruct:pickaxe", "items": tab_items,
})
lang = {"block.tconstruct.seared_bricks": "Seared Bricks", "itemGroup.tconstruct.tools": "Tinkers' Construct"}
for name, (_template, display) in parts.items():
    lang[f"item.tconstruct.{name}"] = display
for name, (_template, display) in tools.items():
    lang[f"item.tconstruct.{name}"] = display
write_json(ASSETS / "lang" / "en_us.json", lang)

for path in (DATA / "horizon").rglob("*.json"):
    json.loads(path.read_text(encoding="utf-8"))
for path in (DATA / "recipe").rglob("*.json"):
    recipe = json.loads(path.read_text(encoding="utf-8"))
    result_id = recipe["result"]["id"]
    if result_id.startswith("tconstruct:") and result_id.split(":", 1)[1] not in declared_items:
        raise SystemExit(f"{path}: undeclared result {result_id}")
    for ingredient in recipe["key"].values():
        item_id = ingredient["item"]
        if item_id.startswith("tconstruct:") and item_id.split(":", 1)[1] not in declared_items:
            raise SystemExit(f"{path}: undeclared ingredient {item_id}")
for item_id in tab_items:
    if item_id.startswith("tconstruct:") and item_id.split(":", 1)[1] not in declared_items | {"seared_bricks"}:
        raise SystemExit(f"creative tab references undeclared item {item_id}")
print(f"Generated and cross-checked {len(parts)} parts, {len(tools)} tools, {len(recipes)} recipes and one creative tab.")
