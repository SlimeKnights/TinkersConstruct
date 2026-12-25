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

# The pinned SDK includes horizon-core as a sibling crate. PlutoLib uses its
# NBT types directly, so retain the upstream path dependency and adapt only
# the remaining source references that the previous compile identified.
python3 - <<'PY'
from pathlib import Path

file = Path("pluto_lib/src/behavior/player_ops.rs")
source = file.read_text(encoding="utf-8")
source = source.replace("horizon_core::nbt::Compound", "horizon_core::nbt::Compound")
source = source.replace("horizon_core::nbt::JavaString", "horizon_core::nbt::JavaString")
source = source.replace("horizon_core::nbt::Tag", "horizon_core::nbt::Tag")
# The player adapter's data argument was accidentally changed to mod_api::Compound;
# use the SDK's concrete NBT compound type consistently with its JavaString keys.
source = source.replace("data: &'a mut mod_api::Compound", "data: &'a mut horizon_core::nbt::Compound")
source = source.replace("use mod_api::Tag;", "use horizon_core::nbt::Tag;")
file.write_text(source, encoding="utf-8", newline="\\n")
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
