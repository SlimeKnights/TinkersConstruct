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

# Use Horizon's supported attachment API. Game-internal crates such as
# horizon-core are not direct mod dependencies and are not copied into the
# native build's staged SDK graph.
python3 - <<'PY'
from pathlib import Path

cargo = Path("pluto_lib/Cargo.toml")
manifest = cargo.read_text(encoding="utf-8")
manifest = manifest.replace(
    "# The same SDK's core crate, depended on directly (as horizon-mod-api\n"
    "# itself does) because the event records name its NBT types\n"
    "# (horizon_core::nbt::{Tag, Compound}) and mod_api does not re-export\n"
    "# the crate. No other dependency was added for the behaviour phase.\n"
    "horizon-core = { path = \".horizon/sdk/api/crates/horizon-core\" }\n",
    ""
)
cargo.write_text(manifest, encoding="utf-8", newline="\n")
if "horizon-core =" in manifest:
    raise SystemExit("PlutoLib must use the mod API attachment surface, not horizon-core directly")

file = Path("pluto_lib/src/behavior/player_ops.rs")
source = file.read_text(encoding="utf-8")
source = source.replace(
    "use crate::pure::player_api::{self, EffectInstance, FoodStatus, PlayerOps, StackData};\n",
    "use crate::pure::player_api::{self, EffectInstance, FoodStatus, PlayerOps, StackData};\n"
    "use mod_api::{AttachmentCodec, AttachmentError, AttachmentType, Compound, Holder, Tag};\n"
)
start = source.index("/// The attachments compound inside a player's persistent data,")
end = source.index("\nimpl PlayerOps for HostPlayerOps {", start)
attachment_type = '''/// PlutoLib's per-player attachment map, stored through Horizon's supported
/// attachment API so it is persisted and copied according to the declared policy.
static PLAYER_ATTACHMENTS: AttachmentType<String> = AttachmentType {
    namespace: "pluto",
    name: "attachments",
    default: || "{}".to_owned(),
    codec: Some(AttachmentCodec {
        encode: |json| {
            Ok([("json".into(), Tag::String(json.as_str().into()))].into())
        },
        decode: |data: &Compound| match data.get(&"json".into()) {
            Some(Tag::String(value)) => Ok(value.to_string_lossy()),
            _ => Err(AttachmentError::Decode),
        },
    }),
    copy_on_death: false,
    sync: false,
};
'''
source = source[:start] + attachment_type + source[end:]
old_get = '''    fn attachment_get(&mut self, player: u128, id: &str) -> Option<String> {
        let host = self.host()?;
        let target = host.player(player)?;
        let mut data = target.persistent_data(host)?;
        let attachments = attachments_of(&mut data, false)?;
        match attachments.get(&horizon_core::nbt::JavaString::from(id)) {
            Some(horizon_core::nbt::Tag::String(value)) => Some(value.to_string_lossy()),
            _ => None,
        }
    }
'''
new_get = '''    fn attachment_get(&mut self, player: u128, id: &str) -> Option<String> {
        let host = self.host()?;
        let stored = PLAYER_ATTACHMENTS.get(host, Holder::Player(player)).ok()?;
        let values: std::collections::BTreeMap<String, String> =
            serde_json::from_str(&stored).ok()?;
        values.get(id).cloned()
    }
'''
if old_get not in source:
    raise SystemExit("attachment_get source block did not match")
source = source.replace(old_get, new_get)
old_set = '''    fn attachment_set(&mut self, player: u128, id: &str, json: &str) -> bool {
        let Some(host) = self.server_mut() else { return false };
        let Some(target) = host.player(player) else { return false };
        let host_ref: &dyn mod_api::Host = host;
        let mut data = target.persistent_data(host_ref).unwrap_or_default();
        let Some(attachments) = attachments_of(&mut data, true) else { return false };
        attachments.insert(
            horizon_core::nbt::JavaString::from(id),
            horizon_core::nbt::Tag::String(horizon_core::nbt::JavaString::from(json)),
        );
        target.set_persistent_data(host, data).is_ok()
    }
'''
new_set = '''    fn attachment_set(&mut self, player: u128, id: &str, json: &str) -> bool {
        let Some(host) = self.server_mut() else { return false };
        let mut values: std::collections::BTreeMap<String, String> =
            PLAYER_ATTACHMENTS.get(host, Holder::Player(player)).ok()
                .and_then(|stored| serde_json::from_str(&stored).ok())
                .unwrap_or_default();
        values.insert(id.to_owned(), json.to_owned());
        let Ok(stored) = serde_json::to_string(&values) else { return false };
        PLAYER_ATTACHMENTS.set(host, Holder::Player(player), stored).is_ok()
    }
'''
if old_set not in source:
    raise SystemExit("attachment_set source block did not match")
source = source.replace(old_set, new_set)
file.write_text(source, encoding="utf-8", newline="\n")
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
