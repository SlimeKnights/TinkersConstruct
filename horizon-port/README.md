# Tinkers' Construct for Horizon

A clean-room, Horizon-native reimplementation of Tinkers' Construct. This is not a Forge jar and does not load Java classes.

## Status

This is an early content slice, not a complete port. The first block, Seared Bricks, is declared as Horizon content. The repository's original Forge 1.20.1 project remains at the repository root and is not modified by this port.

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

- The first Seared Bricks recipe is a temporary vanilla-brick recipe. It is not yet the original seared-stone / smeltery progression.
- The block currently uses a vanilla bricks texture. Original textures have not yet been converted to Horizon's current resource/model formats.
- Tool crafting, material stats, modifiers, persistent tool data, Part Builder, Tool Station, fluids, casting, alloying and the smeltery are not implemented yet.
- No Rust hook code is included yet; the first slice deliberately uses the simpler content route until the exact Horizon SDK and API surface are pinned and inspected.

## Credits and licence

Ported from Tinkers' Construct by SlimeKnights. Original project: https://github.com/SlimeKnights/TinkersConstruct. The original project states that its code, textures and binaries are MIT-licensed; see `LICENSE`. This port preserves the upstream copyright notice. Horizon is a separate project and is not affiliated with SlimeKnights.
