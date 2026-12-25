#!/usr/bin/env bash
set -euo pipefail

# cargo-horizon-mod compiles from its staged project directory. It excludes
# .horizon while copying sources, although PlutoLib's manifest uses the
# standard .horizon/sdk dependency path. Bridge staged projects to the
# already-fetched SDK.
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

# The pinned cargo-horizon-mod build stages and compiles each native mod
# independently; it does not translate [dependencies] in horizon-mod.toml
# into Cargo dependencies. Tinkers imports the PlutoLib Rust API, so add the
# real crate edge to the staged manifest at compile time. Keep this out of
# the source Cargo.toml: the package manifest remains the authoritative mod
# dependency declaration, and the launcher can still package the dependency.
if [[ -n "${GITHUB_WORKSPACE:-}" && "$stage_dir" == */stage/tconstruct ]]; then
  python3 - "$stage_dir/Cargo.toml" "$GITHUB_WORKSPACE/pluto_lib" <<'PY'
from pathlib import Path
import sys
import tomllib

manifest = Path(sys.argv[1])
pluto = Path(sys.argv[2]).resolve()
text = manifest.read_text(encoding="utf-8")
data = tomllib.loads(text)
deps = data.get("dependencies", {})
if "pluto_lib" in deps:
    raise SystemExit("staged Tinkers manifest unexpectedly already defines pluto_lib")
if not (pluto / "Cargo.toml").is_file():
    raise SystemExit(f"PlutoLib Cargo.toml not found: {pluto}")
text += (
    "\n[dependencies.pluto_lib]\n"
    f'package = "pluto-lib-newapi"\npath = "{pluto.as_posix()}"\n'
)
manifest.write_text(text, encoding="utf-8")
PY
fi

real_cargo="${HORIZON_REAL_CARGO:-cargo}"
exec "$real_cargo" "$@"
