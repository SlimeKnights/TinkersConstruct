#!/usr/bin/env bash
set -euo pipefail

UPSTREAM="${1:?usage: prepare-premade-port.sh UPSTREAM_REPO SDK_DIR}"
SDK_DIR="${2:?usage: prepare-premade-port.sh UPSTREAM_REPO SDK_DIR}"

for package in tconstruct-horizon pluto-lib-horizon; do
  test -f "$UPSTREAM/$package/Cargo.toml"
  test -f "$UPSTREAM/$package/horizon-mod.toml"
  test -f "$UPSTREAM/$package/src/lib.rs"
done
test -d "$SDK_DIR/api/crates/horizon-mod-api"

# Horizon resolves code-mod dependencies by mod ID as a sibling project.
# Tinkers declares pluto_lib, so stage the library at ../pluto_lib.
rm -rf horizon-port pluto_lib
cp -a "$UPSTREAM/tconstruct-horizon" horizon-port
cp -a "$UPSTREAM/pluto-lib-horizon" pluto_lib

# Port PlutoLib's engine-only imports onto the new SDK's public mod_api
# vocabulary. The packaged SDK exposes Compound/Tag/RandomSource through
# mod_api, but intentionally does not ship horizon-core as a standalone
# crate. Keeping a direct horizon-core path dependency breaks staged builds.
python3 - <<'PY'
from pathlib import Path
import re

cargo = Path("pluto_lib/Cargo.toml")
manifest = cargo.read_text(encoding="utf-8")
manifest, count = re.subn(
    r'(?m)^horizon-core = \{ path = "\.horizon/sdk/api/crates/horizon-core" \}\n',
    '',
    manifest,
)
if count != 1:
    raise SystemExit(f"{cargo}: expected exactly one direct horizon-core dependency, removed {count}")
cargo.write_text(manifest, encoding="utf-8", newline="\n")

def edit(path, pairs):
    file = Path(path)
    source = file.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in source:
            raise SystemExit(f"{path}: expected source fragment not found: {old!r}")
        source = source.replace(old, new)
    file.write_text(source, encoding="utf-8", newline="\n")

edit("pluto_lib/src/behavior/convert.rs", [
    ("use horizon_core::nbt::{Compound, JavaString, Tag};", "use mod_api::{Compound, Tag};"),
    ("fn key(name: &str) -> JavaString {\n    JavaString::from(name)\n}", "macro_rules! key { ($name:expr) => { ($name).into() }; }"),
    ("JavaString::from(v.as_str())", "v.as_str().into()"),
    ("JavaString::from(key.as_str())", "key.as_str().into()"),
    ("JavaString::from(k)", "k.into()"),
    ("JavaString::from(\"x\")", "\"x\".into()"),
    ("key(name)", "key!(name)"),
    ('key("minecraft:tool")', 'key!("minecraft:tool")'),
    ('key("minecraft:attribute_modifiers")', 'key!("minecraft:attribute_modifiers")'),
    ('key("minecraft:profile")', 'key!("minecraft:profile")'),
    ('key("minecraft:map_id")', 'key!("minecraft:map_id")'),
])

edit("pluto_lib/src/behavior/player_ops.rs", [
    ("data: &'a mut horizon_core::nbt::Compound", "data: &'a mut mod_api::Compound"),
    ("use horizon_core::nbt::{JavaString, Tag};", "use mod_api::Tag;"),
    ('JavaString::from("PlayerPersisted")', '"PlayerPersisted".into()'),
    ('JavaString::from("pluto:attachments")', '"pluto:attachments".into()'),
])

edit("pluto_lib/src/behavior/recipes.rs", [
    ("use horizon_core::nbt::Compound;", "use mod_api::Compound;"),
    ("use horizon_core::nbt::{JavaString, Tag};", "use mod_api::Tag;"),
    ("(JavaString::from(k), v)", "(k.into(), v)"),
    ('JavaString::from("minecraft:iron_ingot")', '"minecraft:iron_ingot".into()'),
])

edit("pluto_lib/src/behavior/loot.rs", [
    ("horizon_core::nbt::Tag::Compound", "mod_api::Tag::Compound"),
])

edit("pluto_lib/src/behavior/entity_actions.rs", [
    ("horizon_core::nbt::Compound::default()", "mod_api::Compound::default()"),
])

edit("pluto_lib/src/behavior/world.rs", [
    ("use horizon_core::random::RandomSource as _;", "use mod_api::RandomSource as _;"),
])
PY

# Re-pin both native packages to the exact SDK requested for this port.
python3 - <<'PY'
from pathlib import Path

replacements = {
    'game = "26.3"': 'game = "26.4.1"',
    'horizon = "7ec3f5b46c2cd06bff377e8080bffef3e7edff19"':
        'horizon = "ee172b7b26ebc080a62d0914363e5e3c4de68c84"',
    'mixins = "e59da9094f0c2fdda6c627fe9eff22dec6a906f0"':
        'mixins = "4b21053b491513f3991272cca1898e39889de06c"',
}

for package in (Path("horizon-port"), Path("pluto_lib")):
    manifest = package / "horizon-mod.toml"
    text = manifest.read_text(encoding="utf-8")
    for old, new in replacements.items():
        if old not in text:
            raise SystemExit(f"{manifest}: expected upstream pin not found: {old}")
        text = text.replace(old, new)
    manifest.write_text(text, encoding="utf-8", newline="\n")
PY

# Each project must contain the SDK at the path its Cargo.toml declares.
mkdir -p horizon-port/.horizon pluto_lib/.horizon
cp -a "$SDK_DIR" horizon-port/.horizon/sdk
cp -a "$SDK_DIR" pluto_lib/.horizon/sdk

# Keep the dependency contract in the manifests only. Horizon's staging
# tool adds the physical ../pluto_lib Cargo edge for Tinkers.
grep -q '^pluto_lib = ">=1.0.0"$' horizon-port/horizon-mod.toml
