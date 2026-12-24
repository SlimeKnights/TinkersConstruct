#!/usr/bin/env bash
set -euo pipefail

# Import the original Tinkers' Construct resource pack into the Horizon project.
# Keep this revision pinned so builds are reproducible.
UPSTREAM_REVISION="3975c82d58b343fbc87e53919b211fb04ae42751"
SOURCE_ROOT="${1:?usage: import-upstream-assets.sh <upstream-checkout> <horizon-port-dir>}"
TARGET_ROOT="${2:?usage: import-upstream-assets.sh <upstream-checkout> <horizon-port-dir>}"

if [[ ! -d "$SOURCE_ROOT/src/main/resources/assets/tconstruct" ]]; then
  echo "Missing upstream main assets directory: $SOURCE_ROOT" >&2
  exit 1
fi
if [[ ! -d "$SOURCE_ROOT/src/generated/resources/assets/tconstruct" ]]; then
  echo "Missing upstream generated assets directory: $SOURCE_ROOT" >&2
  exit 1
fi
mkdir -p "$TARGET_ROOT/assets/tconstruct"

# Source resources contain textures, language files, and authored models.
# Generated resources are copied second so generated model/blockstate data wins.
rsync -a "$SOURCE_ROOT/src/main/resources/assets/tconstruct/" "$TARGET_ROOT/assets/tconstruct/"
rsync -a "$SOURCE_ROOT/src/generated/resources/assets/tconstruct/" "$TARGET_ROOT/assets/tconstruct/"

cat > "$TARGET_ROOT/assets/tconstruct/UPSTREAM_ASSETS.txt" <<EOF
Imported Tinkers' Construct assets
Repository: https://github.com/SlimeKnights/TinkersConstruct
Branch: 1.20.1
Pinned revision: $UPSTREAM_REVISION
Import scope: src/main/resources/assets/tconstruct and src/generated/resources/assets/tconstruct
The upstream project and its assets are distributed under the MIT license.
See the port's LICENSE file for the preserved copyright and license notice.
EOF

echo "Imported upstream Tinkers' Construct assets from $UPSTREAM_REVISION"
find "$TARGET_ROOT/assets/tconstruct" -type f | wc -l | xargs echo "Asset files:"
