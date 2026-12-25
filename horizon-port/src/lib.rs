//! Native gameplay hooks for the Horizon Tinkers' Construct port.
use mod_api::{self, ClientHost, Hooks, ItemPart, Registrar, RegistrationContext, Text, TooltipEvent};
mod engine;
mod registry;

use registry::RuntimeRegistry;

const RUNTIME_REGISTRY: &str = include_str!("../data/tconstruct/tinkering/tool_runtime_registry.json");

#[derive(Default)]
struct TinkersConstruct;

/// Native attachment for a TConstruct tool definition. The data-backed engine
/// supplies its part layout; the next adapter layer will persist assembled
/// material/modifier state on the Horizon item stack.
struct TinkersToolPart {
    tool_id: String,
    part_count: usize,
}

#[mod_api::horizon_part]
impl ItemPart for TinkersToolPart {
    fn tooltip(&self, _host: &dyn ClientHost, event: &mut TooltipEvent<'_>) {
        event.lines.push((Text::literal(format!("Tinkers' Construct · {}", self.tool_id)), u32::MAX));
        event.lines.push((Text::literal(format!("Part slots: {}", self.part_count)), u32::MAX));
    }
}

#[mod_api::horizon_mod]
impl Hooks for TinkersConstruct {
    fn register(&self, registrar: &mut dyn Registrar, _context: &RegistrationContext) {
        let registry = RuntimeRegistry::from_json(RUNTIME_REGISTRY)
            .expect("generated TConstruct runtime registry must be valid");

        // Attach the native item behaviour to every upstream tool definition,
        // rather than just the original sample pickaxe.
        for (tool_id, definition) in &registry.tools {
            let item = registrar.item_key(tool_id);
            registrar.item_part(item, TinkersToolPart {
                tool_id: tool_id.clone(),
                part_count: definition.parts.len(),
            });
        }

        // Ensure all parts referenced by the registered tool definitions are
        // known to the Horizon item registry and share the native item tooltip.
        let mut parts = std::collections::BTreeSet::new();
        for definition in registry.tools.values() {
            for part in &definition.parts {
                parts.insert(part.item_id.clone());
            }
        }
        for part_id in parts {
            let item = registrar.item_key(&part_id);
            registrar.item_part(item, TinkersToolPart {
                tool_id: part_id.clone(),
                part_count: 1,
            });
        }
    }
}
