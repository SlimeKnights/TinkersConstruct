# Tinkers' Construct — Horizon port status

The port is isolated in `horizon-port/`; the original Forge project at the repository root is untouched.

## Audit result

The original `1.20.1` branch is the upstream Java/Forge Tinkers' Construct source, not a Rust port. Its head was the upstream head at audit time, and no Rust/Cargo/Horizon implementation from the earlier Copilot attempt was detectable in the repository.

The source project is Tinkers' Construct 3.12.1 for Minecraft 1.20.1 / Forge 47.4.0 / Java 17. Its upstream README states that code, textures and binaries are MIT-licensed. The Horizon port carries the MIT notice and records `ported_from` metadata.

## What has been added on `horizon-port`

- `horizon-mod.toml`: Horizon content-mod manifest using the original `tconstruct` namespace.
- `data/tconstruct/horizon/block/seared_bricks.json`: first block declaration, based on the vanilla bricks block.
- Blockstate, model, item model and English display name for Seared Bricks.
- Block loot table.
- A provisional 2x2 crafting recipe. It currently uses vanilla bricks as an explicit temporary adaptation; it does not yet reproduce the original Seared Stone / Seared Brick progression.
- `PORT.md`: behaviour-by-behaviour evidence, status, API gaps and technical debt.
- `README.md` and `LICENSE`: build instructions, current limitations and upstream attribution.
- `.github/workflows/horizon-port.yml`: GitHub Actions job to install Horizon's mod tool, validate, package and upload the `.hmod` artifact.

## Platform facts

Horizon is a Rust rewrite of Minecraft: Java Edition, not Bedrock Edition. It does not load Forge jars or Java classes. A Horizon mod is a `.hmod` package containing a `horizon-mod.toml` manifest, assets/data, and optionally Rust code using the exact-build `horizon-mod-api` SDK (or a WebAssembly build).

Forge, Mantle, ForgeGradle, Java registries/events and mixins must be replaced by Horizon data formats, hooks, Parts, attachments, capabilities and menus. This is a behavioural rewrite, not a source-to-source translation.

## Current verification

- GitHub files have been committed to `horizon-port` and fetched back to confirm their contents.
- The GitHub Actions workflow file is present on the branch.
- GitHub Actions run 7 successfully compiled and passed all five engine-independent Rust tool-rule tests.
- GitHub Actions run 12 completed successfully: Rust rule tests, Horizon mod-tool installation, content validation, `.hmod` build, packaged-mod validation and artifact upload all passed.
- The generated `tconstruct-horizon-hmod` artifact is available from the run page.
- No in-game test has been performed; successful packaging is not proof of gameplay compatibility.
- The current content slice is a starting point only. It is not a complete or faithful gameplay port.

## Next implementation priorities

1. Get the CI workflow to run and fix all Horizon manifest/content validation errors.
2. Convert the remaining static Tinkers content into Horizon's current data formats, preserving namespaced IDs and attribution.
3. Pin an available Horizon SDK, inspect the actual hook/Part/attachment/menu API, and implement persistent tool data and the material/stat rules.
4. Implement a working tool-part → assembled tool → modifier loop, with rule tests and a Horizon in-game save/reload test.
5. Add Part Builder, Tool Station, smeltery, fluids, casting, alloying, multiplayer behaviour and the remaining content in tested slices.

Never report a feature as complete merely because its source file exists. Use `PORT.md` to distinguish coded, adapted, tested and played behaviour.
