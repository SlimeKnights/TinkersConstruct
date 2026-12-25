//! In-crate tool-stack rules adapted from the pinned TConstruct 1.20.1 source.
//!
//! Upstream reference: ToolStack.rebuildStats, MaterialStatsModule, and
//! ModifierStatsBuilder at revision 3975c82d58b343fbc87e53919b211fb04ae42751.
//! The Horizon adapter must persist this state on item components and invoke
//! rebuild after material/modifier changes.

use std::collections::{BTreeMap, BTreeSet};

pub type StatId = String;
pub type MaterialId = String;
pub type ModifierId = String;
pub type SlotId = String;

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum StatOperation {
    /// Mirrors FloatToolStat.update: zeroes the default base and adds this contribution.
    Set(f64),
    Add(f64),
    /// Adds a percentage factor; 0.25 means +25%, matching FloatToolStat.percent.
    Percent(f64),
    Multiply(f64),
    /// Tier stats are not scaled; the maximum tier wins.
    Tier(u8),
}

#[derive(Clone, Debug, PartialEq)]
pub struct StatAccumulator {
    base: f64,
    additive: f64,
    percent: f64,
    multiplier: f64,
    tier: Option<u8>,
}

impl Default for StatAccumulator {
    fn default() -> Self {
        Self {
            base: 0.0,
            additive: 0.0,
            percent: 0.0,
            multiplier: 1.0,
            tier: None,
        }
    }
}

impl StatAccumulator {
    /// ToolStats defaults and bounds from the pinned TConstruct stat classes.
    pub fn for_stat(id: &str) -> Self {
        let (default, _, _) = stat_limits(id);
        Self { base: default, ..Self::default() }
    }

    pub fn finish_for(&self, id: &str) -> f64 {
        let value = self.finish();
        let (_, min, max) = stat_limits(id);
        value.clamp(min, max)
    }

    pub fn apply(&mut self, operation: StatOperation) {
        match operation {
            StatOperation::Set(value) => {
                self.base = 0.0;
                self.additive += value;
            }
            StatOperation::Add(value) => {
                self.additive += value;
            }
            StatOperation::Percent(value) => {
                self.percent += value;
            }
            StatOperation::Multiply(value) => {
                self.multiplier *= value;
            }
            StatOperation::Tier(value) => {
                self.tier = Some(self.tier.map_or(value, |old| old.max(value)));
            }
        }
    }

    pub fn finish(&self) -> f64 {
        (self.base + self.additive) * (1.0 + self.percent) * self.multiplier
    }

    pub fn tier(&self) -> Option<u8> {
        self.tier
    }
}

fn stat_limits(id: &str) -> (f64, f64, f64) {
    match id {
        "tconstruct:durability" => (1.0, 1.0, i32::MAX as f64),
        "tconstruct:use_item_speed" => (0.2, 0.0, 1.0),
        "tconstruct:attack_damage" => (0.0, 0.0, 2048.0),
        "tconstruct:attack_speed" | "tconstruct:draw_speed" | "tconstruct:velocity" => (1.0, 0.0, 1024.0),
        "tconstruct:mining_speed" => (1.0, 0.1, 2048.0),
        "tconstruct:armor" => (0.0, 0.0, 30.0),
        "tconstruct:armor_toughness" => (0.0, 0.0, 20.0),
        "tconstruct:knockback_resistance" => (0.0, 0.0, 1.0),
        "tconstruct:block_amount" => (5.0, 0.0, 2048.0),
        "tconstruct:block_angle" => (120.0, 0.0, 180.0),
        "tconstruct:accuracy" => (0.75, 0.1, 1.0),
        "tconstruct:projectile_damage" => (2.0, 0.0, 1024.0),
        "tconstruct:water_inertia" => (0.6, 0.01, 0.99),
        "tconstruct:sea_luck" => (0.0, 0.0, 1024.0),
        "tconstruct:lure" => (0.0, 0.0, 5.0),
        "tconstruct:overslime" => (0.0, 0.0, i16::MAX as f64),
        "tconstruct:hunger" | "tconstruct:saturation" => (0.0, 0.0, 200.0),
        "tconstruct:eat_duration" => (16.0, 0.0, 100.0),
        "tconstruct:edible_counter_chance" => (0.0, 0.0, 1.0),
        "tconstruct:tank_capacity" => (0.0, 0.0, i32::MAX as f64),
        _ => (0.0, f64::MIN, f64::MAX),
    }
}

#[derive(Clone, Debug, PartialEq)]
pub struct MaterialStat {
    pub id: StatId,
    pub operation: StatOperation,
}

#[derive(Clone, Debug, PartialEq)]
pub struct MaterialDefinition {
    pub id: MaterialId,
    pub stats: BTreeMap<StatId, Vec<MaterialStat>>,
    /// Traits keyed by the material stat type (head, handle, plating, etc.).
    pub traits_by_part_type: BTreeMap<StatId, Vec<(ModifierId, u8)>>,
    /// Maximum durability restored when this material repairs a matching part.
    pub repair_values: BTreeMap<StatId, u32>,
    pub shiny: bool,
    pub rarity: u8,
}

#[derive(Clone, Debug, PartialEq)]
pub struct PartRequirement {
    pub item_id: String,
    pub stat_type: StatId,
    pub scale: f64,
    pub optional: bool,
}

#[derive(Clone, Debug, PartialEq)]
pub struct ToolDefinition {
    pub id: String,
    pub parts: Vec<PartRequirement>,
    pub primary_part: Option<usize>,
    pub base_stats: BTreeMap<StatId, Vec<StatOperation>>,
    pub starting_slots: BTreeMap<SlotId, u32>,
    pub base_traits: Vec<(ModifierId, u8)>,
    pub tool_actions: BTreeSet<String>,
}

#[derive(Clone, Debug, PartialEq)]
pub struct PartInstance {
    pub item_id: String,
    pub material_id: MaterialId,
}

#[derive(Clone, Debug, PartialEq)]
pub struct ModifierDefinition {
    pub id: ModifierId,
    pub max_level: u8,
    pub slot_type: Option<SlotId>,
    pub stat_effects: BTreeMap<StatId, Vec<StatOperation>>,
    pub grants_slots: BTreeMap<SlotId, u32>,
    pub grants_traits: Vec<(ModifierId, u8)>,
}

#[derive(Clone, Debug, PartialEq)]
pub struct ModifierInstance {
    pub id: ModifierId,
    pub level: u8,
}

#[derive(Clone, Debug, Default, PartialEq)]
pub struct BuiltToolStats {
    pub values: BTreeMap<StatId, f64>,
    pub tiers: BTreeMap<StatId, u8>,
    pub slots: BTreeMap<SlotId, u32>,
    pub modifiers: Vec<ModifierInstance>,
    pub shiny: bool,
    pub rarity: u8,
    pub max_durability: u32,
    pub repair_materials: BTreeSet<MaterialId>,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum ToolBuildError {
    WrongPartCount { expected: usize, actual: usize },
    WrongPart { index: usize, expected: String, actual: String },
    MissingMaterial { index: usize, material: String },
    MissingModifier(String),
    InvalidModifierLevel { modifier: String, level: u8 },
    InsufficientSlots { slot: String, required: u32, available: u32 },
    Broken,
}

#[derive(Clone, Debug, PartialEq)]
pub struct ToolStack {
    pub definition: String,
    pub parts: Vec<PartInstance>,
    pub upgrades: Vec<ModifierInstance>,
    /// Persistent modifier-owned data survives stat rebuilds.
    pub persistent_data: BTreeMap<String, i64>,
    /// Volatile data is regenerated on every rebuild.
    pub volatile_data: BTreeMap<String, i64>,
    pub damage: u32,
    pub broken: bool,
}

impl ToolStack {
    pub fn new(definition: impl Into<String>, parts: Vec<PartInstance>) -> Self {
        Self {
            definition: definition.into(),
            parts,
            upgrades: Vec::new(),
            persistent_data: BTreeMap::new(),
            volatile_data: BTreeMap::new(),
            damage: 0,
            broken: false,
        }
    }

    pub fn validate_parts(&self, definition: &ToolDefinition, materials: &BTreeMap<MaterialId, MaterialDefinition>) -> Result<(), ToolBuildError> {
        if self.parts.len() != definition.parts.len() {
            return Err(ToolBuildError::WrongPartCount { expected: definition.parts.len(), actual: self.parts.len() });
        }
        for (index, (part, requirement)) in self.parts.iter().zip(&definition.parts).enumerate() {
            if part.item_id != requirement.item_id {
                return Err(ToolBuildError::WrongPart { index, expected: requirement.item_id.clone(), actual: part.item_id.clone() });
            }
            if !materials.contains_key(&part.material_id) {
                return Err(ToolBuildError::MissingMaterial { index, material: part.material_id.clone() });
            }
        }
        Ok(())
    }

    /// Rebuild order mirrors upstream ToolStack.rebuildStats:
    /// base upgrades + tool/material traits -> trait expansion -> volatile data
    /// -> tool/material stats + modifier stats -> final stats and multipliers.
    pub fn rebuild(
        &mut self,
        definition: &ToolDefinition,
        materials: &BTreeMap<MaterialId, MaterialDefinition>,
        modifiers: &BTreeMap<ModifierId, ModifierDefinition>,
    ) -> Result<BuiltToolStats, ToolBuildError> {
        if self.definition != definition.id {
            return Err(ToolBuildError::WrongPart { index: 0, expected: definition.id.clone(), actual: self.definition.clone() });
        }
        self.validate_parts(definition, materials)?;

        let mut resolved = BTreeMap::<ModifierId, u8>::new();
        for instance in &self.upgrades {
            let def = modifiers.get(&instance.id).ok_or_else(|| ToolBuildError::MissingModifier(instance.id.clone()))?;
            if instance.level == 0 || instance.level > def.max_level {
                return Err(ToolBuildError::InvalidModifierLevel { modifier: instance.id.clone(), level: instance.level });
            }
            *resolved.entry(instance.id.clone()).or_default() += instance.level;
        }

        // Collect traits from the tool definition and each material's matching part stat.
        for (id, level) in &definition.base_traits {
            *resolved.entry(id.clone()).or_default() += *level;
        }
        for (part, requirement) in self.parts.iter().zip(&definition.parts) {
            let material = &materials[&part.material_id];
            if let Some(traits) = material.traits_by_part_type.get(&requirement.stat_type) {
                for (id, level) in traits {
                    *resolved.entry(id.clone()).or_default() += *level;
                }
            }
        }

        // Trait expansion can add other modifiers; iterate until no new trait levels appear.
        let mut expanded = BTreeSet::new();
        loop {
            let pending: Vec<_> = resolved.keys().filter(|id| !expanded.contains(*id)).cloned().collect();
            if pending.is_empty() { break; }
            for id in pending {
                expanded.insert(id.clone());
                if let Some(def) = modifiers.get(&id) {
                    for (trait_id, level) in &def.grants_traits {
                        *resolved.entry(trait_id.clone()).or_default() += *level;
                    }
                }
            }
        }

        let mut stats = BTreeMap::<StatId, StatAccumulator>::new();
        for (id, ops) in &definition.base_stats {
            for op in ops { stats.entry(id.clone()).or_insert_with(|| StatAccumulator::for_stat(id)).apply(*op); }
        }
        // MaterialStatsModule applies each part's registered stat object at its configured scale.
        for (part, requirement) in self.parts.iter().zip(&definition.parts) {
            let material = &materials[&part.material_id];
            if let Some(values) = material.stats.get(&requirement.stat_type) {
                for value in values {
                    let op = match value.operation {
                        StatOperation::Set(v) => StatOperation::Set(v * requirement.scale),
                        StatOperation::Add(v) => StatOperation::Add(v * requirement.scale),
                        StatOperation::Percent(v) => StatOperation::Percent(v * requirement.scale),
                        StatOperation::Multiply(v) => StatOperation::Multiply(v),
                        StatOperation::Tier(v) => StatOperation::Tier(v),
                    };
                    stats.entry(value.id.clone()).or_insert_with(|| StatAccumulator::for_stat(&value.id)).apply(op);
                }
            }
        }

        // Modifiers are applied in stable identifier order here; the Horizon adapter
        // will preserve upstream priority/order metadata once modifier data is loaded.
        let mut slots = definition.starting_slots.clone();
        let mut shiny = false;
        let mut rarity = 0;
        let mut repair_materials = BTreeSet::new();
        for (part, requirement) in self.parts.iter().zip(&definition.parts) {
            let material = &materials[&part.material_id];
            shiny |= material.shiny;
            rarity = rarity.max(material.rarity);
            if material.repair_values.contains_key(&requirement.stat_type) {
                repair_materials.insert(part.material_id.clone());
            }
        }
        for (id, level) in &resolved {
            if let Some(def) = modifiers.get(id) {
                for (slot, amount) in &def.grants_slots {
                    *slots.entry(slot.clone()).or_default() += amount.saturating_mul(*level as u32);
                }
            }
        }
        for (id, level) in &resolved {
            if let Some(def) = modifiers.get(id) {
                for (stat_id, operations) in &def.stat_effects {
                    for op in operations {
                        let scaled = match *op {
                            StatOperation::Set(v) => StatOperation::Set(v * *level as f64),
                            StatOperation::Add(v) => StatOperation::Add(v * *level as f64),
                            StatOperation::Percent(v) => StatOperation::Percent(v * *level as f64),
                            StatOperation::Multiply(v) => StatOperation::Multiply(v.powi(*level as i32)),
                            StatOperation::Tier(v) => StatOperation::Tier(v),
                        };
                        stats.entry(stat_id.clone()).or_insert_with(|| StatAccumulator::for_stat(stat_id)).apply(scaled);
                    }
                }
            }
        }

        let required_slots = {
            let mut required = BTreeMap::<SlotId, u32>::new();
            for instance in &self.upgrades {
                if let Some(def) = modifiers.get(&instance.id) {
                    if let Some(slot) = &def.slot_type {
                        *required.entry(slot.clone()).or_default() += instance.level as u32;
                    }
                }
            }
            required
        };
        for (slot, required) in required_slots {
            let available = slots.get(&slot).copied().unwrap_or(0);
            if required > available {
                return Err(ToolBuildError::InsufficientSlots { slot, required, available });
            }
        }

        let mut result = BuiltToolStats::default();
        for (id, accumulator) in stats {
            if let Some(tier) = accumulator.tier() { result.tiers.insert(id.clone(), tier); }
            result.values.insert(id.clone(), accumulator.finish_for(&id));
        }
        result.max_durability = result.values.get("tconstruct:durability").copied().unwrap_or(1.0).max(1.0) as u32;
        result.slots = slots;
        result.modifiers = resolved.into_iter().map(|(id, level)| ModifierInstance { id, level }).collect();
        result.shiny = shiny;
        result.rarity = rarity;
        result.repair_materials = repair_materials;
        self.volatile_data.clear();
        self.volatile_data.insert("tconstruct:rarity".into(), rarity as i64);
        self.volatile_data.insert("tconstruct:shiny".into(), if shiny { 1 } else { 0 });
        if self.damage >= result.max_durability {
            self.damage = result.max_durability;
            self.broken = true;
        }
        Ok(result)
    }

    /// Repairs using the best matching repairable part, matching upstream
    /// MaterialStatsModule.getRepairAmount (the highest durability repair wins).
    pub fn repair_with_material(
        &mut self,
        definition: &ToolDefinition,
        repair_material: &str,
        materials: &BTreeMap<MaterialId, MaterialDefinition>,
    ) -> u32 {
        let amount = self.parts.iter().zip(&definition.parts)
            .filter(|(part, _)| part.material_id == repair_material)
            .filter_map(|(_, requirement)| {
                materials.get(repair_material)
                    .and_then(|material| material.repair_values.get(&requirement.stat_type))
                    .copied()
            })
            .max()
            .unwrap_or(0);
        self.repair(amount);
        amount
    }

    pub fn is_repair_material(
        &self,
        definition: &ToolDefinition,
        material_id: &str,
        materials: &BTreeMap<MaterialId, MaterialDefinition>,
    ) -> bool {
        self.parts.iter().zip(&definition.parts).any(|(part, requirement)| {
            part.material_id == material_id
                && materials.get(material_id)
                    .is_some_and(|material| material.repair_values.contains_key(&requirement.stat_type))
        })
    }

    pub fn set_damage(&mut self, damage: u32, max_durability: u32) {
        self.damage = damage.min(max_durability);
        self.broken = self.damage >= max_durability;
    }

    pub fn current_durability(&self, max_durability: u32) -> u32 {
        if self.broken { 0 } else { max_durability.saturating_sub(self.damage) }
    }

    pub fn repair(&mut self, amount: u32) {
        self.damage = self.damage.saturating_sub(amount);
        self.broken = false;
    }

    pub fn add_upgrade(&mut self, id: impl Into<String>, level: u8) {
        self.upgrades.push(ModifierInstance { id: id.into(), level });
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn mat(id: &str, stat_type: &str, ops: Vec<MaterialStat>) -> MaterialDefinition {
        MaterialDefinition {
            id: id.into(),
            stats: BTreeMap::from([(stat_type.into(), ops)]),
            traits_by_part_type: BTreeMap::new(),
            repair_values: BTreeMap::new(),
            shiny: false,
            rarity: 0,
        }
    }

    #[test]
    fn float_stats_follow_upstream_builder_order() {
        let mut stat = StatAccumulator::default();
        stat.apply(StatOperation::Set(100.0));
        stat.apply(StatOperation::Percent(0.10));
        stat.apply(StatOperation::Multiply(1.5));
        assert!((stat.finish() - 165.0).abs() < 0.0001);
    }

    #[test]
    fn stat_defaults_and_limits_match_tconstruct_tool_stats() {
        assert_eq!(StatAccumulator::for_stat("tconstruct:durability").finish_for("tconstruct:durability"), 1.0);
        assert_eq!(StatAccumulator::for_stat("tconstruct:mining_speed").finish_for("tconstruct:mining_speed"), 1.0);
        assert_eq!(StatAccumulator::for_stat("tconstruct:block_angle").finish_for("tconstruct:block_angle"), 120.0);
        assert_eq!(StatAccumulator::for_stat("tconstruct:accuracy").finish_for("tconstruct:accuracy"), 0.75);
        let mut damage = StatAccumulator::for_stat("tconstruct:attack_damage");
        damage.apply(StatOperation::Set(5000.0));
        assert_eq!(damage.finish_for("tconstruct:attack_damage"), 2048.0);
    }

    #[test]
    fn material_module_scales_values_but_not_harvest_tier() {
        let mut stats = StatAccumulator::default();
        stats.apply(StatOperation::Set(250.0 * 0.5));
        stats.apply(StatOperation::Tier(3));
        assert_eq!(stats.finish(), 125.0);
        assert_eq!(stats.tier(), Some(3));
    }

    #[test]
    fn tool_rebuild_combines_parts_and_material_traits_and_slots() {
        let def = ToolDefinition {
            id: "tconstruct:pickaxe".into(),
            parts: vec![
                PartRequirement { item_id: "tconstruct:pick_head".into(), stat_type: "tconstruct:head".into(), scale: 1.0, optional: false },
                PartRequirement { item_id: "tconstruct:tool_handle".into(), stat_type: "tconstruct:handle".into(), scale: 1.0, optional: false },
                PartRequirement { item_id: "tconstruct:tool_binding".into(), stat_type: "tconstruct:binding".into(), scale: 1.0, optional: false },
            ],
            primary_part: Some(0),
            base_stats: BTreeMap::new(),
            starting_slots: BTreeMap::from([("upgrades".into(), 3)]),
            base_traits: vec![("tconstruct:pierce".into(), 1)],
            tool_actions: BTreeSet::from(["pickaxe_dig".into()]),
        };
        let materials = BTreeMap::from([
            ("iron".into(), mat("iron", "tconstruct:head", vec![
                MaterialStat { id: "tconstruct:durability".into(), operation: StatOperation::Set(250.0) },
                MaterialStat { id: "tconstruct:mining_speed".into(), operation: StatOperation::Set(6.0) },
                MaterialStat { id: "tconstruct:harvest_tier".into(), operation: StatOperation::Tier(2) },
            ])),
            ("wood".into(), mat("wood", "tconstruct:handle", vec![
                MaterialStat { id: "tconstruct:durability".into(), operation: StatOperation::Percent(0.1) },
            ])),
            ("string".into(), mat("string", "tconstruct:binding", vec![])),
        ]);
        let mut tool = ToolStack::new("tconstruct:pickaxe", vec![
            PartInstance { item_id: "tconstruct:pick_head".into(), material_id: "iron".into() },
            PartInstance { item_id: "tconstruct:tool_handle".into(), material_id: "wood".into() },
            PartInstance { item_id: "tconstruct:tool_binding".into(), material_id: "string".into() },
        ]);
        let built = tool.rebuild(&def, &materials, &BTreeMap::new()).unwrap();
        assert_eq!(built.values["tconstruct:durability"], 275.0);
        assert_eq!(built.values["tconstruct:mining_speed"], 6.0);
        assert_eq!(built.tiers["tconstruct:harvest_tier"], 2);
        assert_eq!(built.slots["upgrades"], 3);
        assert!(built.modifiers.iter().any(|m| m.id == "tconstruct:pierce"));
    }

    #[test]
    fn repair_uses_best_matching_part_stat() {
        let definition = ToolDefinition {
            id: "tconstruct:test".into(),
            parts: vec![
                PartRequirement { item_id: "head".into(), stat_type: "tconstruct:head".into(), scale: 1.0, optional: false },
                PartRequirement { item_id: "handle".into(), stat_type: "tconstruct:handle".into(), scale: 1.0, optional: false },
            ],
            primary_part: Some(0),
            base_stats: BTreeMap::new(),
            starting_slots: BTreeMap::new(),
            base_traits: vec![],
            tool_actions: BTreeSet::new(),
        };
        let mut iron = mat("iron", "tconstruct:head", vec![]);
        iron.repair_values.insert("tconstruct:head".into(), 30);
        iron.repair_values.insert("tconstruct:handle".into(), 12);
        let materials = BTreeMap::from([("iron".into(), iron), ("wood".into(), mat("wood", "tconstruct:handle", vec![]))]);
        let mut tool = ToolStack::new("tconstruct:test", vec![
            PartInstance { item_id: "head".into(), material_id: "iron".into() },
            PartInstance { item_id: "handle".into(), material_id: "iron".into() },
        ]);
        tool.damage = 50;
        assert!(tool.is_repair_material(&definition, "iron", &materials));
        assert_eq!(tool.repair_with_material(&definition, "iron", &materials), 30);
        assert_eq!(tool.damage, 20);
    }

    #[test]
    fn durability_breaks_and_repairs_without_underflow() {
        let mut tool = ToolStack::new("tconstruct:test", vec![]);
        tool.set_damage(140, 100);
        assert!(tool.broken);
        assert_eq!(tool.current_durability(100), 0);
        tool.repair(25);
        assert!(!tool.broken);
        assert_eq!(tool.current_durability(100), 25);
        tool.repair(1000);
        assert_eq!(tool.damage, 0);
    }
}
