//! Engine-independent Tinkers tool rules.

//!
//! This crate is deliberately separate from Horizon's mod API. It gives us a
//! fast, testable place to settle tool data and arithmetic before adapting the
//! model to Horizon item components/attachments. The formulas below are
//! explicitly provisional; they are not claimed to reproduce Tinkers 3.12.1.

pub mod engine;
pub mod registry;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PartKind {
    Head,
    Handle,
    Binding,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Material {
    pub id: String,
    pub durability: u32,
    pub mining_speed: f32,
    pub attack_damage: f32,
    pub harvest_level: u8,
}

#[derive(Clone, Debug, PartialEq)]
pub struct ToolPart {
    pub kind: PartKind,
    pub material: Material,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Modifier {
    Reinforced { durability_bonus: u32 },
    Haste { mining_speed_bonus: f32 },
    Sharp { attack_bonus: f32 },
}

#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct ToolStats {
    pub max_durability: u32,
    pub mining_speed: f32,
    pub attack_damage: f32,
    pub harvest_level: u8,
}

#[derive(Clone, Debug, PartialEq)]
pub struct ToolData {
    pub definition: String,
    pub parts: Vec<ToolPart>,
    pub modifiers: Vec<Modifier>,
    pub damage: u32,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum BuildError {
    MissingHead,
    MissingHandle,
    DuplicatePart(PartKind),
    BrokenTool,
}

impl ToolData {
    pub fn validate(&self) -> Result<(), BuildError> {
        let mut head = 0;
        let mut handle = 0;
        let mut seen_binding = false;
        for part in &self.parts {
            match part.kind {
                PartKind::Head => head += 1,
                PartKind::Handle => handle += 1,
                PartKind::Binding if seen_binding => {
                    return Err(BuildError::DuplicatePart(PartKind::Binding));
                }
                PartKind::Binding => seen_binding = true,
            }
        }
        if head > 1 {
            return Err(BuildError::DuplicatePart(PartKind::Head));
        }
        if handle > 1 {
            return Err(BuildError::DuplicatePart(PartKind::Handle));
        }
        if head == 0 {
            return Err(BuildError::MissingHead);
        }
        if handle == 0 {
            return Err(BuildError::MissingHandle);
        }
        Ok(())
    }

    /// Provisional arithmetic used to exercise the model before SDK integration.
    /// Replace with measured Tinkers behaviour before marking this faithful.
    pub fn stats(&self) -> Result<ToolStats, BuildError> {
        self.validate()?;
        let mut stats = ToolStats::default();
        for part in &self.parts {
            match part.kind {
                PartKind::Head => {
                    stats.max_durability += part.material.durability;
                    stats.mining_speed += part.material.mining_speed;
                    stats.attack_damage += part.material.attack_damage;
                    stats.harvest_level = part.material.harvest_level;
                }
                PartKind::Handle => {
                    stats.max_durability += part.material.durability / 2;
                    stats.mining_speed += part.material.mining_speed * 0.1;
                    stats.attack_damage += part.material.attack_damage * 0.1;
                }
                PartKind::Binding => {
                    stats.max_durability += part.material.durability / 4;
                }
            }
        }
        for modifier in &self.modifiers {
            match *modifier {
                Modifier::Reinforced { durability_bonus } => {
                    stats.max_durability = stats.max_durability.saturating_add(durability_bonus);
                }
                Modifier::Haste { mining_speed_bonus } => {
                    stats.mining_speed += mining_speed_bonus;
                }
                Modifier::Sharp { attack_bonus } => {
                    stats.attack_damage += attack_bonus;
                }
            }
        }
        Ok(stats)
    }

    pub fn damage(&mut self, amount: u32) -> Result<(), BuildError> {
        let max = self.stats()?.max_durability;
        self.damage = self.damage.saturating_add(amount).min(max);
        if self.damage >= max {
            return Err(BuildError::BrokenTool);
        }
        Ok(())
    }

    pub fn repair(&mut self, amount: u32) {
        self.damage = self.damage.saturating_sub(amount);
    }

    pub fn remaining_durability(&self) -> Result<u32, BuildError> {
        let max = self.stats()?.max_durability;
        Ok(max.saturating_sub(self.damage))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn mat(id: &str, durability: u32, speed: f32, damage: f32, harvest: u8) -> Material {
        Material {
            id: id.into(),
            durability,
            mining_speed: speed,
            attack_damage: damage,
            harvest_level: harvest,
        }
    }

    fn pickaxe() -> ToolData {
        ToolData {
            definition: "pickaxe".into(),
            parts: vec![
                ToolPart { kind: PartKind::Head, material: mat("cobalt", 800, 9.0, 4.0, 4) },
                ToolPart { kind: PartKind::Handle, material: mat("wood", 60, 2.0, 1.0, 0) },
                ToolPart { kind: PartKind::Binding, material: mat("iron", 200, 0.0, 0.0, 0) },
            ],
            modifiers: vec![],
            damage: 0,
        }
    }

    #[test]
    fn assembled_tool_uses_all_required_parts() {
        let tool = pickaxe();
        assert_eq!(tool.validate(), Ok(()));
        let stats = tool.stats().unwrap();
        assert_eq!(stats.max_durability, 880);
        assert_eq!(stats.mining_speed, 9.2);
        assert_eq!(stats.attack_damage, 4.1);
        assert_eq!(stats.harvest_level, 4);
    }

    #[test]
    fn missing_parts_are_rejected() {
        let mut tool = pickaxe();
        tool.parts.retain(|part| part.kind != PartKind::Handle);
        assert_eq!(tool.validate(), Err(BuildError::MissingHandle));
    }

    #[test]
    fn duplicate_heads_are_rejected() {
        let mut tool = pickaxe();
        tool.parts.push(ToolPart { kind: PartKind::Head, material: mat("iron", 250, 6.0, 3.0, 2) });
        assert_eq!(tool.validate(), Err(BuildError::DuplicatePart(PartKind::Head)));
    }

    #[test]
    fn modifiers_change_stats() {
        let mut tool = pickaxe();
        tool.modifiers = vec![
            Modifier::Reinforced { durability_bonus: 100 },
            Modifier::Haste { mining_speed_bonus: 2.5 },
            Modifier::Sharp { attack_bonus: 1.0 },
        ];
        let stats = tool.stats().unwrap();
        assert_eq!(stats.max_durability, 980);
        assert_eq!(stats.mining_speed, 11.7);
        assert_eq!(stats.attack_damage, 5.1);
    }

    #[test]
    fn damage_and_repair_are_bounded() {
        let mut tool = pickaxe();
        assert_eq!(tool.remaining_durability().unwrap(), 880);
        tool.damage(200).unwrap();
        assert_eq!(tool.remaining_durability().unwrap(), 680);
        tool.repair(50);
        assert_eq!(tool.remaining_durability().unwrap(), 730);
        assert_eq!(tool.damage(10_000), Err(BuildError::BrokenTool));
        assert_eq!(tool.remaining_durability().unwrap(), 0);
    }
}
