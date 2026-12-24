#!/usr/bin/env python3
"""Apply small, explicit compatibility fixes to the pinned upstream asset pack.

This does not rewrite the original upstream checkout. It repairs legacy model IDs
that point at the upstream frame model folder and supplies the three slimy-mud
item parents that the upstream resource tree references but does not contain.
"""
from __future__ import annotations

import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "assets" / "tconstruct"
blockstates = root / "blockstates"
models = root / "models" / "block"

# Upstream stores the actual frame models under models/block/frame/.
# The old blockstate names are retained for compatibility with the registered IDs.
frame_aliases = {
    "clear_frame": "clear",
    "cobalt_frame": "diamond",
    "gold_frame": "gold",
    "jewel_frame": "netherite",
    "manyullyn_frame": "manyullyn",
}
for block_name, model_name in frame_aliases.items():
    path = blockstates / f"{block_name}.json"
    if not path.is_file():
        continue
    data = json.loads(path.read_text(encoding="utf-8"))
    variants = data.get("variants", {})
    for variant, definition in variants.items():
        if not isinstance(definition, dict):
            continue
        suffix = "_map" if variant == "map=true" else ""
        definition["model"] = f"tconstruct:block/frame/{model_name}{suffix}"
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

# The item definitions refer to these block models, but upstream only ships the
# shared slimy_cube template. Use vanilla textures as explicit fallbacks so the
# item models resolve and remain visible instead of silently disappearing.
slimy_mud_textures = {
    "slimy_mud_blue": "minecraft:block/blue_concrete",
    "slimy_mud_green": "minecraft:block/green_concrete",
    "slimy_mud_magma": "minecraft:block/magma_block",
}
models.mkdir(parents=True, exist_ok=True)
for name, slime_texture in slimy_mud_textures.items():
    path = models / f"{name}.json"
    if not path.exists():
        path.write_text(
            json.dumps({
                "parent": "tconstruct:block/template/slimy_cube",
                "textures": {
                    "slime": slime_texture,
                    "metal": "minecraft:block/iron_block",
                },
            }, indent=2) + "\n",
            encoding="utf-8",
        )

print("Applied Horizon asset compatibility fixes (5 frame blockstates; 3 slimy-mud models).")
