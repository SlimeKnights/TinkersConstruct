#!/usr/bin/env bash
set -euo pipefail

# Import the original Tinkers' Construct resource pack into the Horizon project.
# Keep this revision pinned so builds are reproducible.
UPSTREAM_REVISION="3975c82d58b343fbc87e53919b211fb04ae42751"
SOURCE_ROOT="${1:?usage: import-upstream-assets.sh <upstream-checkout> <horizon-port-dir>}"
TARGET_ROOT="${2:?usage: import-upstream-assets.sh <upstream-checkout> <horizon-port-dir>}"

for source in "$SOURCE_ROOT/src/main/resources/assets/tconstruct" "$SOURCE_ROOT/src/generated/resources/assets/tconstruct"; do
  if [[ ! -d "$source" ]]; then
    echo "Missing upstream asset directory: $source" >&2
    exit 1
  fi
done

mkdir -p "$TARGET_ROOT/assets/tconstruct"
# Horizon currently requires every packaged asset file to live below an asset
# category directory. Minecraft's namespace-root Credits.txt and sounds.json
# therefore stay out of the package; their provenance/limitation is documented.
rsync -a --exclude='/Credits.txt' --exclude='/sounds.json' \
  "$SOURCE_ROOT/src/main/resources/assets/tconstruct/" "$TARGET_ROOT/assets/tconstruct/"
rsync -a --exclude='/Credits.txt' --exclude='/sounds.json' \
  "$SOURCE_ROOT/src/generated/resources/assets/tconstruct/" "$TARGET_ROOT/assets/tconstruct/"

# Reconcile upstream's legacy frame IDs and three dangling slimy-mud model
# parents with the actual resource tree. Keep this separate from the source copy
# so upstream assets remain traceable and the adaptation is deterministic.
python3 "$TARGET_ROOT/tools/adapt-upstream-assets.py"

cat > "$TARGET_ROOT/UPSTREAM_ASSETS.txt" <<EOF
Imported Tinkers' Construct assets
Repository: https://github.com/SlimeKnights/TinkersConstruct
Branch: 1.20.1
Pinned revision: $UPSTREAM_REVISION
Import scope: src/main/resources/assets/tconstruct and src/generated/resources/assets/tconstruct
Excluded from the .hmod package because Horizon's current asset validator rejects
namespace-root files: Credits.txt and sounds.json. Credits and license attribution
are retained in the port's LICENSE and this provenance file. Sound event mappings
require a Horizon-specific adaptation before they can be included.
Horizon adaptations: five frame blockstates now target the shipped frame model
folder; three missing slimy-mud block model parents are supplied using the upstream
slimy_cube template and explicit vanilla texture fallbacks.
The upstream project and its assets are distributed under the MIT license.
EOF

echo "Imported upstream Tinkers' Construct assets from $UPSTREAM_REVISION"
find "$TARGET_ROOT/assets/tconstruct" -type f | wc -l | xargs echo "Asset files:"
