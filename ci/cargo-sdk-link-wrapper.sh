#!/usr/bin/env bash
set -euo pipefail

# cargo-horizon-mod compiles from its staged project directory. It excludes
# .horizon while copying sources, although PlutoLib's manifest uses the
# standard .horizon/sdk dependency path. Bridge the staged project (and, for
# Tinkers, its staged sibling PlutoLib dependency) to the already-fetched SDK.
if [[ -z "${HORIZON_SHARED_SDK:-}" || ! -d "${HORIZON_SHARED_SDK}/api/crates/horizon-mod-api" ]]; then
  echo "HORIZON_SHARED_SDK does not point to the pinned SDK" >&2
  exit 2
fi

ensure_sdk_link() {
  local project_dir="$1"
  if [[ -f "$project_dir/Cargo.toml" ]]; then
    mkdir -p "$project_dir/.horizon"
    if [[ ! -e "$project_dir/.horizon/sdk" && ! -L "$project_dir/.horizon/sdk" ]]; then
      ln -s "$HORIZON_SHARED_SDK" "$project_dir/.horizon/sdk"
    fi
    if [[ ! -d "$project_dir/.horizon/sdk/api/crates/horizon-mod-api" ]]; then
      echo "SDK link is invalid under $project_dir" >&2
      exit 3
    fi
  fi
}

stage_dir="$(pwd -P)"
ensure_sdk_link "$stage_dir"
ensure_sdk_link "$stage_dir/../pluto_lib"

real_cargo="${HORIZON_REAL_CARGO:-cargo}"
exec "$real_cargo" "$@"
