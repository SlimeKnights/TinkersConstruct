# Premade Tinkers' Construct port

This branch switches away from the provisional hand-written gameplay layer and
stages the premade Horizon-native Tinkers implementation from
[sofia-gros/horizon-mods](https://github.com/sofia-gros/horizon-mods).

## Fixed inputs

- Upstream implementation: `sofia-gros/horizon-mods`
- Upstream commit: `512627ed7e618538fad9d27da3620c5f7d20e78a`
- Target game: Horizon `26.4.1`
- Horizon SDK: `ee172b7b26ebc080a62d0914363e5e3c4de68c84`
- Mixins: `4b21053b491513f3991272cca1898e39889de06c`

The workflow checks out the pinned upstream source, stages its complete
`tconstruct-horizon` project (Rust modules, data, and assets), patches only
the native compatibility pins, and compiles/packages it with the SDK revision
used by the earlier port. The previous provisional implementation remains
available in the `horizon-port` branch; this branch replaces it only in its
own history.

The upstream repository's README/release notes describe substantial existing
gameplay, including material-to-part-to-tool construction, tool use/repair,
stations, modifiers, fluids, and smeltery/casting. A successful compile and
package check will not by itself prove all gameplay works on Horizon 26.4.1;
that still requires in-game validation.
