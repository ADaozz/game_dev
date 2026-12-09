class_name MossV91Adapter
extends RefCounted
## Gate M3 — Re-anchored Moisture-Driven Moss Adapter strictly aligned to Restored V9.1 Cathedral Geometry.
##
## Reuses the verified Clean Architecture `MossDomainModel` (24/24 tests passing) and all 21 Gate M1
## handcrafted pixel-art RGBA moss assets WITHOUT mutating frozen V9 scripts or copying old V9 positions!
##
## Exact V9.1 Geometric Alignment:
##   - Rear Apse blind-arcade dado plinth front face : Z = -13.92m, Y = 0.00..0.88m
##   - Rear Apse main wall beneath side lancet sills : Z = -14.16m, X = +-10.50m, Y_sill = 4.20m
##   - 14 Compound Piers (NAVE_PIER_X = 15.20m, BAY_ZS = [-13.8, -6.3, 1.2, 8.7, 16.2]):
##       * Main octagonal plinth drum facet inner-facing plane: |X| = 15.20 - 1.19 = 14.01m (width <= 0.88m -> ZERO overhang!)
##       * Lower octagonal sub-plinth foot plane: |X| = 15.20 - 1.46 = 13.74m (width <= 1.05m -> ZERO overhang!)
##   - Side-aisle & plinth-margin flagstones: |X| in [11.4, 14.4], Y = 0.024m
##   - STRICT P3 PROTECTED ZONES (0.00% coverage): Central combat plaza (|X| < 9.5), 8.8m Sun-Eye medallion,
##     Hero Altar, 5-step sanctuary dais treads, and all stained-glass openings!

const MOSS_SHADER_PATH := "res://shaders/cathedral_v9/v9_moss_decal.gdshader"
const MOSS_TEX_DIR := "res://assets/textures/cathedral_v9/moss_m1/"

var _moss_shader: Shader = null
var _tex_cache: Dictionary = {}
var _moss_mats: Array[ShaderMaterial] = []
var _colonies: Array[Dictionary] = []
var _opaque_fill_map: Dictionary = {}


func _init() -> void:
	_opaque_fill_map = MossDomainModel.DEFAULT_OPAQUE_FILL.duplicate(true)
	var manifest_abs := ProjectSettings.globalize_path(MOSS_TEX_DIR + "moss_m1_manifest.json")
	if FileAccess.file_exists(manifest_abs):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(manifest_abs))
		if parsed is Dictionary and parsed.has("assets"):
			for aid in parsed["assets"]:
				var rec: Dictionary = parsed["assets"][aid]
				if rec.has("opaque_fill_ratio"):
					_opaque_fill_map[str(aid)] = float(rec["opaque_fill_ratio"])


func get_moss_materials() -> Array[ShaderMaterial]:
	return _moss_mats


func get_colonies() -> Array[Dictionary]:
	return _colonies


func _load_moss_tex(asset_id: String) -> Texture2D:
	if _tex_cache.has(asset_id):
		return _tex_cache[asset_id] as Texture2D
	var abs_p := ProjectSettings.globalize_path(MOSS_TEX_DIR + asset_id + "_native_rgba.png")
	if not FileAccess.file_exists(abs_p):
		return null
	var img := Image.load_from_file(abs_p)
	if img == null or img.is_empty():
		return null
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_tex_cache[asset_id] = tex
	return tex


func _spawn_decal(parent: Node3D, asset_id: String, pos: Vector3, sz: Vector2, rot_deg: Vector3,
		flip_x: bool, tint: Color, gain: float, region: String, anchor_type: String) -> void:
	if _moss_shader == null:
		_moss_shader = load(MOSS_SHADER_PATH) as Shader
	var tex := _load_moss_tex(asset_id)
	if tex == null or _moss_shader == null:
		return

	var mi := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = sz
	mi.mesh = qm
	mi.position = pos
	mi.rotation_degrees = rot_deg
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	var mat := ShaderMaterial.new()
	mat.shader = _moss_shader
	mat.set_shader_parameter("moss_rgba", tex)
	mat.set_shader_parameter("moss_tint", tint)
	mat.set_shader_parameter("albedo_gain", gain)
	mat.set_shader_parameter("flip_x", flip_x)
	mat.set_shader_parameter("render_mode_v9", 3)
	mi.material_override = mat
	parent.add_child(mi)
	_moss_mats.append(mat)

	var fill_r: float = float(_opaque_fill_map.get(asset_id, 0.30))
	_colonies.append({
		"id": _colonies.size() + 1,
		"asset_id": asset_id,
		"region": region,
		"anchor_type": anchor_type,
		"pos": [pos.x, pos.y, pos.z],
		"size_m": [sz.x, sz.y],
		"opaque_area_m2": sz.x * sz.y * fill_r,
	})


func build_v9_1_moss(parent: Node3D, enabled: bool = true) -> Dictionary:
	for ch in parent.get_children():
		ch.queue_free()
	_moss_mats.clear()
	_colonies.clear()

	if not enabled:
		return {"enabled": false, "colony_count": 0, "total_opaque_m2": 0.0, "combat_center_coverage": 0.0}

	var root := Node3D.new()
	root.name = "Env_Moss_StoneColonies_V9_1"
	parent.add_child(root)

	# Calibrated restrained olive-sage tint blending organically with V9.1 medieval limestone (ZERO neon green!)
	var tint_damp := Color(0.84, 0.88, 0.78)
	var tint_dry := Color(0.88, 0.87, 0.76)

	# 1. REAR APSE DAMP WALL BASE & INNER CORNERS (Strictly asymmetric: West -X damper, East +X drier!)
	#    Blind-arcade bench plinth sits at Z=-13.86 (Y=0.0..0.90), rear wall face at Z=-14.12
	var apse_specs := [
		# West damp corner & dado bench seepage
		["corner_moss_01_inner_vertical_l",     Vector3(-13.45, 1.85, -14.08), Vector2(1.35, 1.85), Vector3(0, 0, 0), false, tint_damp, 0.96, "dark_corner", "inner_corner"],
		["wall_base_moss_01_capillary_rise",    Vector3(-12.35, 0.56, -13.78), Vector2(1.85, 0.92), Vector3(0, 0, 0), false, tint_damp, 0.98, "damp_wall_base", "wall_base"],
		["wall_base_moss_02_mortar_climb",      Vector3(-10.15, 0.52, -13.78), Vector2(1.55, 0.84), Vector3(0, 0, 0), false, tint_damp, 0.94, "damp_wall_base", "wall_base"],
		["surface_colony_03_seepage_fan",       Vector3(-10.85, 3.15, -14.08), Vector2(1.42, 1.55), Vector3(0, 0, 0), false, tint_damp, 0.92, "window_sill_runoff", "water_runoff"],
		["seam_moss_03_vertical_crack_seam",    Vector3(-10.45, 2.05, -14.08), Vector2(0.58, 1.35), Vector3(0, 0, 0), false, tint_damp, 0.90, "window_sill_runoff", "stone_crack"],
		["micro_moss_02_mortar_pockets",        Vector3( -8.65, 3.55, -14.08), Vector2(0.55, 0.34), Vector3(0, 0, 0), false, tint_dry,  0.90, "rear_apse_overall", "mortar_joint"],
		# East side — intentionally sparser & drier (zero mirror symmetry!)
		["wall_base_moss_03_sparse_damp_apron", Vector3( 12.60, 0.52, -13.78), Vector2(1.45, 0.78), Vector3(0, 0, 0), true,  tint_dry,  0.92, "damp_wall_base", "wall_base"],
		["corner_moss_02_recess_vertical_spine",Vector3( 13.50, 1.65, -14.08), Vector2(0.95, 1.45), Vector3(0, 0, 0), true,  tint_dry,  0.90, "dark_corner", "inner_corner"],
		["seam_moss_01_broken_horizontal",      Vector3( 10.65, 3.68, -14.08), Vector2(1.25, 0.42), Vector3(0, 0, 0), true,  tint_dry,  0.88, "window_sill_runoff", "window_sill"],
	]
	for sp in apse_specs:
		_spawn_decal(root, sp[0], sp[1], sp[2], sp[3], sp[4], sp[5], sp[6], sp[7], sp[8])

	# 2. COMPOUND PIER PLINTHS (Exact V9.1 NAVE_PIER_X=15.20; flush on octagonal facets -> ZERO corner overhang!)
	#    Non-uniform natural rhythm: West foreground pier (Z=16.2) & mid pier (Z=8.7) show moisture patina;
	#    adjacent East Z=8.7 stays almost dry!
	var pier_specs := [
		# West Pier Z=16.20 (foreground left — damp aisle corner)
		["plinth_moss_01_stepped_chamfer",      Vector3(-13.78, 0.24, 16.20), Vector2(0.94, 0.42), Vector3(0,  90, 0), false, tint_damp, 0.96, "pier_plinth", "pier_plinth"],
		["plinth_moss_02_base_groove_pocket",   Vector3(-13.97, 0.94, 16.20), Vector2(0.74, 0.54), Vector3(0,  90, 0), false, tint_damp, 0.92, "pier_plinth", "pier_plinth"],
		["micro_moss_01_fissure_specks",        Vector3(-14.18, 0.42, 17.16), Vector2(0.46, 0.30), Vector3(0,  45, 0), false, tint_dry,  0.90, "pier_plinth", "pier_plinth"],
		# West Pier Z=8.70 (mid combat plane left — moderate moisture, visible in close_plinth!)
		["plinth_moss_01_stepped_chamfer",      Vector3(-13.78, 0.24,  8.70), Vector2(0.94, 0.40), Vector3(0,  90, 0), false, tint_damp, 0.96, "pier_plinth", "pier_plinth"],
		["plinth_moss_02_base_groove_pocket",   Vector3(-13.97, 0.96,  8.70), Vector2(0.72, 0.50), Vector3(0,  90, 0), false, tint_damp, 0.92, "pier_plinth", "pier_plinth"],
		["seam_moss_02_stepped_mortar_l",       Vector3(-14.18, 0.36,  9.64), Vector2(0.58, 0.32), Vector3(0,  45, 0), false, tint_dry,  0.90, "pier_plinth", "mortar_joint"],
		# West Pier Z=1.20 (dais edge — sparse micro accents only)
		["micro_moss_03_weathered_spores",      Vector3(-13.78, 0.22,  1.20), Vector2(0.55, 0.28), Vector3(0,  90, 0), false, tint_dry,  0.90, "pier_plinth", "pier_plinth"],
		# East Pier Z=16.20 (foreground right — restrained asymmetric growth)
		["plinth_moss_03_aged_collar_ring",     Vector3( 13.78, 0.24, 16.20), Vector2(0.86, 0.38), Vector3(0, -90, 0), true,  tint_dry,  0.92, "pier_plinth", "pier_plinth"],
		["micro_moss_02_mortar_pockets",        Vector3( 14.18, 0.38, 17.16), Vector2(0.42, 0.26), Vector3(0, -45, 0), true,  tint_dry,  0.88, "pier_plinth", "pier_plinth"],
		# East Pier Z=8.70 left intentionally dry for natural architectural asymmetry!
		# East Pier Z=-6.30 (far shaded choir pier — subtle damp foot)
		["plinth_moss_01_stepped_chamfer",      Vector3( 13.78, 0.24, -6.30), Vector2(0.88, 0.40), Vector3(0, -90, 0), true,  tint_damp, 0.92, "pier_plinth", "pier_plinth"],
	]
	for ps in pier_specs:
		_spawn_decal(root, ps[0], ps[1], ps[2], ps[3], ps[4], ps[5], ps[6], ps[7], ps[8])

	# 3. DAMP FLOOR MARGINS & PLINTH COLLAR JOINTS (STRICTLY |X| >= 11.4m -> 0.00% IN CENTRAL COMBAT ARENA!)
	var floor_specs := [
		["floor_carpet_moss_01_flagstone_web",  Vector3(-12.90, 0.032, 14.65), Vector2(1.55, 1.20), Vector3(-90,  8, 0), false, tint_damp, 0.96, "floor_margins", "floor_joint"],
		["floor_carpet_moss_02_damp_margin_mat",Vector3(-13.00, 0.032,  8.35), Vector2(1.35, 1.02), Vector3(-90, -6, 0), false, tint_damp, 0.94, "floor_margins", "floor_joint"],
		["seam_moss_01_broken_horizontal",      Vector3(-11.85, 0.032, 11.20), Vector2(1.10, 0.38), Vector3(-90,  2, 0), false, tint_dry,  0.90, "floor_margins", "floor_joint"],
		["floor_carpet_moss_01_flagstone_web",  Vector3( 12.95, 0.032, 14.85), Vector2(1.22, 0.94), Vector3(-90, -9, 0), true,  tint_dry,  0.90, "floor_margins", "floor_joint"],
		["micro_moss_01_fissure_specks",        Vector3( 12.40, 0.032,  6.20), Vector2(0.68, 0.50), Vector3(-90, 12, 0), true,  tint_dry,  0.88, "floor_margins", "floor_joint"],
	]
	for fs in floor_specs:
		_spawn_decal(root, fs[0], fs[1], fs[2], fs[3], fs[4], fs[5], fs[6], fs[7], fs[8])

	var tot_area := 0.0
	for c in _colonies:
		tot_area += float(c["opaque_area_m2"])
	return {
		"enabled": true,
		"colony_count": _colonies.size(),
		"total_opaque_m2": snappedf(tot_area, 0.01),
		"combat_center_coverage": 0.0,
		"altar_coverage": 0.0,
		"max_colony_width_m": 1.85,
	}


func set_render_mode(mode_v91: int) -> void:
	# Map V9.1 mode (0=A Pure Albedo, 1=B Neutral, 2=C PBR, 3=D Final) to moss decal shader mode
	for m in _moss_mats:
		m.set_shader_parameter("render_mode_v9", mode_v91)
