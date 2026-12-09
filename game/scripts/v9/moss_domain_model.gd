class_name MossDomainModel
extends RefCounted
## Gate M1 Domain Layer — Architectural Semantic Anchors, Moisture-Driven Growth Suitability,
## 4-Tier Multi-Scale Colony Rules, Artist Controls & Deterministic Serialization.
##
## Clean Architecture Domain Layer: Zero dependency on Node3D / SceneTree / Godot rendering.
## Same formulas power runtime generation, coverage calculation, heatmap export, and tests.

# ---------------------------------------------------------------------------
# 11 Mandatory Architectural Semantic Anchor Tags (Gate M1 Section 8.1)
# ---------------------------------------------------------------------------
const ANCHOR_WALL_BASE := "wall_base"
const ANCHOR_MORTAR_JOINT := "mortar_joint"
const ANCHOR_STONE_CRACK := "stone_crack"
const ANCHOR_INNER_CORNER := "inner_corner"
const ANCHOR_WINDOW_SILL := "window_sill"
const ANCHOR_WATER_RUNOFF := "water_runoff"
const ANCHOR_PIER_PLINTH := "pier_plinth"
const ANCHOR_FLOOR_JOINT := "floor_joint"
const ANCHOR_DAMAGED_STONE := "damaged_stone"
const ANCHOR_PROTECTED_ORNAMENT := "protected_ornament"
const ANCHOR_COMBAT_LANE := "combat_lane"

const ALL_ANCHOR_TYPES := [
	ANCHOR_WALL_BASE,
	ANCHOR_MORTAR_JOINT,
	ANCHOR_STONE_CRACK,
	ANCHOR_INNER_CORNER,
	ANCHOR_WINDOW_SILL,
	ANCHOR_WATER_RUNOFF,
	ANCHOR_PIER_PLINTH,
	ANCHOR_FLOOR_JOINT,
	ANCHOR_DAMAGED_STONE,
	ANCHOR_PROTECTED_ORNAMENT,
	ANCHOR_COMBAT_LANE,
]

# Priority Zones (Gate M1 Section 6)
const ZONE_P0_PRIMARY := "P0_PRIMARY"
const ZONE_P1_SECONDARY := "P1_SECONDARY"
const ZONE_P2_LOW := "P2_LOW"
const ZONE_P3_PROTECTED := "P3_PROTECTED"

# 4-Tier Multi-Scale Colony Width Bounds in meters (Gate M1 Section 8.3 — HARD CAP <= 2.00m)
const TIER_MICRO := "micro"
const TIER_SMALL := "small"
const TIER_MEDIUM := "medium"
const TIER_LARGE := "large"

const TIER_WIDTH_BOUNDS := {
	TIER_MICRO: Vector2(0.08, 0.25),
	TIER_SMALL: Vector2(0.25, 0.60),
	TIER_MEDIUM: Vector2(0.60, 1.20),
	TIER_LARGE: Vector2(1.20, 2.00),
}

# 7 Mandatory Moss Asset Categories (Gate M1 Section 4)
const CAT_MICRO := "micro_moss"
const CAT_SEAM := "seam_moss"
const CAT_SURFACE := "surface_colony"
const CAT_WALL_BASE := "wall_base_moss"
const CAT_CORNER := "corner_moss"
const CAT_PLINTH := "plinth_moss"
const CAT_FLOOR_CARPET := "floor_carpet_moss"

# Maps each asset ID to its measured real opaque coverage ratio (updated after asset bake;
# defaults calibrated conservatively and overridden by exact manifest JSON at runtime).
const DEFAULT_OPAQUE_FILL := {
	"micro_moss_01_fissure_specks": 0.14,
	"micro_moss_02_mortar_pockets": 0.18,
	"micro_moss_03_weathered_spores": 0.16,
	"seam_moss_01_broken_horizontal": 0.22,
	"seam_moss_02_stepped_mortar_l": 0.24,
	"seam_moss_03_vertical_crack_seam": 0.21,
	"surface_colony_01_velvet_archipelago": 0.34,
	"surface_colony_02_aged_ring_patina": 0.31,
	"surface_colony_03_seepage_fan": 0.33,
	"wall_base_moss_01_capillary_rise": 0.38,
	"wall_base_moss_02_mortar_climb": 0.36,
	"wall_base_moss_03_sparse_damp_apron": 0.28,
	"corner_moss_01_inner_vertical_l": 0.32,
	"corner_moss_02_recess_vertical_spine": 0.30,
	"corner_moss_03_upper_sill_angle": 0.29,
	"plinth_moss_01_stepped_chamfer": 0.31,
	"plinth_moss_02_base_groove_pocket": 0.29,
	"plinth_moss_03_aged_collar_ring": 0.27,
	"floor_carpet_moss_01_flagstone_web": 0.30,
	"floor_carpet_moss_02_damp_margin_mat": 0.34,
	"floor_carpet_moss_03_pooled_corner_carpet": 0.36,
}

const CATEGORY_ASSETS := {
	CAT_MICRO: [
		"micro_moss_01_fissure_specks",
		"micro_moss_02_mortar_pockets",
		"micro_moss_03_weathered_spores",
	],
	CAT_SEAM: [
		"seam_moss_01_broken_horizontal",
		"seam_moss_02_stepped_mortar_l",
		"seam_moss_03_vertical_crack_seam",
	],
	CAT_SURFACE: [
		"surface_colony_01_velvet_archipelago",
		"surface_colony_02_aged_ring_patina",
		"surface_colony_03_seepage_fan",
	],
	CAT_WALL_BASE: [
		"wall_base_moss_01_capillary_rise",
		"wall_base_moss_02_mortar_climb",
		"wall_base_moss_03_sparse_damp_apron",
	],
	CAT_CORNER: [
		"corner_moss_01_inner_vertical_l",
		"corner_moss_02_recess_vertical_spine",
		"corner_moss_03_upper_sill_angle",
	],
	CAT_PLINTH: [
		"plinth_moss_01_stepped_chamfer",
		"plinth_moss_02_base_groove_pocket",
		"plinth_moss_03_aged_collar_ring",
	],
	CAT_FLOOR_CARPET: [
		"floor_carpet_moss_01_flagstone_web",
		"floor_carpet_moss_02_damp_margin_mat",
		"floor_carpet_moss_03_pooled_corner_carpet",
	],
}

# Target regional actual-moss coverage ranges (Section 7)
const TARGET_REGION_COVERAGE := {
	"damp_wall_base": Vector2(0.15, 0.30),
	"dark_corner": Vector2(0.12, 0.25),
	"pier_plinth": Vector2(0.08, 0.18),
	"rear_apse_overall": Vector2(0.04, 0.10),
	"window_sill_runoff": Vector2(0.05, 0.15),
	"normal_wall": Vector2(0.01, 0.05),
	"floor_side_margins": Vector2(0.03, 0.08),
	"pier_upper_shaft": Vector2(0.00, 0.02),
	"combat_center": Vector2(0.00, 0.01),
	"altar_ornament": Vector2(0.00, 0.005),
}


## Exact Section 8.2 GrowthSuitability formula — clamped strictly to [0, 1].
static func compute_growth_suitability(env: Dictionary) -> float:
	var moisture := clampf(float(env.get("moisture", 0.0)), 0.0, 1.0)
	var cavity := clampf(float(env.get("cavity", 0.0)), 0.0, 1.0)
	var water_retention := clampf(float(env.get("water_retention", 0.0)), 0.0, 1.0)
	var shade := clampf(float(env.get("shade", 0.0)), 0.0, 1.0)
	var weathering := clampf(float(env.get("weathering", 0.0)), 0.0, 1.0)
	var surface_fitness := clampf(float(env.get("surface_fitness", 0.0)), 0.0, 1.0)
	var s := (
		moisture * 0.35
		+ cavity * 0.20
		+ water_retention * 0.15
		+ shade * 0.10
		+ weathering * 0.10
		+ surface_fitness * 0.10
	)
	return clampf(s, 0.0, 1.0)


## Exact Section 8.2 GrowthWeight formula — clamped strictly to [0, 1].
static func compute_growth_weight(suitability: float, env: Dictionary) -> float:
	var traffic := clampf(float(env.get("traffic", 0.0)), 0.0, 1.0)
	var drying := clampf(float(env.get("drying_exposure", 0.0)), 0.0, 1.0)
	var art_mask := clampf(float(env.get("art_direction_mask", 1.0)), 0.0, 1.0)
	var allowed_mask := clampf(float(env.get("allowed_surface_mask", 1.0)), 0.0, 1.0)
	var w := clampf(suitability, 0.0, 1.0) * (1.0 - traffic) * (1.0 - drying) * art_mask * allowed_mask
	return clampf(w, 0.0, 1.0)


## Selects valid moss categories strictly matching the surface semantic anchor (Section 4 & 8.4).
static func allowed_categories_for_anchor(anchor_type: String, tier: String) -> Array:
	if tier == TIER_MICRO:
		return [CAT_MICRO]
	match anchor_type:
		ANCHOR_WALL_BASE:
			return [CAT_WALL_BASE, CAT_SURFACE] if tier != TIER_SMALL else [CAT_WALL_BASE, CAT_SEAM]
		ANCHOR_MORTAR_JOINT:
			return [CAT_SEAM, CAT_MICRO]
		ANCHOR_STONE_CRACK:
			return [CAT_SEAM, CAT_MICRO]
		ANCHOR_INNER_CORNER:
			return [CAT_CORNER, CAT_WALL_BASE]
		ANCHOR_WINDOW_SILL, ANCHOR_WATER_RUNOFF:
			return [CAT_CORNER, CAT_SURFACE, CAT_SEAM]
		ANCHOR_PIER_PLINTH:
			return [CAT_PLINTH, CAT_WALL_BASE] if tier != TIER_SMALL else [CAT_PLINTH, CAT_SEAM]
		ANCHOR_FLOOR_JOINT:
			return [CAT_FLOOR_CARPET, CAT_SEAM]
		ANCHOR_DAMAGED_STONE:
			return [CAT_SURFACE, CAT_SEAM, CAT_MICRO]
		_:
			return []


## Builds the 3 genuinely distinct experimental preset configurations (Section 11).
## NOT naive 0.5x / 1.0x / 1.5x global density multipliers — each defines unique moisture
## sources, spatial asymmetry, pier erosion profiles, and architectural storytelling rhythm!
static func build_candidate_preset(preset_id: String) -> Dictionary:
	match preset_id:
		"A", "candidate_a", "restrained":
			return {
				"preset_id": "candidate_a",
				"label": "Candidate A — Restrained Ancient Cathedral",
				"seed": 10901,
				"global_density": 0.72,
				"max_single_width_m": 1.35,
				"allow_large_tier": false,
				"moisture_sources": [
					# Single subtle damp recess in deep NW rear corner & faint lower SW sill seep
					{"pos": Vector3(-13.4, 0.5, -13.6), "radius": 4.8, "strength": 0.78, "name": "NW_apse_capillary_corner"},
					{"pos": Vector3(13.2, 0.5, -13.6), "radius": 3.4, "strength": 0.52, "name": "NE_apse_shadow_seam"},
					{"pos": Vector3(-14.2, 0.4, 8.8), "radius": 2.8, "strength": 0.62, "name": "W_mid_pier_base_damp"},
					{"pos": Vector3(14.2, 0.4, 1.4), "radius": 2.4, "strength": 0.45, "name": "E_rear_pier_base_damp"},
				],
				# Deliberately asymmetric pier moisture multipliers (8 piers: L0..L3, R0..R3)
				"pier_asymmetry": {
					"pier_L_front": 0.15, "pier_L_mid": 0.85, "pier_L_rear": 0.55, "pier_L_apse": 0.70,
					"pier_R_front": 0.05, "pier_R_mid": 0.12, "pier_R_rear": 0.65, "pier_R_apse": 0.35,
				},
				"region_density": {
					"damp_wall_base": 0.80,
					"dark_corner": 0.78,
					"pier_plinth": 0.68,
					"rear_apse_overall": 0.42,
					"window_sill_runoff": 0.45,
					"normal_wall": 0.18,
					"floor_side_margins": 0.38,
					"pier_upper_shaft": 0.05,
					"combat_center": 0.0,
					"altar_ornament": 0.0,
				},
				"manual_growth_centers": [],
				"manual_exclusion_zones": [
					{"center": Vector3(0.0, 0.5, 8.4), "half_extents": Vector3(6.8, 3.0, 11.5), "reason": "P3_combat_lane"},
					{"center": Vector3(0.0, 2.2, -7.8), "half_extents": Vector3(5.6, 4.5, 4.2), "reason": "P3_hero_altar"},
				],
			}

		"C", "candidate_c", "reclaiming":
			return {
				"preset_id": "candidate_c",
				"label": "Candidate C — Nature Reclaiming Architecture",
				"seed": 30919,
				"global_density": 1.18,
				"max_single_width_m": 1.92,
				"allow_large_tier": true,
				"moisture_sources": [
					# Severe upper-west roof/lancet breach driving rich asymmetric reclamation on WEST + deep NW/NE corners
					{"pos": Vector3(-11.4, 5.2, -13.9), "radius": 6.4, "strength": 0.96, "name": "NW_breached_lancet_runoff"},
					{"pos": Vector3(-13.8, 1.0, -13.5), "radius": 7.0, "strength": 0.95, "name": "NW_deep_corner_seep"},
					{"pos": Vector3(-14.6, 1.2, 7.6), "radius": 6.2, "strength": 0.88, "name": "W_aisle_drainage_pool"},
					{"pos": Vector3(-14.4, 1.0, 15.6), "radius": 5.2, "strength": 0.78, "name": "SW_aisle_shadow_margin"},
					{"pos": Vector3(13.2, 1.6, -13.4), "radius": 5.6, "strength": 0.80, "name": "NE_apse_corner_damp"},
					{"pos": Vector3(10.8, 4.8, -13.9), "radius": 4.2, "strength": 0.68, "name": "NE_lancet_sill_drip"},
					{"pos": Vector3(14.5, 0.6, 1.8), "radius": 4.6, "strength": 0.65, "name": "E_rear_aisle_pocket"},
				],
				# Strong west-side erosion vs dry sunlit east-front stone breathing space!
				"pier_asymmetry": {
					"pier_L_front": 0.82, "pier_L_mid": 1.00, "pier_L_rear": 0.92, "pier_L_apse": 0.88,
					"pier_R_front": 0.18, "pier_R_mid": 0.35, "pier_R_rear": 0.78, "pier_R_apse": 0.72,
				},
				"region_density": {
					"damp_wall_base": 1.25,
					"dark_corner": 1.28,
					"pier_plinth": 1.12,
					"rear_apse_overall": 0.96,
					"window_sill_runoff": 1.20,
					"normal_wall": 0.58,
					"floor_side_margins": 1.15,
					"pier_upper_shaft": 0.32,
					"combat_center": 0.04,
					"altar_ornament": 0.0,
				},
				"manual_growth_centers": [
					{"pos": Vector3(-11.4, 3.4, -13.92), "anchor_type": ANCHOR_WATER_RUNOFF, "radius": 2.2, "tier": TIER_LARGE},
					{"pos": Vector3(-13.2, 0.02, 11.4), "anchor_type": ANCHOR_FLOOR_JOINT, "radius": 2.6, "tier": TIER_MEDIUM},
				],
				"manual_exclusion_zones": [
					{"center": Vector3(0.0, 0.5, 8.4), "half_extents": Vector3(6.2, 3.0, 10.8), "reason": "P3_combat_lane"},
					{"center": Vector3(0.0, 2.2, -7.8), "half_extents": Vector3(5.4, 4.5, 4.0), "reason": "P3_hero_altar"},
					# Preserve deliberate dry stone resting wall on sunlit upper-east clerestory bay!
					{"center": Vector3(11.5, 5.5, 11.0), "half_extents": Vector3(5.0, 4.5, 6.0), "reason": "art_dry_breathing_space"},
				],
			}

		_:
			# PRIORITY DEFAULT: Candidate B — Moisture-Driven Abandoned Cathedral
			return {
				"preset_id": "candidate_b",
				"label": "Candidate B — Moisture-Driven Abandoned Cathedral (PRIORITY)",
				"seed": 20907,
				"global_density": 1.00,
				"max_single_width_m": 1.78,
				"allow_large_tier": true,
				"moisture_sources": [
					# Authentic asymmetric hydrological story:
					# 1. Fractured NW lancet sill dripping down onto rear-left apse & corner
					{"pos": Vector3(-11.3, 4.7, -13.92), "radius": 5.2, "strength": 0.92, "name": "NW_lancet_sill_seep"},
					{"pos": Vector3(-13.6, 0.9, -13.60), "radius": 5.8, "strength": 0.94, "name": "NW_apse_dark_corner"},
					# 2. Secondary shadowed NE corner capillary damp (clearly weaker/different shape than NW!)
					{"pos": Vector3(13.1, 0.8, -13.65), "radius": 4.4, "strength": 0.72, "name": "NE_apse_recess_damp"},
					# 3. Localized west side-aisle floor seepage beside mid-left pier
					{"pos": Vector3(-14.2, 0.5, 8.6), "radius": 4.6, "strength": 0.84, "name": "W_mid_pier_seepage"},
					# 4. Subtle east-rear step shadow dampness (asymmetric offset from west!)
					{"pos": Vector3(13.8, 0.5, 1.4), "radius": 3.8, "strength": 0.68, "name": "E_rear_pier_shadow"},
					# 5. Dais outer step flank corner damp (left side only, avoiding central carpet!)
					{"pos": Vector3(-8.4, 0.35, 1.3), "radius": 2.8, "strength": 0.64, "name": "W_dais_step_flank"},
				],
				# Strong deliberate asymmetry across flanking piers (Section 7: 1 eroded, neighbors nearly clean!)
				"pier_asymmetry": {
					"pier_L_front": 0.30, "pier_L_mid": 0.95, "pier_L_rear": 0.68, "pier_L_apse": 0.82,
					"pier_R_front": 0.08, "pier_R_mid": 0.22, "pier_R_rear": 0.84, "pier_R_apse": 0.44,
				},
				"region_density": {
					"damp_wall_base": 1.00,
					"dark_corner": 1.00,
					"pier_plinth": 0.96,
					"rear_apse_overall": 0.78,
					"window_sill_runoff": 0.95,
					"normal_wall": 0.36,
					"floor_side_margins": 0.82,
					"pier_upper_shaft": 0.14,
					"combat_center": 0.0,
					"altar_ornament": 0.0,
				},
				"manual_growth_centers": [
					{"pos": Vector3(-11.3, 3.6, -13.92), "anchor_type": ANCHOR_WATER_RUNOFF, "radius": 1.8, "tier": TIER_LARGE},
				],
				"manual_exclusion_zones": [
					{"center": Vector3(0.0, 0.5, 8.4), "half_extents": Vector3(6.6, 3.0, 11.2), "reason": "P3_combat_lane"},
					{"center": Vector3(0.0, 2.2, -7.8), "half_extents": Vector3(5.6, 4.5, 4.2), "reason": "P3_hero_altar"},
					{"center": Vector3(0.0, 6.2, -13.9), "half_extents": Vector3(4.5, 4.8, 1.5), "reason": "P3_central_stained_glass"},
				],
			}


## Evaluates normalized moisture field [0, 1] at any 3D point from architectural moisture sources.
static func sample_moisture_field(world_pos: Vector3, preset: Dictionary) -> float:
	var sources: Array = preset.get("moisture_sources", [])
	var max_m := 0.06  # Ambient ancient stone baseline
	var sum_boost := 0.0
	for src in sources:
		var spos: Vector3 = src["pos"]
		var rad: float = maxf(float(src["radius"]), 0.1)
		var strength: float = float(src["strength"])
		# Vertical capillary rise decays faster upward than downward runoff!
		var dvec := world_pos - spos
		var dy_scale := 1.45 if dvec.y > 0.0 else 0.78
		var eff_dist := Vector3(dvec.x, dvec.y * dy_scale, dvec.z).length()
		if eff_dist < rad:
			var t := 1.0 - (eff_dist / rad)
			var falloff := t * t * (3.0 - 2.0 * t)
			var val := strength * falloff
			max_m = maxf(max_m, val)
			sum_boost += val * 0.18
	return clampf(max_m + sum_boost * 0.35, 0.0, 1.0)


## Checks whether a world position falls inside any artist manual exclusion box.
static func is_in_exclusion_zone(world_pos: Vector3, preset: Dictionary) -> bool:
	var zones: Array = preset.get("manual_exclusion_zones", [])
	for z in zones:
		var c: Vector3 = z["center"]
		var h: Vector3 = z["half_extents"]
		if absf(world_pos.x - c.x) <= h.x and absf(world_pos.y - c.y) <= h.y and absf(world_pos.z - c.z) <= h.z:
			return true
	return false


## Serializes generated colonies + parameters cleanly to JSON-compatible Dictionary (Section 10).
static func serialize_layout(preset: Dictionary, colonies: Array[Dictionary], stats: Dictionary) -> Dictionary:
	var out_colonies: Array = []
	for col in colonies:
		var p: Vector3 = col["pos"]
		var sz: Vector2 = col["size"]
		var r: Vector3 = col["rot_deg"]
		out_colonies.append({
			"id": col["id"],
			"asset_id": col["asset_id"],
			"category": col["category"],
			"tier": col["tier"],
			"anchor_type": col["anchor_type"],
			"region": col["region"],
			"pos": [snappedf(p.x, 0.001), snappedf(p.y, 0.001), snappedf(p.z, 0.001)],
			"size": [snappedf(sz.x, 0.001), snappedf(sz.y, 0.001)],
			"rot_deg": [snappedf(r.x, 0.1), snappedf(r.y, 0.1), snappedf(r.z, 0.1)],
			"flip_x": bool(col.get("flip_x", false)),
			"growth_suitability": snappedf(float(col.get("suitability", 0.0)), 0.001),
			"growth_weight": snappedf(float(col.get("weight", 0.0)), 0.001),
			"locked": bool(col.get("locked", false)),
			"deleted": bool(col.get("deleted", false)),
		})
	return {
		"schema": "cathedral_moss_m1_v1",
		"preset_id": preset.get("preset_id", "candidate_b"),
		"label": preset.get("label", ""),
		"seed": int(preset.get("seed", 20907)),
		"global_density": float(preset.get("global_density", 1.0)),
		"max_single_width_m": float(preset.get("max_single_width_m", 1.8)),
		"region_density": preset.get("region_density", {}),
		"colony_count": out_colonies.size(),
		"stats": stats,
		"colonies": out_colonies,
	}
