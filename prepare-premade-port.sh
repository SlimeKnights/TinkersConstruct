#!/usr/bin/env bash
set -euo pipefail

UPSTREAM="${1:?usage: prepare-premade-port.sh UPSTREAM_REPO SDK_DIR}"
SDK_DIR="${2:?usage: prepare-premade-port.sh UPSTREAM_REPO SDK_DIR}"

test -f "$UPSTREAM/tconstruct-horizon/Cargo.toml"
test -f "$UPSTREAM/tconstruct-horizon/horizon-mod.toml"
test -f "$UPSTREAM/tconstruct-horizon/src/lib.rs"
test -d "$SDK_DIR/api/crates/horizon-mod-api"

# Replace the former provisional implementation with the complete premade
# Horizon-native source tree, including its full data and asset directories.
rm -rf horizon-port
cp -a "$UPSTREAM/tconstruct-horizon" horizon-port

# Keep the game version and SDK revisions identical to the earlier port.
python3 - <<'PY'
from pathlib import Path

manifest = Path("horizon-port/horizon-mod.toml")
text = manifest.read_text(encoding="utf-8")
replacements = {
    'game = "26.3"': 'game = "26.4.1"',
    'horizon = "7ec3f5b46c2cd06bff377e8080bffef3e7edff19"':
        'horizon = "ee172b7b26ebc080a62d0914363e5e3c4de68c84"',
    'mixins = "e59da9094f0c2fdda6c627fe9eff22dec6a906f0"':
        'mixins = "4b21053b491513f3991272cca1898e39889de06c"',
}
for old, new in replacements.items():
    if old not in text:
        raise SystemExit(f"Expected upstream manifest pin not found: {old}")
    text = text.replace(old, new)
manifest.write_text(text, encoding="utf-8", newline="\n")
PY

mkdir -p horizon-port/.horizon
cp -a "$SDK_DIR" horizon-port/.horizon/sdk
