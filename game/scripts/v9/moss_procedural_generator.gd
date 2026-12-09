class_name MossProceduralGenerator
extends RefCounted
## Gate M1 Application / Adapter Layer — Deterministic Moisture-Driven 4-Tier Moss Generator
## Builds semantic architectural anchors directly matching the cathedral geometry, computes
## GrowthSuitability & GrowthWeight, spawns 4-tier non-mirrored moss colonies with strict
## surface orientation constraints, calculates exact opaque-area regional coverage, and renders
## both runtime moss decals and optional 3D debug heatmap / semantic anchor overlays.

const MOSS_SHADER_PATH := "res://shaders/cathedral_v9/v9_moss_decal.gdshader"
const MOSS_TEX_DIR := "res://assets/textures/cathedral_v9/moss_m1/"

var _preset: Dictionary = {}
var _anchors: Array[Dictionary] = []
var _colonies: Array[Dictionary] = []
var _stats: Dictionary = {}
var _opaque_fill_map: Dictionary = {}
var _tex_cache: Dictionary = {}
var _moss_mats: Array[ShaderMaterial] = []
var _moss_shader: Shader = null


func _init() -> void:
	_opaque_fill_map = MossDomainModel.DEFAULT_OPAQUE_FILL.duplicate(true)
	_load_measured_opaque_fills()


func _load_measured_opaque_fills() -> void:
	var manifest_abs := ProjectSettings.globalize_path(MOSS_TEX_DIR + "moss_m1_manifest.json")
	if not FileAccess.file_exists(manifest_abs):
		return
	var txt := FileAccess.get_file_as_string(manifest_abs)
	var parsed: Variant = JSON.parse_string(txt)
	if parsed is Dictionary and parsed.has("assets"):
		for aid in parsed["assets"]:
			var rec: Dictionary = parsed["assets"][aid]
			if rec.has("opaque_fill_ratio"):
				_opaque_fill_map[str(aid)] = float(rec["opaque_fill_ratio"])


func get_anchors() -> Array[Dictionary]:
	return _anchors


func get_colonies() -> Array[Dictionary]:
	return _colonies


func get_stats() -> Dictionary:
	return _stats


func get_preset() -> Dictionary:
	return _preset


func get_moss_materials() -> Array[ShaderMaterial]:
	return _moss_mats


## Builds the full architectural semantic anchor set aligned to existing cathedral geometry.
## Reuses cathedral coordinates directly without rebuilding architecture (Gate M1 Section 8.1).
func build_semantic_anchors(preset: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var pier_asym: Dictionary = preset.get("pier_asymmetry", {})

	# Helper to construct a richly annotated architectural semantic anchor
	var add_anchor := func(
		aid: String,
		anchor_type: String,
		region: String,
		zone: String,
		pos: Vector3,
		normal: Vector3,
		rot_deg: Vector3,
		span_uv: Vector2,
		env_base: Dictionary,
		surface_mode: String
	) -> void:
		var env := env_base.duplicate(true)
		var field_m := MossDomainModel.sample_moisture_field(pos, preset)
		env["moisture"] = clampf(maxf(float(env.get("moisture", 0.0)), field_m), 0.0, 1.0)
		var excluded := MossDomainModel.is_in_exclusion_zone(pos, preset)
		if excluded:
			env["allowed_surface_mask"] = 0.0
		var suit := MossDomainModel.compute_growth_suitability(env)
		var wt := MossDomainModel.compute_growth_weight(suit, env)
		out.append({
			"anchor_id": aid,
			"anchor_type": anchor_type,
			"region": region,
			"zone": zone,
			"pos": pos,
			"normal": normal.normalized(),
			"rot_deg": rot_deg,
			"span": span_uv,
			"surface_mode": surface_mode,  # wall_base | wall_horiz | wall_vert | corner | plinth | floor | surface
			"env": env,
			"suitability": suit,
			"weight": wt,
			"excluded": excluded,
		})

	# ------------------------------------------------------------------
	# 1. REAR APSE WALL BASE (Flush on Z=-14.07, resting on choir dais Y=0.96 -> Y=1.42) — P0 PRIMARY
	# ------------------------------------------------------------------
	var apse_base_xs := [-13.1, -11.6, -10.1, -8.5, -7.2, 7.2, 8.8, 10.4, 11.9, 13.1]
	for i in range(apse_base_xs.size()):
		var x: float = apse_base_xs[i]
		var is_west := x < 0.0
		var is_corner_adj := absf(x) > 12.0
		var atype := MossDomainModel.ANCHOR_INNER_CORNER if is_corner_adj else MossDomainModel.ANCHOR_WALL_BASE
		var reg := "dark_corner" if is_corner_adj else "damp_wall_base"
		add_anchor.call(
			"apse_base_%02d" % i, atype, reg, MossDomainModel.ZONE_P0_PRIMARY,
			Vector3(x, 1.48, -14.06), Vector3(0, 0, 1), Vector3(0, 0, 0),
			Vector2(1.8, 1.1),
			{
				"moisture": 0.78 if is_west else 0.58,
				"cavity": 0.80 if is_corner_adj else 0.68,
				"water_retention": 0.82 if is_west else 0.66,
				"shade": 0.85 if is_corner_adj else 0.70,
				"weathering": 0.76 if is_west else 0.60,
				"surface_fitness": 0.88,
				"traffic": 0.02,
				"drying_exposure": 0.10 if is_west else 0.24,
				"art_direction_mask": 0.96 if is_west else 0.80,
				"allowed_surface_mask": 1.0,
			},
			"corner" if is_corner_adj else "wall_base"
		)

	# ------------------------------------------------------------------
	# 2. REAR APSE INNER CORNERS (flush beside apse buttress pilasters at X=+-13.25) — P0 PRIMARY
	# ------------------------------------------------------------------
	var corner_specs := [
		["corner_nw_low",  Vector3(-13.22, 1.85, -14.05), Vector3(0, 0, 0), 0.94, 0.08],
		["corner_nw_mid",  Vector3(-13.22, 3.45, -14.05), Vector3(0, 0, 0), 0.86, 0.14],
		["corner_ne_low",  Vector3( 13.18, 1.75, -14.05), Vector3(0, 0, 0), 0.76, 0.20],
		["corner_ne_mid",  Vector3( 13.18, 3.25, -14.05), Vector3(0, 0, 0), 0.62, 0.26],
		["corner_w_apse",  Vector3(-12.40, 1.45, -6.30),  Vector3(0, 90, 0), 0.84, 0.14],
		["corner_e_apse",  Vector3( 12.40, 1.35, -6.30),  Vector3(0,-90, 0), 0.64, 0.24],
	]
	for cs in corner_specs:
		add_anchor.call(
			cs[0], MossDomainModel.ANCHOR_INNER_CORNER, "dark_corner", MossDomainModel.ZONE_P0_PRIMARY,
			cs[1], Vector3(0, 0, 1), cs[2], Vector2(1.4, 1.9),
			{
				"moisture": float(cs[3]), "cavity": 0.90, "water_retention": 0.84,
				"shade": 0.92, "weathering": 0.78, "surface_fitness": 0.88,
				"traffic": 0.0, "drying_exposure": float(cs[4]),
				"art_direction_mask": 0.96, "allowed_surface_mask": 1.0,
			},
			"corner"
		)

	# ------------------------------------------------------------------
	# 3. WINDOW SILLS & WATER RUNOFF PATHS (directly beneath Left/Right lancets at X=+-10.2, Y_sill=4.11!)
	# ------------------------------------------------------------------
	var sill_specs := [
		["sill_nw_main",    MossDomainModel.ANCHOR_WINDOW_SILL,  Vector3(-10.25, 3.92, -14.06), 0.92, 0.14, 0.96],
		["runoff_nw_upper", MossDomainModel.ANCHOR_WATER_RUNOFF, Vector3(-10.45, 2.95, -14.06), 0.90, 0.14, 0.94],
		["runoff_nw_lower", MossDomainModel.ANCHOR_WATER_RUNOFF, Vector3(-10.10, 1.98, -14.06), 0.86, 0.12, 0.90],
		["damaged_nw_mid",  MossDomainModel.ANCHOR_DAMAGED_STONE,Vector3( -8.55, 2.85, -14.06), 0.76, 0.20, 0.84],
		["sill_ne_main",    MossDomainModel.ANCHOR_WINDOW_SILL,  Vector3( 10.20, 3.92, -14.06), 0.68, 0.30, 0.74],
		["runoff_ne_lower", MossDomainModel.ANCHOR_WATER_RUNOFF, Vector3( 10.05, 2.55, -14.06), 0.60, 0.34, 0.66],
		["crack_w_apse",    MossDomainModel.ANCHOR_STONE_CRACK,  Vector3( -7.65, 2.35, -14.06), 0.66, 0.24, 0.78],
		["mortar_e_apse",   MossDomainModel.ANCHOR_MORTAR_JOINT, Vector3(  8.35, 2.25, -14.06), 0.56, 0.34, 0.68],
		["mortar_w_dado",   MossDomainModel.ANCHOR_MORTAR_JOINT, Vector3(-11.80, 3.25, -14.06), 0.78, 0.18, 0.86],
	]
	for ss in sill_specs:
		var reg := "window_sill_runoff" if (ss[1] == MossDomainModel.ANCHOR_WINDOW_SILL or ss[1] == MossDomainModel.ANCHOR_WATER_RUNOFF) else "rear_apse_overall"
		add_anchor.call(
			ss[0], ss[1], reg, MossDomainModel.ZONE_P0_PRIMARY if float(ss[3]) >= 0.75 else MossDomainModel.ZONE_P1_SECONDARY,
			ss[2], Vector3(0, 0, 1), Vector3(0, 0, 0), Vector2(1.5, 1.4),
			{
				"moisture": float(ss[3]), "cavity": 0.78, "water_retention": 0.76,
				"shade": 0.64, "weathering": 0.82, "surface_fitness": 0.84,
				"traffic": 0.0, "drying_exposure": float(ss[4]),
				"art_direction_mask": float(ss[5]), "allowed_surface_mask": 1.0,
			},
			"wall_vert" if ss[1] == MossDomainModel.ANCHOR_WATER_RUNOFF or ss[1] == MossDomainModel.ANCHOR_STONE_CRACK else "wall_horiz"
		)

	# ------------------------------------------------------------------
	# 4. REAR APSE NORMAL UPPER WALL (P2 LOW PROB — mostly dry breathing stone!)
	# ------------------------------------------------------------------
	var upper_wall_specs := [
		["apse_upper_w1", Vector3(-12.50, 6.20, -14.06), 0.42, 0.44],
		["apse_upper_w2", Vector3( -7.75, 5.80, -14.06), 0.32, 0.54],
		["apse_upper_e1", Vector3(  7.85, 5.95, -14.06), 0.20, 0.68],
		["apse_upper_e2", Vector3( 12.60, 6.35, -14.06), 0.28, 0.58],
	]
	for uw in upper_wall_specs:
		add_anchor.call(
			uw[0], MossDomainModel.ANCHOR_MORTAR_JOINT, "normal_wall", MossDomainModel.ZONE_P2_LOW,
			uw[1], Vector3(0, 0, 1), Vector3(0, 0, 0), Vector2(1.4, 0.8),
			{
				"moisture": float(uw[2]), "cavity": 0.46, "water_retention": 0.32,
				"shade": 0.44, "weathering": 0.52, "surface_fitness": 0.68,
				"traffic": 0.0, "drying_exposure": float(uw[3]),
				"art_direction_mask": 0.52, "allowed_surface_mask": 1.0,
			},
			"wall_horiz"
		)

	# ------------------------------------------------------------------
	# 5. FLANKING PIER PLINTHS & LOWER SHAFTS (Flush on V9 octagonal pier plinth faces X=+-12.42!)
	# ------------------------------------------------------------------
	var piers := [
		["pier_L_front", -14.00, 16.20,  1.0],
		["pier_L_mid",   -14.00,  8.70,  1.0],
		["pier_L_rear",  -14.00,  1.20,  1.0],
		["pier_L_apse",  -14.00, -6.30,  1.0],
		["pier_R_front",  14.00, 16.20, -1.0],
		["pier_R_mid",    14.00,  8.70, -1.0],
		["pier_R_rear",   14.00,  1.20, -1.0],
		["pier_R_apse",   14.00, -6.30, -1.0],
	]
	for pr in piers:
		var pname: String = pr[0]
		var px: float = pr[1]
		var pz: float = pr[2]
		var inward: float = pr[3]  # +1 faces +X (west pier), -1 faces -X (east pier)
		var asym: float = float(pier_asym.get(pname, 0.5))
		var rot_in := Vector3(0, 90.0 * inward, 0)
		var rot_diag := Vector3(0, 45.0 * inward, 0)

		# Plinth inner face flush on octagonal plinth (radius 1.48 -> X = px + 1.50*inward!)
		add_anchor.call(
			pname + "_plinth_in", MossDomainModel.ANCHOR_PIER_PLINTH, "pier_plinth", MossDomainModel.ZONE_P0_PRIMARY,
			Vector3(px + 1.50 * inward, 0.52, pz), Vector3(inward, 0, 0), rot_in, Vector2(1.45, 0.90),
			{
				"moisture": clampf(0.24 + asym * 0.72, 0.0, 1.0),
				"cavity": 0.78, "water_retention": 0.74,
				"shade": 0.76 if inward > 0 else 0.60,
				"weathering": 0.52 + asym * 0.38, "surface_fitness": 0.88,
				"traffic": 0.06, "drying_exposure": clampf(0.52 - asym * 0.42, 0.05, 0.82),
				"art_direction_mask": clampf(0.28 + asym * 0.72, 0.0, 1.0),
				"allowed_surface_mask": 1.0,
			},
			"plinth"
		)
		# Plinth diagonal front-chamfer face facing CAM B cleanly (45 deg!)
		add_anchor.call(
			pname + "_plinth_diag", MossDomainModel.ANCHOR_PIER_PLINTH, "pier_plinth", MossDomainModel.ZONE_P0_PRIMARY,
			Vector3(px + 1.08 * inward, 0.48, pz + 1.08), Vector3(inward * 0.707, 0, 0.707), rot_diag, Vector2(1.25, 0.86),
			{
				"moisture": clampf(0.20 + asym * 0.68, 0.0, 1.0),
				"cavity": 0.74, "water_retention": 0.70,
				"shade": 0.68, "weathering": 0.50 + asym * 0.36, "surface_fitness": 0.84,
				"traffic": 0.10, "drying_exposure": clampf(0.56 - asym * 0.40, 0.06, 0.85),
				"art_direction_mask": clampf(0.24 + asym * 0.76, 0.0, 1.0),
				"allowed_surface_mask": 1.0,
			},
			"plinth"
		)
		# Lower drum horizontal mortar seam flush on pier colonnette face (X = px + 1.18*inward)
		add_anchor.call(
			pname + "_seam_low", MossDomainModel.ANCHOR_MORTAR_JOINT, "pier_plinth", MossDomainModel.ZONE_P1_SECONDARY,
			Vector3(px + 1.18 * inward, 1.65, pz + 0.06), Vector3(inward, 0, 0), rot_in, Vector2(1.10, 0.46),
			{
				"moisture": clampf(0.16 + asym * 0.58, 0.0, 1.0),
				"cavity": 0.70, "water_retention": 0.56,
				"shade": 0.58, "weathering": 0.54, "surface_fitness": 0.76,
				"traffic": 0.0, "drying_exposure": clampf(0.58 - asym * 0.34, 0.16, 0.86),
				"art_direction_mask": clampf(0.18 + asym * 0.74, 0.0, 1.0),
				"allowed_surface_mask": 1.0,
			},
			"wall_horiz"
		)
		# Upper pier shaft (P2 LOW — nearly moss-free!)
		add_anchor.call(
			pname + "_upper_shaft", MossDomainModel.ANCHOR_STONE_CRACK, "pier_upper_shaft", MossDomainModel.ZONE_P2_LOW,
			Vector3(px + 1.18 * inward, 4.35, pz - 0.10), Vector3(inward, 0, 0), rot_in, Vector2(0.75, 1.15),
			{
				"moisture": clampf(0.08 + asym * 0.36, 0.0, 1.0),
				"cavity": 0.46, "water_retention": 0.26,
				"shade": 0.44, "weathering": 0.44, "surface_fitness": 0.60,
				"traffic": 0.0, "drying_exposure": 0.66,
				"art_direction_mask": clampf(asym * 0.52, 0.0, 0.68),
				"allowed_surface_mask": 1.0,
			},
			"wall_vert"
		)

	# ------------------------------------------------------------------
	# 6. FLOOR MARGINS, DAIS STEP FLANKS & SIDE AISLES (Flush at Y=0.020, ZERO CENTER!)
	# ------------------------------------------------------------------
	var floor_margin_specs := [
		["floor_w_front_edge",  Vector3(-11.60, 0.020, 16.40), 0.74, 0.14, 0.20],
		["floor_w_mid_pool",    Vector3(-11.45, 0.020,  9.60), 0.88, 0.08, 0.12],
		["floor_w_mid_seam",    Vector3( -9.60, 0.020,  8.15), 0.68, 0.20, 0.24],
		["floor_w_rear_step",   Vector3( -9.45, 0.020,  2.15), 0.82, 0.10, 0.16],
		["floor_w_dais_corner", Vector3( -9.15, 0.260,  1.15), 0.74, 0.08, 0.20],
		["floor_w_aisle_deep",  Vector3(-11.85, 0.020,  3.80), 0.84, 0.08, 0.16],
		["floor_e_front_edge",  Vector3( 11.75, 0.020, 15.80), 0.36, 0.22, 0.44],
		["floor_e_mid_seam",    Vector3( 11.35, 0.020,  7.40), 0.46, 0.18, 0.38],
		["floor_e_rear_step",   Vector3( 10.10, 0.020,  2.15), 0.72, 0.12, 0.24],
		["floor_e_aisle_deep",  Vector3( 11.80, 0.020,  0.40), 0.74, 0.08, 0.22],
		["floor_e_dais_flank",  Vector3(  9.25, 0.260,  0.95), 0.52, 0.12, 0.34],
	]
	for fm in floor_margin_specs:
		add_anchor.call(
			fm[0], MossDomainModel.ANCHOR_FLOOR_JOINT, "floor_side_margins",
			MossDomainModel.ZONE_P0_PRIMARY if float(fm[2]) >= 0.75 else MossDomainModel.ZONE_P1_SECONDARY,
			fm[1], Vector3(0, 1, 0), Vector3(-90.0, 0.0, 0.0), Vector2(1.5, 1.3),
			{
				"moisture": float(fm[2]), "cavity": 0.62, "water_retention": 0.78,
				"shade": 0.68, "weathering": 0.64, "surface_fitness": 0.80,
				"traffic": float(fm[3]), "drying_exposure": float(fm[4]),
				"art_direction_mask": 0.90, "allowed_surface_mask": 1.0,
			},
			"floor"
		)

	# ------------------------------------------------------------------
	# 7. EXPLICIT P3 PROTECTED ANCHORS (Combat Lane + Hero Altar + Glass)
	#    Recorded explicitly so the Semantic Anchor Distribution Map &
	#    GrowthSuitability Heatmap prove why center combat & altar stay clean!
	# ------------------------------------------------------------------
	var p3_specs := [
		["p3_combat_center",     MossDomainModel.ANCHOR_COMBAT_LANE,        "combat_center", Vector3( 0.0, 0.02,  8.40)],
		["p3_combat_medallion",  MossDomainModel.ANCHOR_PROTECTED_ORNAMENT, "combat_center", Vector3( 0.0, 0.02, 11.20)],
		["p3_combat_left_lane",  MossDomainModel.ANCHOR_COMBAT_LANE,        "combat_center", Vector3(-3.6, 0.02,  8.40)],
		["p3_combat_right_lane", MossDomainModel.ANCHOR_COMBAT_LANE,        "combat_center", Vector3( 3.6, 0.02,  8.40)],
		["p3_altar_mensa",       MossDomainModel.ANCHOR_PROTECTED_ORNAMENT, "altar_ornament",Vector3( 0.0, 1.95, -7.80)],
		["p3_altar_steps",       MossDomainModel.ANCHOR_PROTECTED_ORNAMENT, "altar_ornament",Vector3( 0.0, 0.60, -1.60)],
		["p3_glass_center",      MossDomainModel.ANCHOR_PROTECTED_ORNAMENT, "altar_ornament",Vector3( 0.0, 6.20,-13.94)],
	]
	for p3 in p3_specs:
		add_anchor.call(
			p3[0], p3[1], p3[2], MossDomainModel.ZONE_P3_PROTECTED,
			p3[3], Vector3(0, 1, 0), Vector3(-90.0, 0.0, 0.0), Vector2(4.0, 4.0),
			{
				"moisture": 0.14, "cavity": 0.18, "water_retention": 0.15,
				"shade": 0.18, "weathering": 0.25, "surface_fitness": 0.40,
				"traffic": 0.94 if p3[1] == MossDomainModel.ANCHOR_COMBAT_LANE else 0.35,
				"drying_exposure": 0.72,
				"art_direction_mask": 0.0, "allowed_surface_mask": 0.0,
			},
			"floor"
		)

	return out


## Surface-constrained orientation (Section 8.4: NEVER arbitrary random rotation!).
func _constrained_rotation(base_rot: Vector3, surface_mode: String, rng: RandomNumberGenerator) -> Vector3:
	match surface_mode:
		"wall_base":
			# Strictly bottom-anchored upright; max +-3 deg subtle organic tilt
			return base_rot + Vector3(0.0, 0.0, rng.randf_range(-3.0, 3.0))
		"wall_horiz":
			# Follows horizontal mortar bed joint; max +-3 deg
			return base_rot + Vector3(0.0, 0.0, rng.randf_range(-3.0, 3.0))
		"wall_vert":
			# Follows downward water runoff / vertical fissure; max +-5 deg
			return base_rot + Vector3(0.0, 0.0, rng.randf_range(-5.0, 5.0))
		"corner":
			# Hugs inner corner seam; zero arbitrary twist
			return base_rot + Vector3(0.0, 0.0, rng.randf_range(-2.5, 2.5))
		"plinth":
			# Flush to stepped pier plinth bevel
			return base_rot + Vector3(0.0, 0.0, rng.randf_range(-3.5, 3.5))
		"floor":
			# Aligned to orthogonal flagstone slab grid (+0, 90, 180, or 270 deg + small organic jitter)
			var quad_turn := float(rng.randi_range(0, 3)) * 90.0
			return Vector3(-90.0, quad_turn + rng.randf_range(-7.0, 7.0), 0.0)
		_:
			return base_rot + Vector3(0.0, 0.0, rng.randf_range(-6.0, 6.0))


## Deterministic 4-tier multi-scale procedural generation from a preset Dictionary.
func generate_layout(preset: Dictionary) -> Dictionary:
	var t0_usec := Time.get_ticks_usec()
	_preset = preset.duplicate(true)
	_anchors = build_semantic_anchors(_preset)
	_colonies.clear()

	var rng := RandomNumberGenerator.new()
	rng.seed = int(_preset.get("seed", 20907))

	var g_dens: float = float(_preset.get("global_density", 1.0))
	var reg_dens: Dictionary = _preset.get("region_density", {})
	var max_w_cap: float = minf(float(_preset.get("max_single_width_m", 1.80)), 2.00)
	var allow_large: bool = bool(_preset.get("allow_large_tier", true))

	var col_idx := 0

	# Track regional effective opaque moss area (m^2)
	var reg_moss_area := {}
	var tier_counts := {
		MossDomainModel.TIER_MICRO: 0,
		MossDomainModel.TIER_SMALL: 0,
		MossDomainModel.TIER_MEDIUM: 0,
		MossDomainModel.TIER_LARGE: 0,
	}
	var cat_counts := {}

	var spawn_entry := func(
		anchor: Dictionary,
		tier: String,
		pos: Vector3,
		rot_deg: Vector3,
		width_m: float,
		aspect: float,
		category_override: String
	) -> void:
		if MossDomainModel.is_in_exclusion_zone(pos, _preset):
			return
		var w_clamped := clampf(width_m, 0.08, max_w_cap)
		var h_clamped := clampf(w_clamped * aspect, 0.08, max_w_cap)
		var cat := category_override
		if cat.is_empty():
			var allowed := MossDomainModel.allowed_categories_for_anchor(str(anchor["anchor_type"]), tier)
			if allowed.is_empty():
				return
			cat = allowed[rng.randi_range(0, allowed.size() - 1)]
		var assets: Array = MossDomainModel.CATEGORY_ASSETS.get(cat, [])
		if assets.is_empty():
			return
		var asset_id: String = assets[rng.randi_range(0, assets.size() - 1)]
		# Only subtle biological tint variation (preserving olive/sage discipline)
		var tint_shift := rng.randf_range(0.92, 1.04)
		var dry_shift := rng.randf_range(0.96, 1.05)
		var tint := Color(
			clampf(0.98 * tint_shift * dry_shift, 0.80, 1.06),
			clampf(1.00 * tint_shift, 0.82, 1.06),
			clampf(0.96 * tint_shift, 0.78, 1.04)
		)
		var flip_x: bool = (rng.randf() < 0.45) and (str(anchor["surface_mode"]) != "corner")
		var fill_ratio: float = float(_opaque_fill_map.get(asset_id, 0.30))
		var opaque_area := w_clamped * h_clamped * fill_ratio
		var reg: String = anchor["region"]
		reg_moss_area[reg] = float(reg_moss_area.get(reg, 0.0)) + opaque_area
		tier_counts[tier] = int(tier_counts.get(tier, 0)) + 1
		cat_counts[cat] = int(cat_counts.get(cat, 0)) + 1

		_colonies.append({
			"id": "moss_%03d" % (_colonies.size() + 1),
			"anchor_id": anchor["anchor_id"],
			"anchor_type": anchor["anchor_type"],
			"region": reg,
			"surface_mode": anchor["surface_mode"],
			"tier": tier,
			"category": cat,
			"asset_id": asset_id,
			"pos": pos,
			"size": Vector2(w_clamped, h_clamped),
			"rot_deg": rot_deg,
			"flip_x": flip_x,
			"tint": tint,
			"albedo_gain": rng.randf_range(0.92, 1.02),
			"suitability": float(anchor["suitability"]),
			"weight": float(anchor["weight"]),
			"opaque_area_m2": opaque_area,
			"locked": false,
			"deleted": false,
		})

	# Step 1: Deterministic primary + hierarchical satellite generation per semantic anchor
	for anchor in _anchors:
		if bool(anchor["excluded"]):
			continue
		var reg: String = str(anchor["region"])
		var r_mult: float = float(reg_dens.get(reg, 0.5)) * g_dens
		var wt: float = float(anchor["weight"])
		var eff_prob := clampf(wt * r_mult * 1.15, 0.0, 1.0)
		if eff_prob < 0.14:
			continue
		if rng.randf() > eff_prob:
			continue

		# Determine primary colony tier strictly by GrowthWeight + anchor type
		var primary_tier := MossDomainModel.TIER_SMALL
		if allow_large and wt >= 0.62 and r_mult >= 0.85 and str(anchor["zone"]) == MossDomainModel.ZONE_P0_PRIMARY:
			primary_tier = MossDomainModel.TIER_LARGE if rng.randf() < 0.55 else MossDomainModel.TIER_MEDIUM
		elif wt >= 0.38 and str(anchor["zone"]) != MossDomainModel.ZONE_P2_LOW:
			primary_tier = MossDomainModel.TIER_MEDIUM
		elif wt >= 0.22:
			primary_tier = MossDomainModel.TIER_SMALL
		else:
			primary_tier = MossDomainModel.TIER_MICRO

		var bounds: Vector2 = MossDomainModel.TIER_WIDTH_BOUNDS[primary_tier]
		var pw := rng.randf_range(bounds.x, minf(bounds.y, max_w_cap))
		var aspect := 0.88
		match anchor["surface_mode"]:
			"wall_base":
				aspect = rng.randf_range(0.58, 0.82)
			"wall_horiz":
				aspect = rng.randf_range(0.42, 0.62)
			"wall_vert":
				aspect = rng.randf_range(1.10, 1.45)
			"corner":
				aspect = rng.randf_range(1.05, 1.38)
			"plinth":
				aspect = rng.randf_range(0.58, 0.80)
			"floor":
				aspect = rng.randf_range(0.78, 1.12)

		var base_pos: Vector3 = anchor["pos"]
		var base_rot: Vector3 = anchor["rot_deg"]
		var p_rot := _constrained_rotation(base_rot, anchor["surface_mode"], rng)
		spawn_entry.call(anchor, primary_tier, base_pos, p_rot, pw, aspect, "")

		# Step 2: Multi-scale satellite hierarchy around primary growth center!
		# Creates dense core -> transition small -> sparse micro rhythm (Section 8.3 & 9)
		var sat_count := 0
		if primary_tier == MossDomainModel.TIER_LARGE:
			sat_count = rng.randi_range(3, 5)
		elif primary_tier == MossDomainModel.TIER_MEDIUM:
			sat_count = rng.randi_range(2, 4)
		elif primary_tier == MossDomainModel.TIER_SMALL:
			sat_count = rng.randi_range(1, 2)

		var tangent_u := Vector3(1, 0, 0)
		var tangent_v := Vector3(0, 1, 0)
		if anchor["surface_mode"] == "floor":
			tangent_u = Vector3(1, 0, 0)
			tangent_v = Vector3(0, 0, 1)
		elif absf(float(anchor["normal"].x)) > 0.5:
			tangent_u = Vector3(0, 0, 1)
			tangent_v = Vector3(0, 1, 0)

		for si in range(sat_count):
			var sat_tier := MossDomainModel.TIER_SMALL if (si == 0 and primary_tier != MossDomainModel.TIER_SMALL) else MossDomainModel.TIER_MICRO
			var sb: Vector2 = MossDomainModel.TIER_WIDTH_BOUNDS[sat_tier]
			var sw := rng.randf_range(sb.x, sb.y)
			var dist_u := rng.randf_range(-pw * 0.85, pw * 0.85)
			var dist_v := rng.randf_range(-pw * 0.45, pw * 0.65)
			# Wall base satellites drift strictly upward or sideways (never underground!)
			if anchor["surface_mode"] == "wall_base" or anchor["surface_mode"] == "plinth":
				dist_v = rng.randf_range(-0.08, pw * 0.62)
			var spos := base_pos + tangent_u * dist_u + tangent_v * dist_v
			if anchor["surface_mode"] != "floor":
				spos.y = maxf(spos.y, 0.14)
			var s_rot := _constrained_rotation(base_rot, anchor["surface_mode"], rng)
			var s_cat := MossDomainModel.CAT_MICRO if sat_tier == MossDomainModel.TIER_MICRO else ""
			var s_asp := rng.randf_range(0.65, 1.05) if sat_tier == MossDomainModel.TIER_MICRO else rng.randf_range(0.50, 0.95)
			spawn_entry.call(anchor, sat_tier, spos, s_rot, sw, s_asp, s_cat)

	# Step 3: Artist manual growth centers (Section 10)
	var manual_centers: Array = _preset.get("manual_growth_centers", [])
	for mc in manual_centers:
		var mpos: Vector3 = mc["pos"]
		var mtype: String = str(mc.get("anchor_type", MossDomainModel.ANCHOR_WATER_RUNOFF))
		var mtier: String = str(mc.get("tier", MossDomainModel.TIER_MEDIUM))
		var is_floor := mtype == MossDomainModel.ANCHOR_FLOOR_JOINT
		var synthetic_anchor := {
			"anchor_id": "manual_center",
			"anchor_type": mtype,
			"region": "floor_side_margins" if is_floor else "window_sill_runoff",
			"surface_mode": "floor" if is_floor else "wall_vert",
			"suitability": 0.92,
			"weight": 0.90,
		}
		var mb: Vector2 = MossDomainModel.TIER_WIDTH_BOUNDS.get(mtier, Vector2(0.7, 1.3))
		var mw := minf(rng.randf_range(mb.x, mb.y), max_w_cap)
		var mrot := Vector3(-90.0, rng.randf_range(-12.0, 12.0), 0.0) if is_floor else Vector3(0.0, 0.0, rng.randf_range(-3.0, 3.0))
		spawn_entry.call(synthetic_anchor, mtier, mpos, mrot, mw, 0.92, "")

	# Step 4: Exact actual opaque-area regional coverage metrics (Section 7)
	# Reference architectural effective surface areas (m^2) matching V7.1 cathedral geometry
	var region_surface_area_m2 := {
		"damp_wall_base": 24.0,       # Rear apse lower 1.2m damp band outside altar
		"dark_corner": 16.0,          # 4 deep shadowed inner recesses
		"pier_plinth": 28.0,          # 8 octagonal pier bases
		"rear_apse_overall": 145.0,   # Total rear apse masonry surface
		"window_sill_runoff": 22.0,   # Below flanking lancet sills
		"normal_wall": 120.0,         # Upper intact rear & bay masonry
		"floor_side_margins": 92.0,   # Outer side-aisle floor margins
		"pier_upper_shaft": 96.0,     # Upper shafts of 8 piers
		"combat_center": 148.0,       # Central active duel lane
		"altar_ornament": 44.0,       # Hero altar & protected religious reliefs
	}
	# Roll up rear apse sub-regions into rear_apse_overall cleanly
	var apse_total_moss := (
		float(reg_moss_area.get("damp_wall_base", 0.0))
		+ float(reg_moss_area.get("dark_corner", 0.0)) * 0.65
		+ float(reg_moss_area.get("window_sill_runoff", 0.0))
		+ float(reg_moss_area.get("rear_apse_overall", 0.0))
		+ float(reg_moss_area.get("normal_wall", 0.0)) * 0.50
	)
	var actual_coverage_pct := {}
	for rkey in region_surface_area_m2:
		var area_m2: float = float(region_surface_area_m2[rkey])
		var moss_m2: float = apse_total_moss if rkey == "rear_apse_overall" else float(reg_moss_area.get(rkey, 0.0))
		actual_coverage_pct[rkey] = snappedf((moss_m2 / maxf(area_m2, 1.0)) * 100.0, 0.01)

	var gen_ms := float(Time.get_ticks_usec() - t0_usec) / 1000.0
	var max_actual_w := 0.0
	var total_opaque_m2 := 0.0
	for c in _colonies:
		max_actual_w = maxf(max_actual_w, maxf(c["size"].x, c["size"].y))
		total_opaque_m2 += float(c["opaque_area_m2"])

	_stats = {
		"preset_id": _preset.get("preset_id", ""),
		"seed": int(_preset.get("seed", 0)),
		"anchor_count": _anchors.size(),
		"colony_count": _colonies.size(),
		"tier_counts": tier_counts,
		"category_counts": cat_counts,
		"max_single_decal_m": snappedf(max_actual_w, 0.001),
		"total_actual_moss_m2": snappedf(total_opaque_m2, 0.01),
		"regional_coverage_pct": actual_coverage_pct,
		"generation_time_ms": snappedf(gen_ms, 0.01),
	}
	return _stats


## Artist override APIs (Section 10): lock, delete, or regenerate a single colony deterministically.
func set_colony_locked(colony_id: String, locked: bool) -> bool:
	for c in _colonies:
		if c["id"] == colony_id:
			c["locked"] = locked
			return true
	return false


func delete_colony(colony_id: String) -> bool:
	for c in _colonies:
		if c["id"] == colony_id:
			if bool(c.get("locked", false)):
				return false
			c["deleted"] = true
			return true
	return false


func regenerate_single_colony(colony_id: String, override_seed: int) -> bool:
	for c in _colonies:
		if c["id"] == colony_id:
			if bool(c.get("locked", false)):
				return false
			var rng := RandomNumberGenerator.new()
			rng.seed = override_seed
			var assets: Array = MossDomainModel.CATEGORY_ASSETS.get(c["category"], [])
			if not assets.is_empty():
				c["asset_id"] = assets[rng.randi_range(0, assets.size() - 1)]
			var bounds: Vector2 = MossDomainModel.TIER_WIDTH_BOUNDS.get(c["tier"], Vector2(0.3, 0.8))
			var nw := clampf(rng.randf_range(bounds.x, bounds.y), 0.08, 2.0)
			c["size"] = Vector2(nw, nw * rng.randf_range(0.65, 1.05))
			c["deleted"] = false
			return true
	return false


func _load_moss_tex(asset_id: String) -> Texture2D:
	if _tex_cache.has(asset_id):
		return _tex_cache[asset_id]
	var res_path := MOSS_TEX_DIR + asset_id + "_native_rgba.png"
	var abs_path := ProjectSettings.globalize_path(res_path)
	if not FileAccess.file_exists(abs_path):
		# Preview fallback strictly to verified M1 velvet pixel-cluster assets while Batches 2-6 await quota
		var m1_ready := [
			"seam_moss_01_broken_horizontal",
			"micro_moss_03_weathered_spores",
			"micro_moss_02_mortar_pockets",
			"micro_moss_01_fissure_specks",
		]
		var pick_idx := absi(asset_id.hash()) % m1_ready.size()
		abs_path = ProjectSettings.globalize_path(MOSS_TEX_DIR + m1_ready[pick_idx] + "_native_rgba.png")
	if not FileAccess.file_exists(abs_path):
		return null
	var img := Image.load_from_file(abs_path)
	if img == null or img.is_empty():
		return null
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_tex_cache[asset_id] = tex
	return tex


## Instantiates strictly-separated Env_Moss_StoneColonies and Env_Ground_Vegetation nodes
## onto the target parent Node3D (never regenerates per frame!).
func build_scene_nodes(parent: Node3D, pure_albedo: bool = false, enable_fog: bool = false) -> Node3D:
	_moss_mats.clear()
	if _moss_shader == null:
		_moss_shader = load(MOSS_SHADER_PATH) as Shader

	var root := Node3D.new()
	root.name = "GateM1_ProceduralMossRoot"
	parent.add_child(root)

	var stone_moss_node := Node3D.new()
	stone_moss_node.name = "Env_Moss_StoneColonies"
	root.add_child(stone_moss_node)

	var ground_moss_node := Node3D.new()
	ground_moss_node.name = "Env_Ground_Vegetation"
	root.add_child(ground_moss_node)

	for c in _colonies:
		if bool(c.get("deleted", false)):
			continue
		var tex := _load_moss_tex(str(c["asset_id"]))
		if tex == null:
			continue
		var mi := MeshInstance3D.new()
		mi.name = str(c["id"]) + "_" + str(c["category"])
		var qm := QuadMesh.new()
		qm.size = c["size"]
		mi.mesh = qm
		mi.position = c["pos"]
		mi.rotation_degrees = c["rot_deg"]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

		var mat := ShaderMaterial.new()
		mat.shader = _moss_shader
		mat.set_shader_parameter("moss_rgba", tex)
		mat.set_shader_parameter("pure_albedo_mode", pure_albedo)
		mat.set_shader_parameter("flip_x", bool(c.get("flip_x", false)))
		mat.set_shader_parameter("moss_tint", c["tint"])
		mat.set_shader_parameter("albedo_gain", float(c.get("albedo_gain", 0.96)))
		mat.set_shader_parameter("alpha_scissor", 0.34)
		# Flush 7mm-9mm offset avoiding both Z-fighting and V6's floating 25mm gap!
		mat.set_shader_parameter("surface_offset_m", 0.006 if c["surface_mode"] == "floor" else 0.008)
		mat.set_shader_parameter("enable_aerial_fog", enable_fog)
		mi.material_override = mat
		_moss_mats.append(mat)

		if c["surface_mode"] == "floor":
			ground_moss_node.add_child(mi)
		else:
			stone_moss_node.add_child(mi)

	return root


func set_pure_albedo_mode(enabled: bool) -> void:
	for m in _moss_mats:
		if is_instance_valid(m):
			m.set_shader_parameter("pure_albedo_mode", enabled)


## Builds 3D editor/runtime debug visualization overlays (Section 10 & Deliverables 4 & 5):
## mode = "heatmap" (GrowthSuitability color field) or "anchors" (11 semantic anchor markers).
func build_debug_overlay(parent: Node3D, mode: String) -> Node3D:
	var dbg := Node3D.new()
	dbg.name = "GateM1_DebugOverlay_" + mode
	parent.add_child(dbg)

	var anchor_colors := {
		MossDomainModel.ANCHOR_WALL_BASE: Color(0.20, 0.85, 0.35),
		MossDomainModel.ANCHOR_MORTAR_JOINT: Color(0.55, 0.90, 0.25),
		MossDomainModel.ANCHOR_STONE_CRACK: Color(0.95, 0.82, 0.20),
		MossDomainModel.ANCHOR_INNER_CORNER: Color(0.15, 0.65, 0.95),
		MossDomainModel.ANCHOR_WINDOW_SILL: Color(0.25, 0.92, 0.88),
		MossDomainModel.ANCHOR_WATER_RUNOFF: Color(0.15, 0.45, 0.98),
		MossDomainModel.ANCHOR_PIER_PLINTH: Color(0.75, 0.42, 0.95),
		MossDomainModel.ANCHOR_FLOOR_JOINT: Color(0.95, 0.55, 0.20),
		MossDomainModel.ANCHOR_DAMAGED_STONE: Color(0.95, 0.40, 0.55),
		MossDomainModel.ANCHOR_PROTECTED_ORNAMENT: Color(0.96, 0.16, 0.16),
		MossDomainModel.ANCHOR_COMBAT_LANE: Color(0.96, 0.12, 0.42),
	}

	for a in _anchors:
		var mi := MeshInstance3D.new()
		var sm := StandardMaterial3D.new()
		sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		sm.cull_mode = BaseMaterial3D.CULL_DISABLED

		if mode == "heatmap":
			var s: float = float(a["suitability"])
			var w: float = float(a["weight"])
			var col: Color
			if bool(a["excluded"]):
				col = Color(0.85, 0.10, 0.15, 0.42)
			else:
				# Deep blue (low) -> teal -> olive-yellow -> bright lime-amber (high)
				col = Color.from_hsv(lerpf(0.62, 0.12, clampf(w * 1.25, 0.0, 1.0)), 0.85, 0.40 + 0.60 * s, 0.68)
			sm.albedo_color = col
			var qm := QuadMesh.new()
			qm.size = a["span"] * 1.15
			mi.mesh = qm
			mi.position = a["pos"] + a["normal"] * 0.04
			mi.rotation_degrees = a["rot_deg"]
		else:
			var col2: Color = anchor_colors.get(a["anchor_type"], Color.WHITE)
			col2.a = 0.85
			sm.albedo_color = col2
			var sph := SphereMesh.new()
			sph.radius = 0.34 if a["zone"] == MossDomainModel.ZONE_P3_PROTECTED else 0.24
			sph.height = sph.radius * 2.0
			mi.mesh = sph
			mi.position = a["pos"] + a["normal"] * 0.18
		mi.material_override = sm
		dbg.add_child(mi)

	return dbg
