//! Loader for the generated, source-faithful TConstruct runtime registry.
//! The generator preserves upstream JSON; this module maps the known 1.20.1
//! tool/material modules into the engine's typed model.

use crate::engine::*;
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};

#[derive(Clone, Debug, Default)]
pub struct RuntimeRegistry {
    pub tools: BTreeMap<String, ToolDefinition>,
    pub materials: BTreeMap<MaterialId, MaterialDefinition>,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum RegistryError {
    InvalidJson(String),
    MissingField(String),
    InvalidField(String),
}

impl RuntimeRegistry {
    pub fn from_json(source: &str) -> Result<Self, RegistryError> {
        let root: Value = serde_json::from_str(source)
            .map_err(|error| RegistryError::InvalidJson(error.to_string()))?;
        let tool_values = root.get("tool_definitions").and_then(Value::as_object)
            .ok_or_else(|| RegistryError::MissingField("tool_definitions".into()))?;
        let stats_values = root.get("material_stats").and_then(Value::as_object)
            .ok_or_else(|| RegistryError::MissingField("material_stats".into()))?;
        let trait_values = root.get("material_traits").and_then(Value::as_object)
            .ok_or_else(|| RegistryError::MissingField("material_traits".into()))?;

        let mut registry = Self::default();
        for (name, value) in tool_values {
            let id = namespaced(name);
            registry.tools.insert(id.clone(), parse_tool_definition(&id, value)?);
        }
        for (name, stats) in stats_values {
            let id = namespaced(name);
            let traits = trait_values.get(name).unwrap_or(&Value::Null);
            registry.materials.insert(id.clone(), parse_material(&id, stats, traits));
        }
        Ok(registry)
    }

    pub fn tool(&self, id: &str) -> Option<&ToolDefinition> {
        self.tools.get(id)
    }

    pub fn build_tool(&self, id: &str, parts: Vec<PartInstance>) -> Result<ToolStack, RegistryError> {
        if !self.tools.contains_key(id) {
            return Err(RegistryError::MissingField(format!("tool {id}")));
        }
        Ok(ToolStack::new(id, parts))
    }
}

fn namespaced(id: &str) -> String {
    if id.contains(':') { id.to_owned() } else { format!("tconstruct:{id}") }
}

fn string_id(value: &Value) -> Option<String> {
    value.as_str().map(namespaced)
}

fn parse_tool_definition(id: &str, value: &Value) -> Result<ToolDefinition, RegistryError> {
    let modules = value.get("modules").and_then(Value::as_array)
        .ok_or_else(|| RegistryError::MissingField(format!("{id}.modules")))?;
    let mut parts = Vec::new();
    let mut primary_part = None;
    let mut base_stats = BTreeMap::<StatId, Vec<StatOperation>>::new();
    let mut starting_slots = BTreeMap::new();
    let mut base_traits = Vec::new();
    let mut tool_actions = BTreeSet::new();

    for module in modules {
        let kind = module.get("type").and_then(Value::as_str).unwrap_or("");
        match kind {
            "tconstruct:part_stats" | "tconstruct:tool_parts" => {
                if let Some(items) = module.get("parts").and_then(Value::as_array) {
                    for item in items {
                        let item_id = string_id(item).ok_or_else(|| RegistryError::InvalidField(format!("{id}.parts")))?;
                        let stat_type = part_stat_type(&item_id).unwrap_or_else(|| "tconstruct:unknown".into());
                        parts.push(PartRequirement { item_id, stat_type, scale: 1.0, optional: false });
                    }
                }
                primary_part = module.get("primary_part").and_then(Value::as_u64).map(|n| n as usize);
            }
            "tconstruct:base_stats" => {
                if let Some(stats) = module.get("stats").and_then(Value::as_object) {
                    for (stat, value) in stats {
                        if let Some(number) = value.as_f64() {
                            base_stats.entry(namespaced(stat)).or_default().push(StatOperation::Set(number));
                        }
                    }
                }
            }
            "tconstruct:modifier_slots" => {
                if let Some(slots) = module.get("slots").and_then(Value::as_object) {
                    for (slot, amount) in slots {
                        if let Some(amount) = amount.as_u64() {
                            starting_slots.insert(slot.clone(), amount as u32);
                        }
                    }
                }
            }
            "tconstruct:traits" => {
                if let Some(traits) = module.get("traits").and_then(Value::as_array) {
                    for entry in traits {
                        if let (Some(name), Some(level)) = (
                            entry.get("name").and_then(string_id),
                            entry.get("level").and_then(Value::as_u64),
                        ) {
                            base_traits.push((name, level as u8));
                        }
                    }
                }
            }
            "tconstruct:tool_actions" => {
                if let Some(actions) = module.get("tool_actions").and_then(Value::as_array) {
                    for action in actions.iter().filter_map(Value::as_str) {
                        tool_actions.insert(action.to_owned());
                    }
                }
            }
            _ => {}
        }
    }
    if parts.is_empty() {
        return Err(RegistryError::MissingField(format!("{id}.part_stats")));
    }
    Ok(ToolDefinition { id: id.to_owned(), parts, primary_part, base_stats, starting_slots, base_traits, tool_actions })
}

fn part_stat_type(item_id: &str) -> Option<String> {
    let name = item_id.strip_prefix("tconstruct:").unwrap_or(item_id);
    let stat = match name {
        "pick_head" | "hammer_head" | "small_axe_head" | "broad_axe_head" |
        "small_blade" | "broad_blade" | "adze_head" | "large_plate" => "head",
        "tool_handle" | "tough_handle" => "handle",
        "tool_binding" | "tough_binding" => "binding",
        "bow_limb" => "limb",
        "bow_grip" => "grip",
        "boots_plating" => "plating_boots",
        "chestplate_plating" => "plating_chestplate",
        "helmet_plating" => "plating_helmet",
        "leggings_plating" => "plating_leggings",
        "maille" => "maille",
        "shield_core" => "plating_shield",
        "arrow_head" => "arrow_head",
        "arrow_shaft" => "arrow_shaft",
        "fletching" => "fletching",
        "bowstring" => "bowstring",
        "repair_kit" => "repair_kit",
        "ribcage" => "ribcage",
        "shell" => "shell",
        "laces" => "laces",
        _ => return None,
    };
    Some(format!("tconstruct:{stat}"))
}

fn stat_id(part_type: &str, field: &str) -> Option<&'static str> {
    match field {
        "durability" => Some("tconstruct:durability"),
        "mining_speed" => Some("tconstruct:mining_speed"),
        "melee_attack" | "melee_damage" => Some("tconstruct:attack_damage"),
        "melee_speed" => Some("tconstruct:attack_speed"),
        "mining_tier" => Some("tconstruct:harvest_tier"),
        "armor" => Some("tconstruct:armor"),
        "armor_toughness" => Some("tconstruct:armor_toughness"),
        "knockback_resistance" => Some("tconstruct:knockback_resistance"),
        "accuracy" => Some("tconstruct:accuracy"),
        "draw_speed" => Some("tconstruct:draw_speed"),
        "velocity" => Some("tconstruct:velocity"),
        "projectile_damage" => Some("tconstruct:projectile_damage"),
        "block_amount" => Some("tconstruct:block_amount"),
        "block_angle" => Some("tconstruct:block_angle"),
        "sea_luck" => Some("tconstruct:sea_luck"),
        "lure" => Some("tconstruct:lure"),
        _ => {
            let _ = part_type;
            None
        }
    }
}

fn is_percent_stat(part_type: &str, field: &str) -> bool {
    match part_type {
        "tconstruct:handle" | "tconstruct:grip" => true,
        "tconstruct:limb" => field != "durability",
        _ => false,
    }
}

fn parse_tier(value: &Value) -> Option<u8> {
    let tier = value.as_str()?;
    Some(match tier.rsplit(':').next()? {
        "wood" => 0,
        "stone" => 1,
        "iron" => 2,
        "diamond" => 3,
        "netherite" => 4,
        _ => 0,
    })
}

fn parse_material(id: &str, stats: &Value, traits: &Value) -> MaterialDefinition {
    let mut by_type = BTreeMap::<StatId, Vec<MaterialStat>>::new();
    if let Some(types) = stats.as_object() {
        for (part_type, fields) in types {
            let mut parsed = Vec::new();
            if let Some(values) = fields.as_object() {
                for (field, value) in values {
                    if field == "mining_tier" {
                        if let Some(tier) = parse_tier(value) {
                            parsed.push(MaterialStat { id: "tconstruct:harvest_tier".into(), operation: StatOperation::Tier(tier) });
                        }
                        continue;
                    }
                    if let (Some(stat), Some(number)) = (stat_id(part_type, field), value.as_f64()) {
                        let operation = if is_percent_stat(part_type, field) {
                            StatOperation::Percent(number)
                        } else {
                            StatOperation::Set(number)
                        };
                        parsed.push(MaterialStat { id: stat.into(), operation });
                    }
                }
            }
            by_type.insert(namespaced(part_type), parsed);
        }
    }

    let mut traits_by_part_type = BTreeMap::<StatId, Vec<(ModifierId, u8)>>::new();
    if let Some(defaults) = traits.get("default").and_then(Value::as_array) {
        let default_traits: Vec<_> = defaults.iter().filter_map(|entry| {
            Some((entry.get("name")?.as_str()?.to_owned(), entry.get("level")?.as_u64()? as u8))
        }).collect();
        for stat_type in by_type.keys() {
            traits_by_part_type.insert(stat_type.clone(), default_traits.clone());
        }
    }
    if let Some(per_stat) = traits.get("perStat").and_then(Value::as_object) {
        for (stat_type, entries) in per_stat {
            let parsed = entries.as_array().into_iter().flatten().filter_map(|entry| {
                Some((entry.get("name")?.as_str()?.to_owned(), entry.get("level")?.as_u64()? as u8))
            }).collect();
            traits_by_part_type.insert(namespaced(stat_type), parsed);
        }
    }

    MaterialDefinition {
        id: id.to_owned(),
        stats: by_type,
        traits_by_part_type,
        repair_values: BTreeMap::new(),
        shiny: false,
        rarity: 0,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_real_upstream_pickaxe_definition_and_iron_stats() {
        let source = r#"{
          "tool_definitions": {
            "pickaxe": {"modules":[
              {"type":"tconstruct:part_stats","parts":["tconstruct:pick_head","tconstruct:tool_handle","tconstruct:tool_binding"],"primary_part":0},
              {"type":"tconstruct:base_stats","stats":{"tconstruct:attack_damage":0.5,"tconstruct:attack_speed":1.2}},
              {"type":"tconstruct:modifier_slots","slots":{"abilities":1,"upgrades":3}},
              {"type":"tconstruct:traits","traits":[{"level":1,"name":"tconstruct:pierce"}]},
              {"type":"tconstruct:tool_actions","tool_actions":["pickaxe_dig"]}
            ]}
          },
          "material_stats": {
            "iron": {
              "tconstruct:head":{"durability":250,"mining_speed":6.0,"melee_attack":2.0,"mining_tier":"minecraft:iron"},
              "tconstruct:handle":{"durability":0.1,"mining_speed":0.0,"melee_speed":0.0,"melee_damage":0.0},
              "tconstruct:binding":{}
            }
          },
          "material_traits": {
            "iron":{"default":[{"level":1,"name":"tconstruct:magnetic"}],"perStat":{}}
          }
        }"#;
        let registry = RuntimeRegistry::from_json(source).unwrap();
        let pickaxe = registry.tool("tconstruct:pickaxe").unwrap();
        assert_eq!(pickaxe.parts.len(), 3);
        assert_eq!(pickaxe.starting_slots["upgrades"], 3);
        assert_eq!(pickaxe.primary_part, Some(0));
        let iron = &registry.materials["tconstruct:iron"];
        assert!(iron.traits_by_part_type["tconstruct:head"].iter().any(|t| t.0 == "tconstruct:magnetic"));
        assert!(iron.stats["tconstruct:head"].iter().any(|s| s.id == "tconstruct:durability"));
    }
}
