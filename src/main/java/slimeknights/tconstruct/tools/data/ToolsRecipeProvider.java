package slimeknights.tconstruct.tools.data;

import net.minecraft.data.PackOutput;
import net.minecraft.data.recipes.FinishedRecipe;
import net.minecraft.data.recipes.RecipeCategory;
import net.minecraft.data.recipes.ShapedRecipeBuilder;
import net.minecraft.data.recipes.ShapelessRecipeBuilder;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.ItemLike;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.common.crafting.CompoundIngredient;
import net.neoforged.neoforge.common.crafting.DifferenceIngredient;
import net.neoforged.neoforge.common.conditions.ModLoadedCondition;
import slimeknights.mantle.data.predicate.IJsonPredicate;
import slimeknights.mantle.recipe.data.ItemNameIngredient;
import slimeknights.mantle.recipe.helper.ItemOutput;
import slimeknights.mantle.recipe.ingredient.item.PotionDisplayIngredient;
import net.neoforged.neoforge.common.crafting.SizedIngredient;
import slimeknights.tconstruct.TConstruct;
import slimeknights.tconstruct.common.TinkerTags;
import slimeknights.tconstruct.common.data.BaseRecipeProvider;
import slimeknights.tconstruct.fluids.TinkerFluids;
import slimeknights.tconstruct.library.data.recipe.IMaterialRecipeHelper;
import slimeknights.tconstruct.library.data.recipe.IToolRecipeHelper;
import slimeknights.tconstruct.library.json.predicate.material.MaterialHasPartPredicate;
import slimeknights.tconstruct.library.json.predicate.material.MaterialPredicate;
import slimeknights.tconstruct.library.json.predicate.material.MaterialStatTypePredicate;
import slimeknights.tconstruct.library.materials.definition.MaterialId;
import slimeknights.tconstruct.library.materials.definition.MaterialVariantId;
import slimeknights.tconstruct.library.materials.stats.MaterialStatsId;
import slimeknights.tconstruct.library.recipe.FluidValues;
import slimeknights.tconstruct.library.recipe.casting.ItemCastingRecipeBuilder;
import slimeknights.tconstruct.library.recipe.casting.material.CompositeCastingRecipeBuilder;
import slimeknights.tconstruct.library.recipe.casting.material.MaterialCastingRecipeBuilder;
import slimeknights.tconstruct.library.recipe.casting.material.PartSwapCastingRecipeBuilder;
import slimeknights.tconstruct.library.recipe.casting.material.ToolCastingRecipe.CastPurpose;
import slimeknights.tconstruct.library.recipe.ingredient.MaterialIngredient;
import slimeknights.tconstruct.library.recipe.ingredient.MaterialValueIngredient;
import slimeknights.tconstruct.library.recipe.material.MaterialRecipe;
import slimeknights.tconstruct.library.recipe.material.MaterialsConsumerBuilder;
import slimeknights.tconstruct.library.recipe.partbuilder.ItemPartRecipeBuilder;
import slimeknights.tconstruct.library.recipe.partbuilder.PartRecipeBuilder;
import slimeknights.tconstruct.library.recipe.partbuilder.Pattern;
import slimeknights.tconstruct.library.recipe.partbuilder.recycle.PartBuilderRecycleBuilder;
import slimeknights.tconstruct.library.recipe.partbuilder.recycle.PartBuilderToolRecycleBuilder;
import slimeknights.tconstruct.library.recipe.tinkerstation.building.MaterialSwappingRecipeBuilder;
import slimeknights.tconstruct.library.recipe.tinkerstation.building.ToolBuildingRecipeBuilder;
import slimeknights.tconstruct.library.tools.layout.Patterns;
import slimeknights.tconstruct.library.tools.part.IMaterialItem;
import slimeknights.tconstruct.shared.TinkerMaterials;
import slimeknights.tconstruct.smeltery.TinkerSmeltery;
import slimeknights.tconstruct.tables.TinkerTables;
import slimeknights.tconstruct.tools.TinkerToolParts;
import slimeknights.tconstruct.tools.TinkerTools;
import slimeknights.tconstruct.tools.data.material.MaterialIds;
import slimeknights.tconstruct.tools.stats.PlatingMaterialStats;
import slimeknights.tconstruct.tools.stats.StatlessMaterialStats;
import slimeknights.tconstruct.world.TinkerHeadType;
import slimeknights.tconstruct.world.TinkerWorld;

import java.util.function.Consumer;
import java.util.function.Function;

public class ToolsRecipeProvider extends BaseRecipeProvider implements IMaterialRecipeHelper, IToolRecipeHelper {
  public ToolsRecipeProvider(PackOutput packOutput) {
    super(packOutput);
  }

  @Override
  public String getName() {
    return "Tinkers' Construct Tool Recipes";
  }

  @Override
  protected void buildRecipes(Consumer<FinishedRecipe> consumer) {
    this.addToolBuildingRecipes(consumer);
    this.addPartRecipes(consumer);
    this.addRecycleRecipes(consumer);
  }

  private void addToolBuildingRecipes(Consumer<FinishedRecipe> consumer) {
    String folder = "tools/building/";
    String armorFolder = "tools/armor/";
    // stone
    toolBuilding(consumer, TinkerTools.pickaxe, folder);
    toolBuilding(consumer, TinkerTools.sledgeHammer, folder);
    toolBuilding(consumer, TinkerTools.veinHammer, folder);
    // dirt
    toolBuilding(consumer, TinkerTools.mattock, folder);
    toolBuilding(consumer, TinkerTools.pickadze, folder);
    toolBuilding(consumer, TinkerTools.excavator, folder);
    // wood
    toolBuilding(consumer, TinkerTools.handAxe, folder);
    toolBuilding(consumer, TinkerTools.broadAxe, folder);
    // plants
    toolBuilding(consumer, TinkerTools.kama, folder);
    toolBuilding(consumer, TinkerTools.scythe, folder);
    // sword
    ToolBuildingRecipeBuilder.toolBuildingRecipe(TinkerTools.dagger.get())
                             .outputSize(2)
                             .save(consumer, prefix(TinkerTools.dagger, folder));
    toolBuilding(consumer, TinkerTools.sword, folder);
    toolBuilding(consumer, TinkerTools.cleaver, folder);
    // bow
    toolBuilding(consumer, TinkerTools.crossbow, folder);
    toolBuilding(consumer, TinkerTools.longbow, folder);
    toolBuilding(consumer, TinkerTools.fishingRod, folder);
    toolBuilding(consumer, TinkerTools.javelin, folder);
    // ammo
    ToolBuildingRecipeBuilder.toolBuildingRecipe(TinkerTools.arrow.get())
      .outputSize(4)
      .save(consumer, prefix(TinkerTools.arrow, folder));
    ToolBuildingRecipeBuilder.toolBuildingRecipe(TinkerTools.shuriken.get())
      .layoutSlot(Patterns.THROWN_AMMO)
      .outputSize(4)
      .save(consumer, prefix(TinkerTools.shuriken, folder));
    ToolBuildingRecipeBuilder.toolBuildingRecipe(TinkerTools.throwingAxe.get())
      .layoutSlot(Patterns.THROWN_AMMO)
      .outputSize(2)
      .save(consumer, prefix(TinkerTools.throwingAxe, folder));
    ToolBuildingRecipeBuilder.toolBuildingRecipe(TinkerTools.arrow.get())
      .addExtraRequirement(Ingredient.of(Items.ARROW))
      .noParts()
      .addExtraMaterial(MaterialIds.flint, MaterialIds.wood, MaterialIds.feather)
      .layoutSlot(TinkerTables.tinkerStation.getId())
      .save(consumer, wrap(TinkerTools.arrow, folder, "_from_vanilla"));
    ToolBuildingRecipeBuilder.toolBuildingRecipe(TinkerTools.arrow.get())
      .addExtraRequirement(PotionDisplayIngredient.of(Items.TIPPED_ARROW))
      .noParts()
      .addExtraMaterial(MaterialIds.flint, MaterialIds.wood, MaterialIds.feather)
      .tippedModifier(ModifierIds.tipped)
      .layoutSlot(TinkerTables.tinkerStation.getId())
      .save(consumer, wrap(TinkerTools.arrow, folder, "_from_tipped"));

    // specialized
    ShapelessRecipeBuilder.shapeless(RecipeCategory.TOOLS, TinkerTools.flintAndBrick)
                          .requires(Items.FLINT)
                          .requires(Ingredient.of(TinkerSmeltery.searedBrick, TinkerSmeltery.scorchedBrick))
                          .unlockedBy("has_seared", has(TinkerSmeltery.searedBrick))
                          .unlockedBy("has_scorched", has(TinkerSmeltery.scorchedBrick))
                          .save(consumer, prefix(TinkerTools.flintAndBrick, folder));

    // staff
    ShapedRecipeBuilder.shaped(RecipeCategory.TOOLS, TinkerTools.skyStaff)
                       .pattern("CWC")
                       .pattern(" I ")
                       .pattern(" W ")
                       .define('C', TinkerWorld.skyGeode)
                       .define('W', TinkerWorld.skyroot.getLogItemTag())
                       .define('I', TinkerMaterials.roseGold.getIngotTag())
                       .unlockedBy("has_wood", has(TinkerWorld.skyroot.getLogItemTag()))
                       .save(consumer, prefix(TinkerTools.skyStaff, folder));
    ShapedRecipeBuilder.shaped(RecipeCategory.TOOLS, TinkerTools.earthStaff)
                       .pattern("CWC")
                       .pattern(" I ")
                       .pattern(" W ")
                       .define('C', TinkerWorld.earthGeode)
                       .define('W', TinkerWorld.greenheart.getLogItemTag())
                       .define('I', TinkerMaterials.cobalt.getIngotTag())
                       .unlockedBy("has_wood", has(TinkerWorld.greenheart.getLogItemTag()))
                       .save(consumer, prefix(TinkerTools.earthStaff, folder));
    ShapedRecipeBuilder.shaped(RecipeCategory.TOOLS, TinkerTools.ichorStaff)
                       .pattern("CWC")
                       .pattern(" I ")
                       .pattern(" W ")
                       .define('C', TinkerWorld.ichorGeode)
                       .define('W', TinkerWorld.bloodshroom.getLogItemTag())
                       .define('I', TinkerMaterials.queensSlime.getIngotTag())
                       .unlockedBy("has_wood", has(TinkerWorld.bloodshroom.getLogItemTag()))
                       .save(consumer, prefix(TinkerTools.ichorStaff, folder));
    ShapedRecipeBuilder.shaped(RecipeCategory.TOOLS, TinkerTools.enderStaff)
                       .pattern("CWC")
                       .pattern(" I ")
                       .pattern(" W ")
                       .define('C', TinkerWorld.enderGeode)
                       .define('W', TinkerWorld.enderbark.getLogItemTag())
                       .define('I', Tags.Items.INGOTS_NETHERITE)
                       .unlockedBy("has_wood", has(TinkerWorld.enderbark.getLogItemTag()))
                       .save(consumer, prefix(TinkerTools.enderStaff, folder));

    // travelers gear
    String travelersFolder = armorFolder + "travelers/";
    Consumer<FinishedRecipe> shapedMaterial = MaterialsConsumerBuilder.shaped("cl").build(consumer);
    // fake ingot allows things like bronze and pewter to craft it even if their ingot form is not registered
    Function<MaterialStatsId,Ingredient> travelersMaterial = type -> CompoundIngredient.of(
      MaterialValueIngredient.of(MaterialPredicate.and(MaterialPredicate.or(MaterialPredicate.CASTABLE, MaterialPredicate.COMPOSITE), new MaterialStatTypePredicate(type)), 1),
      MaterialIngredient.of(TinkerToolParts.fakeIngot, new MaterialStatTypePredicate(type))
    );
    IJsonPredicate<MaterialVariantId> travelersCuirass = new MaterialStatTypePredicate(StatlessMaterialStats.CUIRASS.getIdentifier());
    Ingredient cuirass = MaterialValueIngredient.of(travelersCuirass, 1);
    ShapedRecipeBuilder.shaped(RecipeCategory.COMBAT, TinkerTools.travelersGear.get(ArmorItem.Type.HELMET))
      .pattern("l l")
      .pattern("glg")
      .pattern("c c")
      .define('c', travelersMaterial.apply(PlatingMaterialStats.HELMET.getId()))
      .define('l', cuirass)
      .define('g', Tags.Items.GLASS_PANES_COLORLESS)
      .unlockedBy("has_item", has(Tags.Items.INGOTS_COPPER))
      .save(shapedMaterial, location(travelersFolder + "goggles"));
    ShapedRecipeBuilder.shaped(RecipeCategory.COMBAT, TinkerTools.travelersGear.get(ArmorItem.Type.CHESTPLATE))
      .pattern("lsl")
      .pattern("lcl")
      .pattern("lcl")
      .define('c', travelersMaterial.apply(PlatingMaterialStats.CHESTPLATE.getId()))
      .define('l', cuirass)
      .define('s', Tags.Items.STRING)
      .unlockedBy("has_item", has(Tags.Items.INGOTS_COPPER))
      .save(shapedMaterial, location(travelersFolder + "chestplate"));
    ShapedRecipeBuilder.shaped(RecipeCategory.COMBAT, TinkerTools.travelersGear.get(ArmorItem.Type.LEGGINGS))
      .pattern("lfl")
      .pattern("c c")
      .pattern("l l")
      .define('c', travelersMaterial.apply(PlatingMaterialStats.LEGGINGS.getId()))
      .define('l', cuirass)
      .define('f', Items.FLINT)
      .unlockedBy("has_item", has(Tags.Items.INGOTS_COPPER))
      .save(shapedMaterial, location(travelersFolder + "pants"));
    ShapedRecipeBuilder.shaped(RecipeCategory.COMBAT, TinkerTools.travelersGear.get(ArmorItem.Type.BOOTS))
      .pattern("s s")
      .pattern("c c")
      .pattern("l l")
      .define('c', travelersMaterial.apply(PlatingMaterialStats.BOOTS.getId()))
      .define('l', cuirass)
      .define('s', Tags.Items.STRING)
      .unlockedBy("has_item", has(Tags.Items.INGOTS_COPPER))
      .save(shapedMaterial, location(travelersFolder + "boots"));
    // shield needs no special ingots, no compat shield cores exist
    ShapedRecipeBuilder.shaped(RecipeCategory.COMBAT, TinkerTools.travelersShield)
      .pattern("scs")
      .pattern("lcl")
      .define('l', cuirass)
      .define('c', MaterialValueIngredient.of(new MaterialStatTypePredicate(StatlessMaterialStats.SHIELD_CORE.getIdentifier()), 1))
      .define('s', Tags.Items.RODS_WOODEN)
      .unlockedBy("has_item", has(Tags.Items.LEATHER))
      .save(shapedMaterial, location(travelersFolder + "shield"));

    // travelers part swapping - cuirass casting
    PartSwapCastingRecipeBuilder.tableRecipe(Ingredient.of(TinkerTools.travelersGear.get(ArmorItem.Type.HELMET)), 3)
      .index(1)
      .save(consumer, location(travelersFolder + "goggles_leather"));
    PartSwapCastingRecipeBuilder.tableRecipe(Ingredient.of(TinkerTools.travelersGear.get(ArmorItem.Type.CHESTPLATE)), 6)
      .index(1)
      .save(consumer, location(travelersFolder + "chestplate_leather"));
    PartSwapCastingRecipeBuilder.tableRecipe(Ingredient.of(TinkerTools.travelersGear.get(ArmorItem.Type.LEGGINGS)), 4)
      .index(1)
      .save(consumer, location(travelersFolder + "pants_leather"));
    PartSwapCastingRecipeBuilder.tableRecipe(Ingredient.of(TinkerTools.travelersGear.get(ArmorItem.Type.BOOTS), TinkerTools.travelersShield), 2)
      .index(1)
      .save(consumer, location(travelersFolder + "boots_leather"));
    // travelers part swapping - metal casting
    PartSwapCastingRecipeBuilder.tableRecipe(Ingredient.of(TinkerTools.travelersGear.values().toArray(new Item[0])), 2)
      .save(consumer, location(travelersFolder + "swapping_metal"));

    // travelers part swapping - cuirass tinker station
    MaterialSwappingRecipeBuilder.tool(TinkerTools.travelersGear.get(ArmorItem.Type.HELMET))
      .index(1).materials(travelersCuirass, 3)
      .save(consumer, location(travelersFolder + "goggles_cuirass"));
    MaterialSwappingRecipeBuilder.tool(TinkerTools.travelersGear.get(ArmorItem.Type.CHESTPLATE))
      .index(1).materials(travelersCuirass, 6)
      .save(consumer, location(travelersFolder + "vest_cuirass"));
    MaterialSwappingRecipeBuilder.tool(TinkerTools.travelersGear.get(ArmorItem.Type.LEGGINGS))
      .index(1).materials(travelersCuirass, 4)
      .save(consumer, location(travelersFolder + "pants_cuirass"));
    MaterialSwappingRecipeBuilder.tools(Ingredient.of(TinkerTools.travelersGear.get(ArmorItem.Type.BOOTS), TinkerTools.travelersShield))
      .index(1).materials(travelersCuirass, 2)
      .save(consumer, location(travelersFolder + "boots_cuirass"));
    MaterialSwappingRecipeBuilder.tool(TinkerTools.travelersShield)
      .index(0).materials(new MaterialStatTypePredicate(StatlessMaterialStats.SHIELD_CORE.getIdentifier()), 2)
      .save(consumer, location(travelersFolder + "shield_wood"));

    // plate armor
    String plateFolder = armorFolder + "plate/";
    TinkerTools.plateArmor.forEach(item -> toolBuilding(consumer, item, plateFolder, Patterns.PLATE_ARMOR));
    MaterialCastingRecipeBuilder.tableRecipe(TinkerTools.plateShield.get())
                                .setPart(TinkerToolParts.shieldCore, true)
                                .setItemCost(3)
                                .save(consumer, location(plateFolder + "plate_shield"));
    PartSwapCastingRecipeBuilder.tableRecipe(Ingredient.of(TinkerTools.plateArmor.get(ArmorItem.Type.HELMET)), 3)
      .save(consumer, location(plateFolder + "helmet_swapping"));
    PartSwapCastingRecipeBuilder.tableRecipe(Ingredient.of(TinkerTools.plateArmor.get(ArmorItem.Type.CHESTPLATE)), 6)
      .save(consumer, location(plateFolder + "chestplate_swapping"));
    PartSwapCastingRecipeBuilder.tableRecipe(Ingredient.of(TinkerTools.plateArmor.get(ArmorItem.Type.LEGGINGS)), 5)
      .save(consumer, location(plateFolder + "leggings_swapping"));
    PartSwapCastingRecipeBuilder.tableRecipe(Ingredient.of(TinkerTools.plateArmor.get(ArmorItem.Type.BOOTS)), 2)
      .save(consumer, location(plateFolder + "boots_swapping"));

    // slimeskull
    slimeskull(consumer, MaterialIds.gunpowder, Items.CREEPER_HEAD, armorFolder);
    slimeskull(consumer, MaterialIds.dragonScale, Items.DRAGON_HEAD,  armorFolder);
    slimeskull(consumer, MaterialIds.enderPearl, TinkerWorld.heads.get(TinkerHeadType.ENDERMAN), armorFolder);
    slimeskull(consumer, MaterialIds.blaze,      TinkerWorld.heads.get(TinkerHeadType.BLAZE),    armorFolder);
    // zombie
    slimeskull(consumer, MaterialIds.leather, Items.ZOMBIE_HEAD, armorFolder);
    slimeskull(consumer, MaterialIds.iron,   TinkerWorld.heads.get(TinkerHeadType.HUSK),    armorFolder);
    slimeskull(consumer, MaterialIds.copper, TinkerWorld.heads.get(TinkerHeadType.DROWNED), armorFolder);
    // spider
    slimeskull(consumer, MaterialIds.string,     TinkerWorld.heads.get(TinkerHeadType.SPIDER),      armorFolder);
    slimeskull(consumer, MaterialIds.darkthread, TinkerWorld.heads.get(TinkerHeadType.CAVE_SPIDER), armorFolder);
    // skeleton
    slimeskull(consumer, MaterialIds.bone,         Items.SKELETON_SKULL,        armorFolder);
    slimeskull(consumer, MaterialIds.necroticBone, Items.WITHER_SKELETON_SKULL, armorFolder);
    slimeskull(consumer, MaterialIds.ice, TinkerWorld.heads.get(TinkerHeadType.STRAY), armorFolder);
    // piglin
    slimeskull(consumer, MaterialIds.gold, Items.PIGLIN_HEAD, armorFolder);
    slimeskull(consumer, MaterialIds.roseGold, TinkerWorld.heads.get(TinkerHeadType.PIGLIN_BRUTE),     armorFolder);
    slimeskull(consumer, MaterialIds.pigIron, TinkerWorld.heads.get(TinkerHeadType.ZOMBIFIED_PIGLIN), armorFolder);
    // crafted
    slimeskull(consumer, MaterialIds.knightmetal, TinkerSmeltery.endFluidCannon.get(), armorFolder);
    // single swapping recipe for all skulls, saves logic and duplicate recipes in JEI
    PartSwapCastingRecipeBuilder.basinRecipe(Ingredient.of(TinkerTools.slimesuit.get(ArmorItem.Type.HELMET)), 5)
      .index(1)
      .save(consumer, location(armorFolder + "slime_skull/swapping/slime"));

    // slimelytra
    MaterialCastingRecipeBuilder.basinRecipe(TinkerTools.slimeWings.get())
      .setCast(Items.ELYTRA, CastPurpose.CONSUMED)
      .setItemCost(8)
      .save(consumer, location(armorFolder + "slimelytra"));

    // slimecage
    MaterialCastingRecipeBuilder.basinRecipe(TinkerTools.slimesuit.get(ArmorItem.Type.CHESTPLATE))
      .setPart(TinkerToolParts.ribcage, true)
      .setItemCost(8)
      .save(consumer, location(folder + "slimecage"));
    // slimeshell
    MaterialCastingRecipeBuilder.basinRecipe(TinkerTools.slimesuit.get(ArmorItem.Type.LEGGINGS))
      .setPart(TinkerToolParts.shell, true)
      .setItemCost(7)
      .save(consumer, location(folder + "slimeshell"));
    // slime boots
    MaterialCastingRecipeBuilder.basinRecipe(TinkerTools.slimesuit.get(ArmorItem.Type.BOOTS))
      .setPart(TinkerToolParts.laces, true)
      .setItemCost(4)
      .save(consumer, location(folder + "slime_boots"));

    // duplicate elytra with dragon scales
    ItemPartRecipeBuilder.item(Pattern.fromItem(TinkerToolParts.maille), ItemOutput.fromItem(Items.ELYTRA))
      .material(MaterialIds.dragonScale, 32)
      .setPatternItem(Ingredient.of(Items.ELYTRA))
      .save(consumer, location(folder + "elytra_copying"));
  }

  private void addRecycleRecipes(Consumer<FinishedRecipe> consumer) {
    String folder = "tools/recycling/";

    // main recycling recipe - uses tool definition for parts list
    PartBuilderToolRecycleBuilder.tools(SizedIngredient.of(DifferenceIngredient.of(Ingredient.of(TinkerTags.Items.MULTIPART_TOOL), Ingredient.of(TinkerTags.Items.UNRECYCLABLE))))
        .save(consumer, location(folder + "general"));
    // daggers want to enforce stack size 2 when recycling to prevent dupes
    PartBuilderToolRecycleBuilder.tools(SizedIngredient.fromItems(2, TinkerTools.dagger))
      .save(consumer, location(folder + "dagger"));

    // travelers gear has a part for the plating, but that would be a dupe in all cases other than boot plating
    // plus, the boots plating won't let you recover travelers gear, so just recycle to repair kit
    PartBuilderToolRecycleBuilder.tools(SizedIngredient.fromItems(TinkerTools.travelersGear.values().toArray(Item[]::new)))
      // repair kit cost matches exactly
      .part(TinkerToolParts.repairKit)
      // no good alternative to cuirass, so just do repair kit again. Means you can't choose it but you can get it
      .part(TinkerToolParts.repairKit)
      .save(consumer, location(folder + "travelers_gear"));
    PartBuilderToolRecycleBuilder.tool(TinkerTools.travelersShield)
      // repair kit cost matches exactly; would give you a shield core but that costs 4
      .part(TinkerToolParts.repairKit)
      // no good alternative to cuirass, so just do repair kit again. Means you can't choose it but you can get it
      .part(TinkerToolParts.repairKit)
      .save(consumer, location(folder + "travelers_shield"));

    // plate shields don't have a real tool part for the plating
    PartBuilderToolRecycleBuilder.tool(TinkerTools.plateShield)
      .part(TinkerToolParts.shieldCore)
      // repair kit costs 2 instead of 3, but is otherwise a good substitute
      .part(TinkerToolParts.repairKit)
      .save(consumer, location(folder + "plate_shield"));

    // slimesuit recycling
    for (ArmorItem.Type type : ArmorItem.Type.values()) {
      PartBuilderToolRecycleBuilder.tool(TinkerTools.slimesuit.get(type))
        // different parts for index 0
        .part(switch (type) {
          // helmet has no part for index 0 though
          case HELMET -> IMaterialItem.EMPTY;
          case CHESTPLATE -> TinkerToolParts.ribcage.get();
          case LEGGINGS -> TinkerToolParts.shell.get();
          case BOOTS -> TinkerToolParts.laces.get();
        })
        // slime lacks a part so do repair kit
        .part(TinkerToolParts.repairKit)
        .save(consumer, location(folder + "slime_" + type.getName()));
    }
    PartBuilderToolRecycleBuilder.tool(TinkerTools.slimeWings)
      .part(TinkerToolParts.repairKit)
      .save(consumer, location(folder + "slime_wings"));

    // crafting table tool recycling
    // flint and brick loses the brick as we don't know if you used seared or scorched
    PartBuilderRecycleBuilder.tool(TinkerTools.flintAndBrick)
      .result(new Pattern(TConstruct.MOD_ID, "shard"), Items.FLINT, 1)
      .save(consumer, location(folder + "flint_and_brick"));
    // slimestaff
    Pattern log = new Pattern(TConstruct.MOD_ID, "block");
    Pattern ingot = new Pattern(TConstruct.MOD_ID, "ingot");
    Pattern crystal = new Pattern(TConstruct.MOD_ID, "crystal");
    PartBuilderRecycleBuilder.tool(TinkerTools.earthStaff)
      .result(crystal, TinkerWorld.earthGeode, 2)
      .result(log, TinkerWorld.greenheart.getLog(), 2)
      .result(ingot, TinkerMaterials.cobalt.getIngotTag(), 1)
      .save(consumer, location(folder + "earth_staff"));
    PartBuilderRecycleBuilder.tool(TinkerTools.skyStaff)
      .result(crystal, TinkerWorld.skyGeode, 2)
      .result(log, TinkerWorld.skyroot.getLog(), 2)
      .result(ingot, TinkerMaterials.roseGold.getIngotTag(), 1)
      .save(consumer, location(folder + "sky_staff"));
    PartBuilderRecycleBuilder.tool(TinkerTools.ichorStaff)
      .result(crystal, TinkerWorld.ichorGeode, 2)
      .result(log, TinkerWorld.bloodshroom.getLog(), 2)
      .result(ingot, TinkerMaterials.queensSlime.getIngotTag(), 1)
      .save(consumer, location(folder + "ichor_staff"));
    PartBuilderRecycleBuilder.tool(TinkerTools.enderStaff)
      .result(crystal, TinkerWorld.enderGeode, 2)
      .result(log, TinkerWorld.enderbark.getLog(), 2)
      .result(ingot, Tags.Items.INGOTS_NETHERITE, 1)
      .save(consumer, location(folder + "ender_staff"));


    // ancient tools are not craftable so no default recycling. Give them the canonical parts for recycling
    PartBuilderToolRecycleBuilder.tool(TinkerTools.meltingPan)
      // again, no shield plating part; repair kit is good enough
      .part(TinkerToolParts.repairKit)
      .part(TinkerToolParts.bowLimb)
      .save(consumer, location(folder + "melting_pan"));
    PartBuilderToolRecycleBuilder.tool(TinkerTools.warPick)
      .part(TinkerToolParts.pickHead)
      .part(TinkerToolParts.bowLimb)
      .part(TinkerToolParts.bowstring)
      .save(consumer, location(folder + "war_pick"));
    PartBuilderToolRecycleBuilder.tool(TinkerTools.battlesign)
      .part(TinkerToolParts.largePlate)
      .part(TinkerToolParts.repairKit)
      .save(consumer, location(folder + "battlesign"));
    PartBuilderToolRecycleBuilder.tool(TinkerTools.swasher)
      .part(TinkerToolParts.smallBlade)
      .part(TinkerToolParts.toolHandle)
      .part(TinkerToolParts.bowGrip)
      .save(consumer, location(folder + "swasher"));
    PartBuilderToolRecycleBuilder.tools(SizedIngredient.of(ItemNameIngredient.from(TinkerTools.minotaurAxe.getId())))
      .part(TinkerToolParts.smallAxeHead)
      .part(TinkerToolParts.repairKit)
      .part(TinkerToolParts.toolHandle)
      .save(withCondition(consumer, new ModLoadedCondition("twilightforest")), location(folder + "minotaur_axe"));
  }

  private void addPartRecipes(Consumer<FinishedRecipe> consumer) {
    String partFolder = "tools/parts/";
    String castFolder = "smeltery/casts/";
    partRecipes(consumer, TinkerToolParts.repairKit, TinkerSmeltery.repairKitCast, 2, partFolder, castFolder);
    partCasting(consumer, TinkerToolParts.fakeIngot.get(), TinkerSmeltery.ingotCast, 1, partFolder);
    // fake storage items
    MaterialCastingRecipeBuilder.basinRecipe(TinkerToolParts.fakeStorageBlockItem.get())
      .setItemCost(9)
      .save(consumer, location(partFolder + "fake_storage_block_casting"));
    CompositeCastingRecipeBuilder.basin(TinkerToolParts.fakeStorageBlockItem.get(), 9)
      .save(consumer, location(partFolder + "fake_storage_block_composite"));
    // ingot to block
    ShapedRecipeBuilder.shaped(RecipeCategory.MISC, TinkerToolParts.fakeStorageBlock)
      .define('#', MaterialIngredient.of(TinkerToolParts.fakeIngot.get(), new MaterialHasPartPredicate(TinkerToolParts.fakeStorageBlockItem.get())))
      .pattern("###")
      .pattern("###")
      .pattern("###")
      .unlockedBy("has_item", has(TinkerToolParts.fakeIngot))
      .save(MaterialsConsumerBuilder.shaped("#").build(consumer), location(partFolder + "fake_ingot_to_block"));
    // block to ingot
    ShapelessRecipeBuilder.shapeless(RecipeCategory.MISC, TinkerToolParts.fakeIngot, 9)
      .requires(MaterialIngredient.of(TinkerToolParts.fakeStorageBlock, new MaterialHasPartPredicate(TinkerToolParts.fakeIngot.get())))
      .unlockedBy("has_item", has(TinkerToolParts.fakeStorageBlock))
      .save(MaterialsConsumerBuilder.shapeless(1).build(consumer), location(partFolder + "fake_block_to_ingots"));

    // head
    partRecipes(consumer, TinkerToolParts.pickHead,     TinkerSmeltery.pickHeadCast,     2, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.hammerHead,   TinkerSmeltery.hammerHeadCast,   8, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.smallAxeHead, TinkerSmeltery.smallAxeHeadCast, 2, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.broadAxeHead, TinkerSmeltery.broadAxeHeadCast, 8, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.smallBlade,   TinkerSmeltery.smallBladeCast,   2, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.broadBlade,   TinkerSmeltery.broadBladeCast,   8, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.bowLimb,      TinkerSmeltery.bowLimbCast,      2, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.bowGrip,      TinkerSmeltery.bowGripCast,      2, partFolder, castFolder);
    // arrow patterns are just a reusable pattern for the part builder
    ItemCastingRecipeBuilder.tableRecipe(TinkerSmeltery.arrowCast)
      .setFluidAndTime(TinkerFluids.moltenGold, FluidValues.INGOT)
      .setCast(ItemTags.ARROWS, true)
      .save(consumer, location(castFolder + "gold/arrow"));
    // other parts
    partRecipes(consumer, TinkerToolParts.toolBinding,  TinkerSmeltery.toolBindingCast,  1, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.toughBinding, TinkerSmeltery.toughBindingCast, 3, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.adzeHead,     TinkerSmeltery.adzeHeadCast,     2, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.largePlate,   TinkerSmeltery.largePlateCast,   4, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.toolHandle,   TinkerSmeltery.toolHandleCast,   1, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.toughHandle,  TinkerSmeltery.toughHandleCast,  3, partFolder, castFolder);
    // armor
    partWithDummy(consumer, TinkerToolParts.plating.get(ArmorItem.Type.HELMET),     TinkerSmeltery.dummyPlating.get(ArmorItem.Type.HELMET),     TinkerSmeltery.helmetPlatingCast,     3, partFolder, castFolder);
    partWithDummy(consumer, TinkerToolParts.plating.get(ArmorItem.Type.CHESTPLATE), TinkerSmeltery.dummyPlating.get(ArmorItem.Type.CHESTPLATE), TinkerSmeltery.chestplatePlatingCast, 6, partFolder, castFolder);
    partWithDummy(consumer, TinkerToolParts.plating.get(ArmorItem.Type.LEGGINGS),   TinkerSmeltery.dummyPlating.get(ArmorItem.Type.LEGGINGS),   TinkerSmeltery.leggingsPlatingCast,   5, partFolder, castFolder);
    partWithDummy(consumer, TinkerToolParts.plating.get(ArmorItem.Type.BOOTS),      TinkerSmeltery.dummyPlating.get(ArmorItem.Type.BOOTS),      TinkerSmeltery.bootsPlatingCast,      2, partFolder, castFolder);
    partRecipes(consumer, TinkerToolParts.maille, TinkerSmeltery.mailleCast, 2, partFolder, castFolder);

    // bowstrings and shield cores are part builder exclusive. Shield core additionally disallows anything that conflicts with casting shield plating (obsidian/nahuatl conflict)
    uncastablePart(consumer, TinkerToolParts.bowstring.get(), 1, null, partFolder);
    uncastablePart(consumer, TinkerToolParts.shieldCore.get(), 4, PlatingMaterialStats.SHIELD.getId(), partFolder);
    // slimesuit - not castable
    // no need to set stat conflict here as the part is made in the table while the tool is made in the basin
    uncastablePart(consumer, TinkerToolParts.ribcage.get(), 4, null, partFolder);
    uncastablePart(consumer, TinkerToolParts.shell.get(), 4, null, partFolder);
    uncastablePart(consumer, TinkerToolParts.laces.get(), 2, null, partFolder);
    // arrow parts are just part builder, no composite currently
    Ingredient arrowPattern = CompoundIngredient.of(Ingredient.of(TinkerTags.Items.DEFAULT_PATTERNS), Ingredient.of(TinkerSmeltery.arrowCast));
    PartRecipeBuilder.partRecipe(TinkerToolParts.arrowHead.get())
      .setPattern(TinkerToolParts.arrowHead)
      .setPatternItem(arrowPattern)
      .setCost(1)
      .setAllowUncraftable(true)
      .save(consumer, location(partFolder + "builder/arrow_head"));
    PartRecipeBuilder.partRecipe(TinkerToolParts.arrowShaft.get())
      .setPattern(TinkerToolParts.arrowShaft)
      .setPatternItem(arrowPattern)
      .setCost(1)
      .setAllowUncraftable(true)
      .save(consumer, location(partFolder + "builder/arrow_shaft"));
    PartRecipeBuilder.partRecipe(TinkerToolParts.fletching.get())
      .setPattern(TinkerToolParts.fletching)
      .setPatternItem(arrowPattern)
      .setCost(1)
      .setAllowUncraftable(true)
      .save(consumer, location(partFolder + "builder/fletching"));
  }

  /** Helper to create a casting recipe for a slimeskull variant */
  private void slimeskull(Consumer<FinishedRecipe> consumer, MaterialId material, ItemLike skull, String folder) {
    MaterialCastingRecipeBuilder.basinRecipe(TinkerTools.slimesuit.get(ArmorItem.Type.HELMET))
      .setCast(skull, CastPurpose.CONSUMED_OFFSET)
      .addExtraMaterial(material)
      .setItemCost(5)
      .setFluidSwapping(false) // will handle in a single recipe for all skulls
      .save(consumer, location(folder + "slime_skull/" + material.getPath()));
    MaterialSwappingRecipeBuilder.tools(TinkerTags.Items.SWAPPABLE_SKULLS)
      .index(0).material(material, skull).repairValue((int) (MaterialRecipe.INGOTS_PER_REPAIR * 2))
      .save(consumer, location(folder + "slime_skull/swapping/" + material.getPath()));
  }
}
