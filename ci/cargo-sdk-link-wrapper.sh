#!/usr/bin/env bash
set -euo pipefail

# cargo-horizon-mod runs Cargo from its staged project directory. Local mod
# dependencies are copied without their .horizon directory, but PlutoLib's
# Cargo.toml intentionally uses the standard .horizon/sdk path. Reuse the
# exact SDK already fetched for the Tinkers project instead of changing either
# package's source manifest or implementation.
if [[ -n "${HORIZON_SHARED_SDK:-}" && -d "${HORIZON_SHARED_SDK}/api/crates/horizon-mod-api" ]]; then
  dependency="../pluto_lib"
  dependency_sdk="${dependency}/.horizon/sdk"
  if [[ -f "${dependency}/Cargo.toml" && ! -e "$dependency_sdk" ]]; then
    mkdir -p "${dependency}/.horizon"
    ln -s "${HORIZON_SHARED_SDK}" "$dependency_sdk"
  fi
fi

real_cargo="${HORIZON_REAL_CARGO:-cargo}"
exec "$real_cargo" "$@"
