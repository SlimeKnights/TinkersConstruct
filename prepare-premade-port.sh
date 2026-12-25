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
import re
manifest = re.sub(
    r"(?ms)^# The same SDK's core crate, depended on directly.*?^horizon-core = \{[^\n]*\}\n",
    "",
    manifest,
)
manifest = re.sub(r"(?m)^horizon-core\s*=.*\n", "", manifest)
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

# Port the remaining game-internal types to the public mod_api vocabulary.
# The pinned SDK re-exports Compound, Tag and RandomSource; JavaString keys
# are constructed through the map's inferred key type (String: Into<JavaString>).
python3 - <<'PY'
from pathlib import Path

def replace(path, old, new):
    file = Path("pluto_lib") / path
    source = file.read_text(encoding="utf-8")
    if old not in source:
        raise SystemExit(f"{file}: expected source fragment not found: {old!r}")
    source = source.replace(old, new)
    file.write_text(source, encoding="utf-8", newline="\n")

# NBT values are part of mod_api's supported vocabulary, not a direct
# dependency on Horizon's private engine crate.
replace("src/behavior/convert.rs",
    "use horizon_core::nbt::{Compound, JavaString, Tag};",
    "use mod_api::{Compound, Tag};")
replace("src/behavior/convert.rs",
    "fn key(name: &str) -> JavaString {\n    JavaString::from(name)\n}\n\n", "")
convert = Path("pluto_lib/src/behavior/convert.rs")
source = convert.read_text(encoding="utf-8")
source = source.replace("&key(name)", "&name.into()")
source = source.replace("key(name)", "name.into()")
source = source.replace('JavaString::from(v.as_str())', 'v.as_str().into()')
source = source.replace('JavaString::from(key.as_str())', 'key.as_str().into()')
source = source.replace('JavaString::from(k)', 'k.into()')
source = source.replace('JavaString::from("x")', '"x".into()')
import re
source = re.sub(r'key\(("[^"]+")\)', r'\1.into()', source)
if 'key("minecraft:' in source:
    raise SystemExit("convert.rs still calls the removed key helper")
if "horizon_core" in source or "JavaString" in source or "fn key(" in source:
    raise SystemExit("convert.rs still contains private NBT types or the old key helper")
convert.write_text(source, encoding="utf-8", newline="\n")

replace("src/behavior/recipes.rs",
    "use horizon_core::nbt::Compound;",
    "use mod_api::Compound;")
replace("src/behavior/recipes.rs",
    "use horizon_core::nbt::{JavaString, Tag};",
    "use mod_api::Tag;")
recipes = Path("pluto_lib/src/behavior/recipes.rs")
source = recipes.read_text(encoding="utf-8")
source = source.replace("JavaString::from(k)", "k.into()")
source = source.replace('JavaString::from("minecraft:iron_ingot")', '"minecraft:iron_ingot".into()')
if "horizon_core" in source or "JavaString" in source:
    raise SystemExit("recipes.rs still contains private NBT types")
recipes.write_text(source, encoding="utf-8", newline="\n")

replace("src/behavior/world.rs",
    "use horizon_core::random::RandomSource as _;",
    "use mod_api::RandomSource as _;")
replace("src/behavior/entity_actions.rs",
    "horizon_core::nbt::Compound::default()",
    "mod_api::Compound::default()")
replace("src/behavior/loot.rs",
    "horizon_core::nbt::Tag::Compound",
    "mod_api::Tag::Compound")

# Reads must not insert the attachment's default: preserve the old
# get-if-present behavior while using the mutable store required by 26.4.1.
player_ops = Path("pluto_lib/src/behavior/player_ops.rs")
source = player_ops.read_text(encoding="utf-8")
source = source.replace(
    "let host = self.host()?;\n        let stored = PLAYER_ATTACHMENTS.get(host, Holder::Player(player)).ok()?;",
    "let host = self.server_mut()?;\n        let stored = PLAYER_ATTACHMENTS.get_existing(host, Holder::Player(player)).ok()??;"
)
source = source.replace(
    "PLAYER_ATTACHMENTS.get(host, Holder::Player(player)).ok()\n                .and_then(|stored| serde_json::from_str(&stored).ok())",
    "PLAYER_ATTACHMENTS.get_existing(host, Holder::Player(player)).ok().flatten()\n                .and_then(|stored| serde_json::from_str(&stored).ok())"
)
if "horizon_core" in source:
    raise SystemExit("player_ops.rs still contains private horizon_core references")
player_ops.write_text(source, encoding="utf-8", newline="\n")

for path in (
    "convert.rs", "recipes.rs", "world.rs", "entity_actions.rs", "loot.rs", "player_ops.rs"
):
    source = (Path("pluto_lib/src/behavior") / path).read_text(encoding="utf-8")
    if "horizon_core" in source:
        raise SystemExit(f"{path} still references horizon_core")
PY

# Keep JSON owned by the public mod API at the event boundary, and convert
# through JSON text before handing it to PlutoLib's independently compiled
# pure API. The two serde_json crate instances are distinct Rust types.
python3 - <<'PY'
from pathlib import Path

file = Path("pluto_lib/src/behavior/loot.rs")
source = file.read_text(encoding="utf-8")

old = '''    let context = loot_api_v2::LootFunctionContext {
        kind: event.kind.to_owned(),
        data: event.data.clone(),
'''
new = '''    let Ok(data) = serde_json::from_str(&event.data.to_string()) else {
        return;
    };
    let context = loot_api_v2::LootFunctionContext {
        kind: event.kind.to_owned(),
        data,
'''
if old not in source:
    raise SystemExit("loot_function JSON boundary did not match")
source = source.replace(old, new)

old = '''pub fn loot_table_load(event: &mut mod_api::LootTableLoadEvent<'_>) {
    let edited = loot_api_v2::modify(event.id, event.table.clone());
    *event.table = edited;
}
'''
new = '''pub fn loot_table_load(event: &mut mod_api::LootTableLoadEvent<'_>) {
    let Ok(table) = serde_json::from_str(&event.table.to_string()) else {
        return;
    };
    let edited = loot_api_v2::modify(event.id, table);
    let Ok(edited) = mod_api::serde_json::from_str(&edited.to_string()) else {
        return;
    };
    *event.table = edited;
}
'''
if old not in source:
    raise SystemExit("loot_table_load JSON boundary did not match")
source = source.replace(old, new)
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

# Build-time SDK path bridging is handled by ci/cargo-sdk-link-wrapper.sh.
