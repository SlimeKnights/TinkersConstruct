# Tinkers' Construct — Horizon port status

This directory is the new Horizon port workstream. The original Forge project remains untouched at the repository root.

## Audit result (2026-12-24)

The existing `1.20.1` branch is the upstream Java/Forge Tinkers' Construct source, not a Rust port:
- It is a fork of `SlimeKnights/TinkersConstruct`.
- Its head is `3975c82d58b343fbc87e53919b211fb04ae42751`, which is also the upstream repository's current head at the time of this audit.
- The branch uses Gradle, ForgeGradle, Java 17, Minecraft 1.20.1 and Forge 47.4.0.
- The repository has no Rust source files, Cargo manifest/lockfile, Horizon mod manifest, or Horizon mod package.
- There are no GitHub Actions workflow runs, pull requests, or issues in this fork.

Therefore, the earlier Copilot attempt has not left a detectable implementation in this repository. No Java source has been converted yet.

## Target platform clarification

Horizon is a Rust rewrite of **Minecraft: Java Edition**, not Bedrock Edition. A Horizon mod is packaged as a `.hmod` and can contain:
- a `horizon-mod.toml` manifest;
- `assets/` and `data/` content;
- Rust code using Horizon's mod API, compiled against the exact Horizon build SDK (or a WebAssembly build where suitable).

Forge classes, registries, events, mixins, Mantle APIs and ForgeGradle cannot be carried across as-is. They need to be mapped to Horizon content formats and mod API capabilities, or reimplemented.

## Porting approach

Keep this port isolated from the upstream Java sources. Do not delete or rewrite the original Forge project.

### Milestone 0 — repository and API foundation
- [x] Preserve the original Forge source and history.
- [x] Create an isolated `horizon-port/` workstream.
- [x] Record the source/target compatibility findings.
- [ ] Generate a fresh Horizon native-mod scaffold with `cargo horizon-mod new` using a supported SDK build.
- [ ] Add a reproducible build/check workflow after the pinned SDK and toolchain are known.

### Milestone 1 — smallest playable vertical slice
- [ ] Register one Tinkers material and its item(s).
- [ ] Add a basic tool-part crafting path and a working tool assembly recipe.
- [ ] Persist the assembled tool's material/stats as item data.
- [ ] Add one modifier and verify it survives save/reload.
- [ ] Add automated tests or a repeatable in-game test checklist.

### Milestone 2 — core Tinkers systems
- [ ] Part Builder / pattern workflow.
- [ ] Tool station and tool replacement/swapping.
- [ ] Material traits and modifier slots.
- [ ] Tool durability, mining speed, attack damage and harvest rules.
- [ ] Repair and recycling.

### Milestone 3 — smeltery and content expansion
- [ ] Fluids and molten-metal representation.
- [ ] Smeltery multiblock, fuel, casting and alloying.
- [ ] Seared/scorched blocks and related structures.
- [ ] Expand materials, tools, modifiers, mobs and world content.
- [ ] Balance, multiplayer checks, localization and documentation.

## Porting rules

1. Prefer Horizon's documented content formats for static blocks, items, recipes, tags, loot, models and textures.
2. Use Rust hooks/parts only where gameplay needs logic that data files cannot express.
3. Do not invent Forge compatibility shims or assume Mantle exists on Horizon.
4. Port behavior, not Java class structure. Write a behavior specification and tests for each subsystem.
5. Preserve upstream MIT notices and attribution for any reused code/assets. Keep a clear record of original versus newly written files.
6. Pin every build to an exact Horizon SDK/build. A mod that compiles against one build is not automatically compatible with all builds.

## Current status

**Not yet a working mod.** This commit establishes the isolated port workstream and documents the audit. The next implementation task is to generate and verify the Horizon mod scaffold against a real supported SDK, then implement the first material-to-tool vertical slice.
