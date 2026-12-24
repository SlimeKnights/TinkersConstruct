# Tinkers' Construct for Horizon

A clean-room, Horizon-native reimplementation of Tinkers' Construct. This is not a Forge jar and does not load Java classes.

## Status

This is an early port, not a complete gameplay conversion. Seared Bricks is the first block and has been confirmed working in-game by a tester. The original Forge 1.20.1 project remains at the repository root and is not modified by this port.

## Original assets

The build workflow checks out the original SlimeKnights repository at pinned revision `3975c82d58b343fbc87e53919b211fb04ae42751` and imports both:

- `src/main/resources/assets/tconstruct` — authored textures, language files, models and other assets.
- `src/generated/resources/assets/tconstruct` — generated blockstates, models and generated assets.

The generated resource directory is copied after the authored resources so generated definitions take precedence. The import is reproducible and retains the original MIT attribution in `LICENSE`. The importer deliberately does not copy Forge/Mantle Java code or the upstream data pack wholesale: Forge recipe, registry, loot and machine schemas need conversion to Horizon rather than blind copying.

To import assets locally:

```sh
bash tools/import-upstream-assets.sh /path/to/TinkersConstruct horizon-port
```

## Build

Requires Rust/Cargo 1.95+ and the Horizon mod tooling:

```sh
cargo install --locked --git https://github.com/horizon-rust/horizon cargo-horizon-mod
cd horizon-port
cargo horizon-mod check
cargo horizon-mod build
```

The package is written to `target/horizon-mod/tconstruct.hmod`. Install it in the Horizon instance's `horizon-mods/` folder and enable it with `mod.tconstruct:true` in `horizon-mods.txt`.

## Current differences and limitations

- The first Seared Bricks recipe is a temporary vanilla-brick recipe. It is not yet the original Seared Stone / Smeltery progression.
- Original upstream art and resource definitions are imported into the build package except namespace-root `Credits.txt` and `sounds.json`, which Horizon's current validator rejects. Sound mappings and some models/custom resource behaviours need Horizon-specific adaptation.
- Tool crafting, material stats, modifiers, persistent tool data, Part Builder, Tool Station, fluids, casting, alloying and the Smeltery are not implemented yet.
- The engine-independent Rust tool rules are a prototype and are not yet connected to in-game items or hooks.

## Credits and licence

Ported from Tinkers' Construct by SlimeKnights. The original project states that its code, textures and binaries are MIT-licensed; see `LICENSE`. This port preserves the upstream copyright notice. Horizon is a separate project and is not affiliated with SlimeKnights.
