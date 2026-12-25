//! Native gameplay hooks for the Horizon Tinkers' Construct port.
use mod_api::{self, ClientHost, Hooks, ItemPart, Registrar, RegistrationContext, Text, TooltipEvent};

#[derive(Default)]
struct TinkersConstruct;

/// First native item behaviour. The initial pickaxe shell currently inherits
/// vanilla iron-pickaxe mining and durability until the modular tool pipeline lands.
struct TinkersToolPart;

#[mod_api::horizon_part]
impl ItemPart for TinkersToolPart {
    fn tooltip(&self, _host: &dyn ClientHost, event: &mut TooltipEvent<'_>) {
        event.lines.push((Text::literal("Tinkers' Construct · Horizon port"), u32::MAX));
        event.lines.push((Text::literal("Modular tool system: in progress"), u32::MAX));
    }
}

#[mod_api::horizon_mod]
impl Hooks for TinkersConstruct {
    fn register(&self, registrar: &mut dyn Registrar, _context: &RegistrationContext) {
        let pickaxe = registrar.item_key("tconstruct:pickaxe");
        registrar.item_part(pickaxe, TinkersToolPart);
    }
}
