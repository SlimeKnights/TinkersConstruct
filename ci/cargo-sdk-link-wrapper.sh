#!/usr/bin/env bash
set -euo pipefail

# cargo-horizon-mod stages native projects without their .horizon directory.
# Restore the already-fetched SDK path in each project before Cargo resolves it.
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

# cargo-horizon-mod compiles Tinkers from an isolated stage directory. Its
# Cargo.toml still declares PlutoLib as ../pluto_lib, but the staging tool
# does not stage sibling mod source directories. Restore that exact sibling
# path to the checked-out PlutoLib project before invoking Cargo.
if [[ -n "${GITHUB_WORKSPACE:-}" && "$stage_dir" == */stage/tconstruct ]]; then
  pluto_source="$GITHUB_WORKSPACE/pluto_lib"
  pluto_stage="$stage_dir/../pluto_lib"
  if [[ ! -f "$pluto_source/Cargo.toml" ]]; then
    echo "PlutoLib source manifest missing: $pluto_source/Cargo.toml" >&2
    exit 4
  fi
  if [[ ! -e "$pluto_stage" && ! -L "$pluto_stage" ]]; then
    ln -s "$pluto_source" "$pluto_stage"
  fi
  if [[ ! -f "$pluto_stage/Cargo.toml" ]]; then
    echo "Staged PlutoLib dependency path is not usable: $pluto_stage" >&2
    exit 5
  fi
  ensure_sdk_link "$pluto_stage"
fi

real_cargo="${HORIZON_REAL_CARGO:-cargo}"
exec "$real_cargo" "$@"
