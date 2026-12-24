# Port: Tinkers' Construct

- Original: Tinkers' Construct 3.12.1, Forge, Minecraft 1.20.1; https://github.com/SlimeKnights/TinkersConstruct
- Licence: MIT for code, textures and binaries as stated by upstream README -> publishable with notices and attribution
- Horizon pin: content-only package; no native SDK pin yet
- Shape: content first; native Rust/wasm gameplay systems planned after SDK/API inspection
- Scope of this version: establish the Horizon package and begin with Seared Bricks while preserving the original Forge source at repository root.

## Behaviour

Evidence: `data:` from upstream generated resources; `docs:` from upstream public project documentation; `assumed:` means the port's adaptation is not original behaviour.
Status: `todo`, `coded`, `done`, `adapted`, `blocked`, `dropped`.
Proof: `rule:`, `host:`, `played:`. No row is marked done until checked in Horizon.

| ID | Behaviour | Evidence | Horizon home | Proof | Status |
|---|---|---|---|---|---|
| B1 | Seared Bricks exist as a placeable block and drop themselves when broken. | `data:` upstream `src/generated/resources/data/tconstruct/loot_tables/blocks/seared_bricks.json`; `docs:` upstream README describes the smeltery blocks. | Horizon block declaration, blockstate, model, item model, loot table. | Not run yet. | coded |
| B2 | Seared Bricks can be crafted from four Seared Stone in a 2x2 grid. | `data:` upstream `src/generated/resources/data/tconstruct/recipes/smeltery/seared/seared_bricks_crafting.json`. | Horizon crafting recipe. | Current prototype instead uses vanilla bricks; exact input item is not ported yet. | adapted |
| B3 | Seared Bricks can be crafted from four Seared Bricks (item) in a 2x2 grid. | `data:` upstream `src/generated/resources/data/tconstruct/recipes/smeltery/seared/seared_bricks_from_brick.json`. | Horizon crafting recipe after Seared Brick item exists. | None. | todo |
| B4 | A tool requires one head and one handle; duplicate required parts are rejected. | `assumed:` provisional model constraint pending comparison against in-game Tinkers behaviour. | Engine-independent Rust rules crate; later adapt to Horizon item data. | `rule:missing_parts_are_rejected`, `rule:duplicate_heads_are_rejected` (passed in GitHub Actions run 7). | coded |
| B5 | Tool head, handle and binding contribute to durability, mining speed, damage and harvest level. | `docs:` upstream public gameplay documentation: https://slimeknights.github.io/docs/gameplay/tinkers-construct-3/; exact arithmetic is `assumed:` in this prototype. | Engine-independent Rust stat calculator; values are explicitly provisional. | `rule:assembled_tool_uses_all_required_parts` (passed in GitHub Actions run 7). | coded |
| B6 | Reinforced, Haste and Sharp prototype modifiers change durability, mining speed and damage. | `assumed:` simple additive prototype modifiers; not yet claimed to match original slot costs or values. | Engine-independent Rust rules crate; persistence still requires Horizon item components/attachments. | `rule:modifiers_change_stats`, `rule:damage_and_repair_are_bounded` (passed in GitHub Actions run 7). | coded |
| B7 | Part Builder and Tool Station provide the core tool crafting/editing loop. | `docs:` upstream public gameplay documentation: https://slimeknights.github.io/docs/gameplay/tinkers-construct-3/ | Menus, recipes and server-side Rust logic; inspect exact menu API before implementation. | None. | todo |
| B8 | Smeltery melts materials, supports alloys and casts parts/ingots. | `docs:` upstream README and gameplay documentation. | Fluid capability, block entities, multiblock and custom recipe logic. | None. | todo |

## Libraries

| Library | What this mod uses from it | Decision and reason |
|---|---|---|
| Mantle | Original Forge-side library dependency. | Do not port or emulate Mantle's Java API. Reimplement only the player-visible Tinkers behaviour on Horizon. |
| Forge / ForgeGradle | Original loader/build environment. | Not used by Horizon; retained only for the original source project. |
| Horizon mod API | Not yet used. | Pin and inspect the exact SDK before writing hooks or parts. |

## API gaps

| Rows | What is missing | Counterpart in NeoForge or Fabric | Request |
|---|---|---|---|
| B4-B8 | Not yet mapped to a concrete pinned SDK hook/Part/attachment/capability. | Menus, item components, block entities, events and registries in Forge/Mantle. | Inspect `cargo horizon-mod hooks --all` and SDK before deciding whether an upstream API request is needed. |

## Compatibility

Only builds that were checked.

| Build | `check` and `fits` | Tests | Played |
|---|---|---|---|
| Horizon Nightly 2026-12-24, SDK build `ee172b7b26ebc080a62d0914363e5e3c4de68c84` | `cargo horizon-mod check`, `.hmod` build and packaged-mod check passed in Actions run 12. | 5/5 engine-independent Rust rule tests passed. | No in-game test yet. |

## Debt

| What | What goes wrong if nobody returns to it |
|---|---|
| Tool arithmetic is a provisional model, not verified Tinkers 3.12.1 arithmetic. | Balance and material traits will differ until each stat is measured or documented. |
| Current recipe uses vanilla bricks as a temporary input. | Progression differs from the original and is not suitable as a faithful release. |
| Block currently reuses the vanilla bricks texture. | Visual fidelity is incomplete; original textures need conversion to Horizon's current model/atlas format. |
| Tool rules crate is not connected to Horizon item components or a menu. | The model can be unit-tested but has no effect in a running game. |
| No actual tool station implementation yet. | The defining Tinkers tool-building experience is absent. |
| No Horizon SDK pin or runtime test. | Code hooks cannot be claimed to compile or work in game. |
