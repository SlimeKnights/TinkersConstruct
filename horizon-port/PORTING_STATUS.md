# Tinkers' Construct — Horizon port status

The port is isolated in `horizon-port/`; the original Forge project at the repository root is untouched.

## Audit result

The original `1.20.1` branch is the upstream Java/Forge Tinkers' Construct source, not a Rust port. Its head is pinned at `3975c82d58b343fbc87e53919b211fb04ae42751` for asset import.

The source project is Tinkers' Construct 3.12.1 for Minecraft 1.20.1 / Forge 47.4.0 / Java 17. Its upstream README states that code, textures and binaries are MIT-licensed. The Horizon port carries the MIT notice and records `ported_from` metadata.

## What is implemented

- First native item slice: a registered `tconstruct:pickaxe` content item based on the vanilla iron pickaxe template, with a Horizon `ItemPart` tooltip attachment. This is an initial usable item shell, not yet the Part Builder-assembled Tinkers tool system; its current mining/durability behavior is inherited from the iron pickaxe template.
- Native code is pinned to Horizon SDK build `ee172b7b26ebc080a62d0914363e5e3c4de68c84`; CI now compiles the native crate against that exact SDK before packaging.

- Horizon manifest and the first content block, Seared Bricks.
- Seared Bricks blockstate, model, item model, language entry, loot table and provisional recipe.
- A GitHub Actions importer that checks out the pinned upstream source and imports the complete authored and generated `assets/tconstruct` resource trees into the package build.
- Original textures, language files, models, blockstates and other resource assets are included in the generated package build except namespace-root `Credits.txt` and `sounds.json`, which are excluded because Horizon's validator rejects them; imported definitions still require compatibility review.
- Engine-independent Rust rules prototype for tool parts, materials, modifiers, durability and repair.
- CI validates, builds and uploads the `.hmod` package.

## Platform facts

Horizon is a Rust rewrite of Minecraft: Java Edition, not Bedrock Edition. It does not load Forge jars or Java classes. A Horizon mod is a `.hmod` package containing a `horizon-mod.toml` manifest, assets/data, and optionally Rust code using the exact-build `horizon-mod-api` SDK (or a WebAssembly build).

Forge, Mantle, ForgeGradle, Java registries/events and mixins must be replaced by Horizon data formats, hooks, Parts, attachments, capabilities and menus. This is a behavioural rewrite, not a source-to-source translation.

## Verification

- Seared Bricks was tested in-game by the user and appeared correctly with no reported issue.
- Earlier GitHub Actions run 12 passed Rust rule tests, Horizon tooling installation, content validation, package build and package validation.
- The upstream asset import is part of CI. The first run exposed a Horizon validator restriction on namespace-root asset files; the importer now excludes `Credits.txt` and `sounds.json`, retaining provenance and MIT attribution separately. The corrected build still needs validation.
- Tool rules are not yet connected to in-game items.
- No Smeltery, casting, tool station, modifiers or complete tool gameplay is implemented.

## Next implementation priorities

1. Validate the full imported asset pack in Horizon and identify model/resource formats that need conversion.
2. Convert static content declarations and recipes into Horizon's native data formats, preserving upstream IDs, names, textures and progression.
3. Pin an available Horizon SDK, inspect the actual hook/Part/attachment/menu API, and implement persistent tool data and material/stat rules.
4. Implement a working tool-part → assembled tool → modifier loop, with rule tests and a Horizon in-game save/reload test.
5. Add Part Builder, Tool Station, Smeltery, fluids, casting, alloying, multiplayer behaviour and remaining content in tested slices.

Never report a feature as complete merely because its source file exists. Use `PORT.md` to distinguish coded, adapted, tested and played behaviour.
