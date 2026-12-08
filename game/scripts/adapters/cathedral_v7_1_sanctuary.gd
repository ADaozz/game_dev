class_name CathedralV71Sanctuary
extends Node3D
## Cathedral HD-2D V7.1 — Final Art Polish Sanctuary Adapter (Clean Architecture Adapter Layer)
## Frozen layout, core stone masters, central Sun-Eye stained glass, altar silhouette & Armillary preserved!
## Implements all V7.1 P0 & P1 localized refinements:
##   - P0 #1: Low-luminance cool slate/ash-violet diamond-quarry leaded glass on side-aisle & ambulatory lancets
##   - P0 #2: Calmed central Sun-Eye floor medallion contrast + refined CAM B lifted combat framing
##   - P0 #3: Strict 3-class vegetation hierarchy (Env_Moss_StoneColonies / Env_Ivy_HangingVines / Env_Ground_Vegetation)
##            + new multi-block lower-mid rear apse stone-hugging moss colonies
##   - P1 #1..7: Fixed hollow Prie-Dieu cushion, desaturated/calmed antique oak, slimmed pier bonding bands,
##               Hero Altar recess dust & edge wear, calmed stair/altar warm light, crisp upper-right sun shaft,
##               localized rear apse arch sculptural grazing (ZERO global darkening/contrast crush!)
## Default renderer: Mode C (HD-2D + Diorama Grade); preserves Mode B (Artistic HD-2D Low-FX Baseline).

const TEX_V7 := "res://assets/textures/cathedral_v7/"
const TEX_V6 := "res://assets/textures/cathedral_v6/"
const TEX_V4 := "res://assets/textures/benchmark_v4/"
const TEX_V2 := "res://assets/textures/cathedral_v2/"
const MOD_V7_1 := "res://assets/models/cathedral_v7_1/"
const MOD_V7 := "res://assets/models/cathedral_v7/"
const MOD_V6 := "res://assets/models/cathedral_v6/"
const MOD_V4 := "res://assets/models/benchmark_v4/"

const BAY_ZS := [-13.80, -6.30, 1.20, 8.70, 16.20, 23.70, 31.20]
const NAVE_PIER_X := 15.20
const SUN_DIR := Vector3(-0.070, -0.520, 0.851)
const GLASS_PLANE_Z := -16.44
const COMBAT_PLANE_Z := 8.40

# Fixed CAM B Candidates (Locked ~14.9% Hero proportion; V7.1 gently lifts combat zone for full axis & jump readability!)
const CAM_B_V7_ORIG := {"pos": Vector3(0.0, 4.45, 30.2), "tgt": Vector3(0.0, 6.95, -3.5), "fov": 40.0}
const CAM_B_V7_1_FINAL := {"pos": Vector3(0.0, 4.35, 30.2), "tgt": Vector3(0.0, 5.65, -3.5), "fov": 40.0}
const CAM_BASELINE_V6 := {"pos": Vector3(0.0, 5.10, 35.6), "tgt": Vector3(0.0, 9.25, -6.0), "fov": 41.0}

var world_env: WorldEnvironment
var env: Environment
var cam_attr: CameraAttributesPractical

# Lighting rig
var _cool_fill_dir: DirectionalLight3D
var _clerestory_sun: SpotLight3D
var _triptych_spot: SpotLight3D
var _aisle_rim_l: SpotLight3D
var _aisle_rim_r: SpotLight3D
var _right_pier_rim: SpotLight3D
var _apse_sculpt_l: SpotLight3D
var _apse_sculpt_r: SpotLight3D
var _armillary_arcane_light: OmniLight3D
var _combat_clarity_fill: OmniLight3D
var _violet_bounce_l: OmniLight3D
var _violet_bounce_r: OmniLight3D

# Diegetic combat candle tracking (6 Hero vitals candles mapped cleanly to flanking altar/nave candelabras!)
var _candle_lights: Array[OmniLight3D] = []
var _candle_base_e: Array[float] = []
var _candle_flames: Array[MeshInstance3D] = []
var _candle_flame_mats: Array[ShaderMaterial] = []
var _candle_base_y: Array[float] = []
var _diegetic_flame_groups: Array[Array] = []  # 6 groups of flame quads representing 6 Hero vitals candles
var _lit_candles: int = 6

# Material registries
var _stone_mats: Array[ShaderMaterial] = []
var _metal_mats: Array[ShaderMaterial] = []
var _fabric_mats: Array[ShaderMaterial] = []
var _moss_mats: Array[ShaderMaterial] = []
var _foliage_mats: Array[ShaderMaterial] = []
var _glass_mats: Array[ShaderMaterial] = []
var _side_glass_mats: Array[ShaderMaterial] = []
var _beam_nodes: Array[Node3D] = []
var _beam_mats: Array[ShaderMaterial] = []
var _dust_mats: Array[ShaderMaterial] = []
var _dust_motes: Array[Dictionary] = []
var _orb_mat: ShaderMaterial
var _center_glass_mat: ShaderMaterial
var _mat_map := {}

# Animated Armillary pivots
var _arm_outer_ring: Node3D
var _arm_inner_ring: Node3D
var _arm_star_orb: Node3D

# Stained-glass floor sampling images (for accurate Hero lighting-zone bounce)
var _proj_img_l: Image
var _proj_img_c: Image
var _proj_img_r: Image

var render_mode: int = 2  # 2 = Mode C (Default), 1 = Mode B (Low-FX Art Baseline)
var _glass_damage_ratio: float = 0.0
var _glass_tremor: float = 0.0


func build_sanctuary() -> void:
	RenderingServer.set_default_clear_color(Color(0.05, 0.07, 0.12))
	_build_environment()
	_load_projection_images()
	_build_materials()
	_assemble_cathedral_architecture()
	_build_side_aisle_grisaille_windows()
	_build_exterior_twilight_world()
	_build_three_class_vegetation()
	_build_ecclesiastical_props_and_banners()
	_build_calibrated_beams_and_dust()
	_build_v7_1_lighting()
	set_render_mode(2)


func _load_tex(path: String) -> Texture2D:
	return load(path) as Texture2D


func _load_projection_images() -> void:
	for pair in [["l", "glass_left_proj.png"], ["c", "glass_center_proj.png"], ["r", "glass_right_proj.png"]]:
		var abs_p := ProjectSettings.globalize_path(TEX_V2 + str(pair[1]))
		var img := Image.new()
		if img.load(abs_p) == OK:
			match str(pair[0]):
				"l": _proj_img_l = img
				"c": _proj_img_c = img
				"r": _proj_img_r = img


func _build_environment() -> void:
	world_env = WorldEnvironment.new()
	env = Environment.new()

	var sky_mat := ProceduralSkyMaterial.new()
	# Deeper dusk-slate twilight sky (zero flat lavender glow peeking through distant openings!)
	sky_mat.sky_top_color = Color(0.06, 0.09, 0.18)
	sky_mat.sky_horizon_color = Color(0.16, 0.20, 0.30)
	sky_mat.sky_curve = 0.28
	sky_mat.ground_bottom_color = Color(0.07, 0.09, 0.15)
	sky_mat.ground_horizon_color = Color(0.14, 0.17, 0.26)
	sky_mat.ground_curve = 0.24
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env.background_mode = Environment.BG_SKY
	env.sky = sky

	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.32, 0.40, 0.56)
	env.ambient_light_energy = 0.19
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED

	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.04
	env.tonemap_white = 5.6

	env.ssao_enabled = true
	env.ssao_radius = 2.05
	env.ssao_intensity = 1.68
	env.ssao_power = 1.40
	env.ssao_detail = 0.76

	env.ssil_enabled = true
	env.ssil_radius = 5.0
	env.ssil_intensity = 0.40
	env.ssil_sharpness = 0.90
	env.ssil_normal_rejection = 0.85

	env.glow_enabled = true
	env.glow_normalized = true
	env.glow_intensity = 0.17
	env.glow_strength = 0.46
	env.glow_bloom = 0.028
	env.glow_hdr_threshold = 1.22
	env.glow_hdr_scale = 1.38
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT

	# P1 #6: Cleaner, lower-density volumetric fog so upper-right air stays crystal dark without milky haze!
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.00105
	env.volumetric_fog_albedo = Color(0.46, 0.52, 0.68)
	env.volumetric_fog_emission = Color(0.020, 0.025, 0.044)
	env.volumetric_fog_emission_energy = 0.09
	env.volumetric_fog_anisotropy = 0.76
	env.volumetric_fog_length = 80.0
	env.volumetric_fog_sky_affect = 0.08

	env.adjustment_enabled = true
	env.adjustment_brightness = 1.00
	env.adjustment_contrast = 1.05
	env.adjustment_saturation = 1.04

	# Non-combat Far Diorama DOF strictly beyond 55m (100% combat arena & central Sun-Eye glass stay razor sharp!)
	cam_attr = CameraAttributesPractical.new()
	cam_attr.dof_blur_far_enabled = true
	cam_attr.dof_blur_far_distance = 55.0
	cam_attr.dof_blur_far_transition = 28.0
	cam_attr.dof_blur_near_enabled = false
	cam_attr.dof_blur_amount = 0.018

	world_env.environment = env
	world_env.camera_attributes = cam_attr
	add_child(world_env)


func _make_stone(dir_p: String, prefix: String, sz: float, n_depth: float, gain: float, tint: Color,
				 r_min: float, r_max: float, spec: float, recv_proj: bool,
				 proj_str: float = 0.0, vault_dark: float = 0.24, apse_dim: float = 0.0,
				 sat_s: float = 1.0, c_comp: float = 0.0, dust: float = 0.0, wear: float = 0.0,
				 arch_sc: float = 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v7_1_stone.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex(dir_p + prefix + "_albedo.png"))
	m.set_shader_parameter("normal_tex", _load_tex(dir_p + prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex(dir_p + prefix + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _load_tex(dir_p + prefix + "_ao.png"))
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("pixel_sharpness", 0.88)
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("sat_scale", sat_s)
	m.set_shader_parameter("contrast_compress", c_comp)
	m.set_shader_parameter("recess_dust_strength", dust)
	m.set_shader_parameter("edge_wear_strength", wear)
	m.set_shader_parameter("arch_sculpt_boost", arch_sc)
	m.set_shader_parameter("normal_depth", n_depth)
	m.set_shader_parameter("rough_min", r_min)
	m.set_shader_parameter("rough_max", r_max)
	m.set_shader_parameter("ao_strength", 0.54)
	m.set_shader_parameter("specular_level", spec)
	m.set_shader_parameter("vault_darken_start", 20.5)
	m.set_shader_parameter("vault_darken_strength", vault_dark)
	m.set_shader_parameter("base_damp_strength", 0.22)
	m.set_shader_parameter("apse_backlight_dim", apse_dim)
	m.set_shader_parameter("receive_projection", recv_proj)
	m.set_shader_parameter("proj_strength", proj_str)
	m.set_shader_parameter("sun_dir", SUN_DIR.normalized())
	m.set_shader_parameter("glass_plane_z", GLASS_PLANE_Z)
	if recv_proj:
		m.set_shader_parameter("proj_left_tex", _load_tex(TEX_V2 + "glass_left_proj.png"))
		m.set_shader_parameter("proj_left_soft_tex", _load_tex(TEX_V2 + "glass_left_proj_soft.png"))
		m.set_shader_parameter("proj_center_tex", _load_tex(TEX_V2 + "glass_center_proj.png"))
		m.set_shader_parameter("proj_center_soft_tex", _load_tex(TEX_V2 + "glass_center_proj_soft.png"))
		m.set_shader_parameter("proj_right_tex", _load_tex(TEX_V2 + "glass_right_proj.png"))
		m.set_shader_parameter("proj_right_soft_tex", _load_tex(TEX_V2 + "glass_right_proj_soft.png"))
	m.set_shader_parameter("enable_aerial_fog", true)
	m.set_shader_parameter("violet_accent_strength", 0.52)
	_stone_mats.append(m)
	return m


func _make_metal(alb_path: String, v4_prefix: String, sz: float, uv_s: float = 1.0,
				 tint: Color = Color(0.95, 0.98, 0.84), gain: float = 1.04, env_fill: float = 0.14) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v7_metal.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex(alb_path))
	m.set_shader_parameter("normal_tex", _load_tex(TEX_V4 + v4_prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex(TEX_V4 + v4_prefix + "_roughness.png"))
	m.set_shader_parameter("metallic_tex", _load_tex(TEX_V4 + v4_prefix + "_metallic.png"))
	m.set_shader_parameter("oxidation_mask_tex", _load_tex(TEX_V4 + v4_prefix + "_oxidation_mask.png"))
	m.set_shader_parameter("ao_tex", _load_tex(TEX_V4 + v4_prefix + "_ao.png"))
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("uv_scale", uv_s)
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("antique_env_fill", env_fill)
	m.set_shader_parameter("enable_aerial_fog", true)
	_metal_mats.append(m)
	return m


func _make_fabric(prefix: String, sway_amp: float = 0.0, sway_phase: float = 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v6_fabric.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex(TEX_V4 + prefix + "_albedo.png"))
	var base_p := prefix if ResourceLoader.exists(TEX_V4 + prefix + "_normal.png") else "sacred_fabric"
	m.set_shader_parameter("normal_tex", _load_tex(TEX_V4 + base_p + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex(TEX_V4 + base_p + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _load_tex(TEX_V4 + base_p + "_ao.png"))
	m.set_shader_parameter("embroidery_mask_tex", _load_tex(TEX_V4 + prefix + "_embroidery_mask.png"))
	m.set_shader_parameter("use_embroidery_mask", true)
	m.set_shader_parameter("use_alpha_scissor", true)
	m.set_shader_parameter("sway_amp", sway_amp)
	m.set_shader_parameter("sway_phase", sway_phase)
	m.set_shader_parameter("enable_aerial_fog", true)
	_fabric_mats.append(m)
	return m


func _make_glass(tag: String, intensity: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_lab_glass.gdshader") as Shader
	m.set_shader_parameter("glass_albedo", _load_tex(TEX_V4 + "glass_" + tag + "_albedo.png"))
	m.set_shader_parameter("glass_mosaic", _load_tex(TEX_V4 + "glass_" + tag + "_mosaic.png"))
	m.set_shader_parameter("raw_unlit", false)
	m.set_shader_parameter("daylight_intensity", intensity)
	m.set_shader_parameter("sun_warmth", 0.24)
	m.set_shader_parameter("lead_darkness", 0.90)
	m.set_shader_parameter("saturation", 1.02)
	m.set_shader_parameter("jamb_vignette", 0.26)
	m.set_shader_parameter("sky_tint", Color(1.02, 0.98, 1.02))
	_glass_mats.append(m)
	return m


func _make_moss_mat(moss_id: String, gain: float = 1.00, tint: Color = Color(0.92, 0.98, 0.90)) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v6_moss_decal.gdshader") as Shader
	m.set_shader_parameter("moss_rgba", _load_tex(TEX_V6 + "v6_" + moss_id + "_rgba.png"))
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("moss_tint", tint)
	m.set_shader_parameter("enable_aerial_fog", true)
	_moss_mats.append(m)
	return m


func _build_materials() -> void:
	# 1. Frozen Core Wall Masters + P1 #7 Rear-Apse Sculpting Cavity Modeling
	_mat_map["Mat_Wall_Main"]        = _make_stone(TEX_V6, "v6_wall_main",         384.0, 0.36, 1.00, Color(0.99, 1.00, 1.00), 0.80, 0.95, 0.10, false, 0.0,  0.28, 0.12, 1.00, 0.00, 0.10, 0.00, 0.34)
	_mat_map["Mat_Wall_Weathered"]   = _make_stone(TEX_V6, "v6_wall_weathered",    384.0, 0.38, 0.98, Color(0.98, 0.99, 1.00), 0.82, 0.96, 0.09, false, 0.0,  0.28, 0.12, 1.00, 0.00, 0.12, 0.00, 0.20)

	# 2. Frozen V7 Independent Stone & Oak Masters + P1 #2/#4/#7 Targeted Surface Refinements!
	_mat_map["Mat_Column_Stone"]     = _make_stone(TEX_V7, "v7_column_limestone",  384.0, 0.30, 0.96, Color(0.98, 0.99, 1.00), 0.84, 0.96, 0.08, true,  0.48, 0.18, 0.10, 1.00, 0.00, 0.10, 0.08, 0.10)
	_mat_map["Mat_Carved_Stone"]     = _make_stone(TEX_V7, "v7_carved_limestone",  384.0, 0.38, 1.00, Color(1.00, 0.99, 0.98), 0.80, 0.94, 0.10, true,  2.20, 0.20, 0.06, 1.00, 0.00, 0.24, 0.16, 0.38)
	_mat_map["Mat_Step_Tread"]       = _make_stone(TEX_V7, "v7_worn_stair_stone",  384.0, 0.30, 0.94, Color(0.98, 0.98, 0.99), 0.74, 0.93, 0.14, true,  3.40, 0.0,  0.0,  0.96, 0.06, 0.14, 0.10, 0.00)
	_mat_map["Mat_Step_Riser"]       = _make_stone(TEX_V7, "v7_worn_stair_stone",  384.0, 0.32, 0.84, Color(0.95, 0.97, 0.99), 0.84, 0.96, 0.08, false, 0.0,  0.0,  0.0,  0.96, 0.06, 0.18, 0.00, 0.00)
	# P1 #4: Hero Altar gets subtle carved-recess dust & restrained edge wear + calmed glare!
	_mat_map["Mat_Hero_Altar_Stone"] = _make_stone(TEX_V7, "v7_hero_altar_stone",  384.0, 0.34, 0.96, Color(0.99, 0.98, 0.97), 0.78, 0.93, 0.12, true,  1.80, 0.0,  0.0,  0.95, 0.04, 0.36, 0.22, 0.18)
	# P1 #2: Antique Oak converges red-orange saturation (sat_scale=0.56) & calms harsh grain contrast (0.28)!
	_mat_map["Mat_Wood_Oak"]         = _make_stone(TEX_V7, "v7_antique_oak",       384.0, 0.26, 0.94, Color(0.84, 0.87, 0.90), 0.78, 0.92, 0.11, false, 0.0,  0.0,  0.0,  0.56, 0.28, 0.12, 0.06, 0.00)

	# 3. 6-Zone Cathedral Floor Suite + P0 #2 Calmed Sun-Eye Floor Medallion (so golden parry sparks pop!)
	_mat_map["Mat_Floor_Ceremonial"] = _make_stone(TEX_V6, "v6_floor_ceremonial",  384.0, 0.30, 0.96, Color(0.99, 0.99, 0.99), 0.74, 0.94, 0.13, true,  4.00, 0.0,  0.0)
	_mat_map["Mat_Floor_Slate"]      = _make_stone(TEX_V6, "v6_floor_slate",       384.0, 0.30, 0.95, Color(0.98, 0.99, 1.00), 0.76, 0.95, 0.13, true,  2.60, 0.0,  0.0)
	_mat_map["Mat_Floor_Combat"]     = _make_stone(TEX_V6, "v6_floor_combat_calm", 384.0, 0.24, 0.94, Color(0.97, 0.98, 1.00), 0.76, 0.94, 0.12, true,  4.20, 0.0,  0.0,  0.92, 0.14)
	_mat_map["Mat_Floor_Medallion"]  = _make_stone(TEX_V6, "v6_floor_medallion",   512.0, 0.26, 0.86, Color(0.94, 0.94, 0.97), 0.76, 0.95, 0.12, true,  3.50, 0.0,  0.0,  0.84, 0.36, 0.10, 0.00, 0.00)

	# 4. Antique Yellow-Brass & Olive-Verdigris Oxidized Bronze (Frozen V7 Metals)
	_mat_map["Mat_Antique_Gold"]     = _make_metal(TEX_V7 + "v7_antique_brass_albedo.png",   "antique_brass",   256.0, 1.0,  Color(0.95, 0.98, 0.84), 1.02, 0.13)
	_mat_map["Mat_Wrought_Iron"]     = _make_metal(TEX_V7 + "v7_antique_brass_albedo.png",   "antique_brass",   256.0, 0.25, Color(0.40, 0.44, 0.48), 0.82, 0.07)
	_mat_map["Mat_Armillary_Atlas"]  = _make_metal(TEX_V7 + "v7_armillary_atlas_albedo.png", "armillary_atlas", 512.0, 1.0,  Color(0.96, 0.99, 0.84), 1.10, 0.17)

	# 5. Frozen Jewel-Tone Sun-Eye Stained Glass Triptych
	_center_glass_mat = _make_glass("center", 1.56)
	_mat_map["Mat_Glass_Center"]     = _center_glass_mat
	_mat_map["Mat_Glass_Left"]       = _make_glass("left",   1.36)
	_mat_map["Mat_Glass_Right"]      = _make_glass("right",  1.36)

	# 6. Royal Ecclesiastical Purple Velvet Banners, Altar Runners & Dedicated Kneeler Velvet (P1 #1)
	_mat_map["Mat_Banner_Cloth"]     = _make_fabric("sacred_banner", 0.048, 0.0)
	_mat_map["Mat_Altar_Cloth"]      = _make_fabric("altar_cloth",   0.005, 0.6)
	var kneeler_v := StandardMaterial3D.new()
	kneeler_v.albedo_color = Color(0.24, 0.095, 0.30)
	kneeler_v.roughness = 0.88
	kneeler_v.metallic = 0.02
	_mat_map["Mat_Kneeler_Velvet"]   = kneeler_v

	# 7. Celestial Starfield Orb inside Armillary
	_orb_mat = ShaderMaterial.new()
	_orb_mat.shader = load("res://shaders/hd2d_lab_celestial_orb.gdshader") as Shader
	_orb_mat.set_shader_parameter("raw_unlit", false)
	_orb_mat.set_shader_parameter("pixel_grid", 36.0)
	_orb_mat.set_shader_parameter("nebula_intensity", 1.10)
	_orb_mat.set_shader_parameter("star_intensity", 1.65)
	_orb_mat.set_shader_parameter("rim_intensity", 0.54)
	_mat_map["Mat_Celestial_Orb"]    = _orb_mat

	var parch_m := StandardMaterial3D.new()
	parch_m.albedo_texture = _load_tex(TEX_V6 + "v6_parchment_albedo.png")
	parch_m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	parch_m.roughness = 0.88
	_mat_map["Mat_Parchment"] = parch_m

	var wax_m := StandardMaterial3D.new()
	wax_m.albedo_color = Color(0.76, 0.70, 0.56)
	wax_m.roughness = 0.76
	wax_m.emission_enabled = true
	wax_m.emission = Color(1.0, 0.68, 0.30)
	wax_m.emission_energy_multiplier = 0.10
	_mat_map["Mat_Wax_Candle"] = wax_m

	var ember_m := StandardMaterial3D.new()
	ember_m.albedo_color = Color(0.45, 0.16, 0.08)
	ember_m.roughness = 0.85
	ember_m.emission_enabled = true
	ember_m.emission = Color(1.0, 0.44, 0.12)
	ember_m.emission_energy_multiplier = 2.2
	_mat_map["Mat_Censer_Ember"] = ember_m

	var spire_m := ShaderMaterial.new()
	spire_m.shader = load("res://shaders/hd2d_distant_spire.gdshader") as Shader
	spire_m.set_shader_parameter("sun_dir", SUN_DIR.normalized())
	_mat_map["Mat_Distant_Spire"] = spire_m


func _apply_mat_overrides(node: Node, cast_shadows: bool = true, custom_map: Dictionary = {}) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mesh := mi.mesh
		if mesh != null:
			for si in range(mesh.get_surface_count()):
				var sm := mesh.surface_get_material(si)
				if sm != null:
					var nm := sm.resource_name
					if custom_map.has(nm):
						mi.set_surface_override_material(si, custom_map[nm] as Material)
					elif _mat_map.has(nm):
						mi.set_surface_override_material(si, _mat_map[nm] as Material)
	for ch in node.get_children():
		_apply_mat_overrides(ch, cast_shadows, custom_map)


func _spawn_glb(dir_p: String, glb_name: String, pos: Vector3 = Vector3.ZERO, rot_y_deg: float = 0.0,
				scl: Vector3 = Vector3.ONE, cast_shadows: bool = true, custom_map: Dictionary = {}) -> Node3D:
	var ps := load(dir_p + glb_name) as PackedScene
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees = Vector3(0.0, rot_y_deg, 0.0)
	inst.scale = scl
	add_child(inst)
	_apply_mat_overrides(inst, cast_shadows, custom_map)
	return inst


func _assemble_cathedral_architecture() -> void:
	# Frozen architectural layout — ZERO geometry rebuild! Only swaps in slimmed V7.1 piers (P1 #3)!
	_spawn_glb(MOD_V6, "v6_apse_and_arches.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "ApseAndArchesV7_1"
	_spawn_glb(MOD_V6, "v6_ribbed_vault.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "RibbedVaultV7_1"
	_spawn_glb(MOD_V6, "v6_distant_spires.glb", Vector3.ZERO, 0.0, Vector3.ONE, false).name = "DistantSpiresV7_1"
	_spawn_glb(MOD_V6, "v6_floor_and_dais.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "FloorAndDaisV7_1"

	var piers_root := Node3D.new()
	piers_root.name = "CompoundPiersV7_1"
	add_child(piers_root)
	for sx in [-1.0, 1.0]:
		for bz in BAY_ZS:
			var p := _spawn_glb(MOD_V7_1, "v7_1_clustered_pier.glb", Vector3(sx * NAVE_PIER_X, 0.0, bz), 0.0, Vector3.ONE, true)
			p.reparent(piers_root)

	# Frozen V7 Hero Altar & Armillary Sphere
	_spawn_glb(MOD_V7, "v7_hero_altar.glb", Vector3(0.0, 1.00, -2.20), 0.0, Vector3.ONE, true).name = "HeroAltarV7_1"
	var arm := _spawn_glb(MOD_V6, "v6_armillary_animated.glb", Vector3(0.0, 2.97, -2.20), 0.0, Vector3.ONE, true)
	arm.name = "HeroArmillaryV7_1"
	_arm_outer_ring = arm.find_child("Armillary_OuterRing", true, false) as Node3D
	_arm_inner_ring = arm.find_child("Armillary_InnerRing", true, false) as Node3D
	_arm_star_orb = arm.find_child("Armillary_StarOrb", true, false) as Node3D


func _build_side_aisle_grisaille_windows() -> void:
	# P0 #1: Secondary Low-Luminance Leaded Grisaille Glass filling EVERY side-aisle & back-ambulatory lancet!
	# Completely eliminates flat pale-lavender sky gaps visible through left/right colonnades in CAM B!
	var glass_root := Node3D.new()
	glass_root.name = "SecondarySideGrisailleWindowsV7_1"
	add_child(glass_root)
	var sh := load("res://shaders/hd2d_v7_1_side_glass.gdshader") as Shader

	var seed_i := 0.0
	# 1. Back Ambulatory Lancet Bays (Godot Z = -25.44, X = +/-19.6, +/-27.4, +/-34.8)
	for sx in [-1.0, 1.0]:
		for pair in [[19.60, 7.60], [27.40, 7.60], [34.80, 7.00]]:
			seed_i += 1.37
			var mi := MeshInstance3D.new()
			var qm := QuadMesh.new()
			qm.size = Vector2(float(pair[1]), 21.8)
			mi.mesh = qm
			mi.position = Vector3(sx * float(pair[0]), 11.4, -25.46)
			var mat := ShaderMaterial.new()
			mat.shader = sh
			mat.set_shader_parameter("glass_world_size", qm.size)
			mat.set_shader_parameter("brightness", 0.28)
			mat.set_shader_parameter("seed_offset", seed_i)
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			glass_root.add_child(mi)
			_side_glass_mats.append(mat)

		# 2. Outer Side-Aisle Lancet Bays along X = +/-34.85 (between every BAY_Z pair!)
		for bi in range(BAY_ZS.size() - 1):
			seed_i += 1.91
			var zm: float = 0.5 * (float(BAY_ZS[bi]) + float(BAY_ZS[bi + 1]))
			var blen: float = absf(float(BAY_ZS[bi + 1]) - float(BAY_ZS[bi]))
			var mi := MeshInstance3D.new()
			var qm := QuadMesh.new()
			qm.size = Vector2(blen - 0.15, 21.8)
			mi.mesh = qm
			mi.position = Vector3(sx * 34.88, 11.4, zm)
			mi.rotation_degrees.y = -90.0 if sx > 0.0 else 90.0
			var mat := ShaderMaterial.new()
			mat.shader = sh
			mat.set_shader_parameter("glass_world_size", qm.size)
			mat.set_shader_parameter("brightness", 0.25)
			mat.set_shader_parameter("seed_offset", seed_i)
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			glass_root.add_child(mi)
			_side_glass_mats.append(mat)


func _build_exterior_twilight_world() -> void:
	var sky_tex := _load_tex(TEX_V2 + "exterior_sky_px.png")
	var bg_defs := [
		[Vector3(-34.0, 12.8, -56.0), Vector2(68.0, 42.0),   0.0, false],
		[Vector3( 34.0, 12.8, -56.0), Vector2(68.0, 42.0),   0.0, true],
		[Vector3(-60.0, 12.8,  -4.0), Vector2(108.0, 42.0), 90.0, false],
		[Vector3( 60.0, 12.8,  -4.0), Vector2(108.0, 42.0), -90.0, true],
	]
	for d in bg_defs:
		var mi := MeshInstance3D.new()
		var qm := QuadMesh.new()
		qm.size = d[1]
		mi.mesh = qm
		mi.position = d[0]
		mi.rotation_degrees.y = d[2]
		if d[3]:
			mi.scale.x = -1.0
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var sm := StandardMaterial3D.new()
		sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.cull_mode = BaseMaterial3D.CULL_DISABLED
		sm.albedo_texture = sky_tex
		sm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		sm.albedo_color = Color(0.30, 0.36, 0.50)
		mi.material_override = sm
		add_child(mi)


func _spawn_moss_patch(parent_node: Node3D, moss_id: String, pos: Vector3, sz: Vector2, rot_deg: Vector3,
					   flip_x: bool = false, gain: float = 1.00, tint: Color = Color(0.90, 0.96, 0.88)) -> void:
	var mi := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = sz
	mi.mesh = qm
	mi.position = pos
	mi.rotation_degrees = rot_deg
	var mat := _make_moss_mat(moss_id, gain, tint)
	mat.set_shader_parameter("flip_x", flip_x)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent_node.add_child(mi)


func _make_tapered_vine_mesh(w: float, h: float, bow_z: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nu := 5
	var nv := 8
	for iv in range(nv):
		for iu in range(nu):
			for q in [[iu, iv], [iu + 1, iv], [iu + 1, iv + 1], [iu, iv], [iu + 1, iv + 1], [iu, iv + 1]]:
				var u := float(q[0]) / float(nu)
				var v := float(q[1]) / float(nv)
				var width_prof := 0.72 + 0.34 * sin(v * PI) - 0.14 * v * v
				var x := (u - 0.5) * w * width_prof + sin(v * PI * 1.6) * w * 0.06
				var y := (0.5 - v) * h
				var z := sin(u * PI) * bow_z * (0.4 + 0.6 * v) + sin(v * PI * 1.4) * bow_z * 0.35
				st.set_uv(Vector2(u, v))
				st.add_vertex(Vector3(x, y, z))
	st.generate_normals()
	return st.commit()


func _build_three_class_vegetation() -> void:
	# ==========================================================================
	# P0 #3: STRICT 3-CLASS VEGETATION TAXONOMY (Moss / Ivy / Ground Vegetation)
	# ==========================================================================

	# CLASS 1: Env_Moss_StoneColonies — Tight velvety stone-hugging moss colonies ONLY!
	# Includes NEW large cohesive multi-block colonies on the lower-mid rear apse wall (spanning 3-5 stone courses!)
	var moss_root := Node3D.new()
	moss_root.name = "Env_Moss_StoneColonies"
	add_child(moss_root)

	var vel_tint := Color(0.84, 0.92, 0.82)  # Deep velvety olive-moss adhering tightly to cool limestone
	# NEW V7.1 Multi-Block Lower-Mid Rear Apse Stone-Hugging Colonies (organic silhouettes, ZERO hanging vine look!)
	_spawn_moss_patch(moss_root, "moss_01_clump_large",     Vector3(-7.45, 5.15, -14.12), Vector2(3.15, 2.75), Vector3(0, 0, 0), false, 0.96, vel_tint)
	_spawn_moss_patch(moss_root, "moss_02_clump_medium",    Vector3( 7.25, 4.95, -14.12), Vector2(2.85, 2.30), Vector3(0, 0, 0), true,  0.94, vel_tint)
	_spawn_moss_patch(moss_root, "moss_01_clump_large",     Vector3(-13.65, 5.85, -14.08), Vector2(3.45, 3.20), Vector3(0, 0, 0), false, 0.94, vel_tint)
	_spawn_moss_patch(moss_root, "moss_02_clump_medium",    Vector3( 13.30, 5.65, -14.08), Vector2(3.10, 2.55), Vector3(0, 0, 0), true,  0.94, vel_tint)

	# Window-sill moisture colonies & dado-seam stone moss on rear apse
	_spawn_moss_patch(moss_root, "moss_07_vertical_sill",   Vector3(-11.40, 2.55, -13.92), Vector2(3.05, 4.35), Vector3(0, 0, 0), false, 0.98, vel_tint)
	_spawn_moss_patch(moss_root, "moss_08_vertical_corner", Vector3(  8.85, 2.75, -13.92), Vector2(2.60, 4.20), Vector3(0, 0, 0), true,  0.96, vel_tint)
	_spawn_moss_patch(moss_root, "moss_07_vertical_sill",   Vector3( -3.65, 2.45, -13.92), Vector2(2.50, 3.70), Vector3(0, 0, 0), false, 0.96, vel_tint)
	_spawn_moss_patch(moss_root, "moss_05_seam_horiz",      Vector3(  3.55, 3.55, -13.88), Vector2(3.35, 1.15), Vector3(0, 0, 0), true,  0.96, vel_tint)
	_spawn_moss_patch(moss_root, "moss_05_seam_horiz",      Vector3( -8.10, 3.60, -13.88), Vector2(3.45, 1.20), Vector3(0, 0, 0), false, 0.96, vel_tint)
	_spawn_moss_patch(moss_root, "moss_03_wall_base",       Vector3(-13.10, 1.05, -13.86), Vector2(4.40, 2.25), Vector3(0, 0, 0), false, 0.98, vel_tint)
	_spawn_moss_patch(moss_root, "moss_03_wall_base",       Vector3( 12.60, 1.02, -13.86), Vector2(4.10, 2.10), Vector3(0, 0, 0), true,  0.96, vel_tint)

	# Tight pier-plinth & lower-shaft velvety stone moss (pressed flush to limestone facets!)
	var pier_moss := [
		["moss_03_wall_base",    Vector3(-14.24, 0.56, 17.02), Vector2(2.35, 1.15), Vector3(0,  45, 0), false, 1.00],
		["moss_03_wall_base",    Vector3(-14.08, 0.52, 16.20), Vector2(2.65, 1.12), Vector3(0,  90, 0), false, 0.98],
		["moss_05_seam_horiz",   Vector3(-14.26, 1.52, 17.00), Vector2(1.95, 0.62), Vector3(0,  45, 0), false, 0.96],
		["moss_03_wall_base",    Vector3( 14.24, 0.54, 17.02), Vector2(2.25, 1.12), Vector3(0, -45, 0), true,  1.00],
		["moss_03_wall_base",    Vector3( 14.08, 0.50, 16.20), Vector2(2.55, 1.10), Vector3(0, -90, 0), true,  0.98],
		["moss_03_wall_base",    Vector3(-14.08, 0.58,  8.70), Vector2(2.85, 1.22), Vector3(0,  90, 0), false, 0.98],
		["moss_05_seam_horiz",   Vector3(-14.26, 1.56,  9.48), Vector2(2.05, 0.68), Vector3(0,  45, 0), false, 0.96],
		["moss_03_wall_base",    Vector3( 14.24, 0.58,  9.48), Vector2(2.45, 1.18), Vector3(0, -45, 0), true,  0.98],
		["moss_03_wall_base",    Vector3( 14.08, 0.56,  8.70), Vector2(2.75, 1.18), Vector3(0, -90, 0), true,  0.96],
		["moss_03_wall_base",    Vector3(-14.08, 0.58,  1.20), Vector2(2.75, 1.20), Vector3(0,  90, 0), true,  0.96],
		["moss_03_wall_base",    Vector3( 14.24, 0.58,  2.02), Vector2(2.35, 1.15), Vector3(0, -45, 0), false, 0.96],
		["moss_08_vertical_corner", Vector3(-14.28, 4.10, -6.30), Vector2(1.85, 3.85), Vector3(0, 90, 0), false, 0.94],
		["moss_08_vertical_corner", Vector3( 14.28, 3.60, -6.30), Vector2(1.70, 3.40), Vector3(0, -90, 0), true, 0.94],
	]
	for pm in pier_moss:
		_spawn_moss_patch(moss_root, pm[0], pm[1], pm[2], pm[3], pm[4], pm[5], vel_tint)

	# CLASS 2: Env_Ivy_HangingVines — Distinct upper hanging ivy drapes (strictly separated from stone moss!)
	var ivy_root := Node3D.new()
	ivy_root.name = "Env_Ivy_HangingVines"
	add_child(ivy_root)
	var ivy_specs := [
		[Vector3(-14.25, 16.4,  8.35), Vector2(3.1, 7.6), "ivy_px_a.png",  16.0, 0.3, false],
		[Vector3(-14.00, 17.6,  0.85), Vector2(3.5, 9.0), "ivy_px_b.png",  12.0, 1.7, false],
		[Vector3(-14.45, 18.4, -6.55), Vector2(2.6, 6.6), "ivy_px_a.png",   9.0, 2.5, true],
		[Vector3( 14.20, 16.8,  8.15), Vector2(2.9, 7.0), "ivy_px_b.png", -19.0, 2.8, true],
		[Vector3( 13.95, 16.8,  0.60), Vector2(3.6, 9.2), "ivy_px_a.png", -14.0, 4.1, false],
		[Vector3( 14.35, 18.0, -6.70), Vector2(2.7, 7.0), "ivy_px_b.png", -11.0, 5.2, true],
	]
	var sh := load("res://shaders/hd2d_v7_foliage.gdshader") as Shader
	for iv in ivy_specs:
		var sz: Vector2 = iv[1]
		var mat := ShaderMaterial.new()
		mat.shader = sh
		mat.set_shader_parameter("albedo_tex", _load_tex(TEX_V4 + str(iv[2])))
		mat.set_shader_parameter("tint", Color(0.80, 0.89, 0.74))
		mat.set_shader_parameter("flip_x", iv[5])
		mat.set_shader_parameter("sway_amp", 0.052)
		mat.set_shader_parameter("sway_speed", 0.78)
		mat.set_shader_parameter("sway_phase", float(iv[4]))
		mat.set_shader_parameter("enable_aerial_fog", true)
		_foliage_mats.append(mat)
		for layer in [[0.0, 0.0, 1.0], [28.0, -0.34, 0.78]]:
			var mi := MeshInstance3D.new()
			mi.mesh = _make_tapered_vine_mesh(sz.x * float(layer[2]), sz.y * float(layer[2]), 0.36)
			mi.position = iv[0] + Vector3(0.0, 0.0, float(layer[1]))
			mi.rotation_degrees.y = float(iv[3]) + float(layer[0])
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			ivy_root.add_child(mi)

	# CLASS 3: Env_Ground_Vegetation — Low damp horizontal joint moss carpets & floor-margin growth!
	var ground_root := Node3D.new()
	ground_root.name = "Env_Ground_Vegetation"
	add_child(ground_root)
	var gr_tint := Color(0.88, 0.94, 0.84)
	var floor_veg := [
		["moss_05_seam_horiz",   Vector3( -9.10, 0.024,  1.96), Vector2(4.20, 1.42), Vector3(-90,   4, 0), false, 0.96],
		["moss_06_seam_corner",  Vector3(  8.85, 0.024,  2.18), Vector2(2.95, 2.65), Vector3(-90, -10, 0), true,  0.96],
		["moss_02_clump_medium", Vector3( -7.35, 0.424,  0.60), Vector2(2.55, 2.05), Vector3(-90,  16, 0), false, 0.94],
		["moss_05_seam_horiz",   Vector3(  6.70, 0.624, -0.04), Vector2(3.25, 1.12), Vector3(-90,  -6, 0), true,  0.94],
		["moss_03_wall_base",    Vector3(-10.70, 0.46,  15.26), Vector2(4.10, 1.12), Vector3(  0,   4, 0), false, 0.98],
		["moss_02_clump_medium", Vector3( -8.10, 0.024, 15.10), Vector2(3.10, 2.45), Vector3(-90,  14, 0), false, 0.96],
		["moss_03_wall_base",    Vector3( 11.20, 0.44,  15.26), Vector2(4.00, 1.10), Vector3(  0,  -4, 0), true,  0.96],
		["moss_06_seam_corner",  Vector3(  8.50, 0.024, 14.95), Vector2(2.95, 2.60), Vector3(-90, -22, 0), false, 0.96],
		["moss_01_clump_large",  Vector3(-13.45, 0.024, 10.60), Vector2(3.60, 3.25), Vector3(-90,  22, 0), false, 0.96],
		["moss_02_clump_medium", Vector3( 13.35, 0.024,  7.10), Vector2(3.15, 2.60), Vector3(-90, -16, 0), true,  0.96],
		["moss_01_clump_large",  Vector3(-13.20, 0.024, 16.40), Vector2(3.40, 2.95), Vector3(-90,  12, 0), true,  0.98],
		["moss_01_clump_large",  Vector3( 13.20, 0.024, 16.40), Vector2(3.30, 2.85), Vector3(-90, -14, 0), false, 0.98],
	]
	for fv in floor_veg:
		_spawn_moss_patch(ground_root, fv[0], fv[1], fv[2], fv[3], fv[4], fv[5], gr_tint)


func _spawn_flame_quad(pos: Vector3, sz: Vector2, idx: int, inten: float = 2.05) -> MeshInstance3D:
	var glow_sh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader
	var fm := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = sz
	fm.mesh = qm
	fm.position = pos
	var fmat := ShaderMaterial.new()
	fmat.shader = glow_sh
	fmat.set_shader_parameter("mode", 0)
	fmat.set_shader_parameter("core_color", Color(1.0, 0.96, 0.80))
	fmat.set_shader_parameter("halo_color", Color(1.0, 0.60, 0.20))
	fmat.set_shader_parameter("intensity", inten)
	fmat.set_shader_parameter("phase", float(idx) * 1.43)
	fm.material_override = fmat
	fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(fm)
	_candle_flames.append(fm)
	_candle_flame_mats.append(fmat)
	_candle_base_y.append(pos.y)
	return fm


func _build_ecclesiastical_props_and_banners() -> void:
	# 1. Four Gothic Candelabras — P1 #5 CALMED WARM STAIR/ALTAR SPILL!
	#    Energy toned from 28/21 -> 18.5/13.5 with warmer antique gold & tighter pool radius so steps keep crisp detail!
	var cand_specs := [
		[Vector3(-9.60, 0.00,  0.40), 1.46, 18.5, 13.5],
		[Vector3( 9.60, 0.00,  0.40), 1.46, 18.5, 13.5],
		[Vector3(-4.95, 1.00, -2.05), 1.04, 13.5, 10.2],
		[Vector3( 4.95, 1.00, -2.05), 1.04, 13.5, 10.2],
	]
	var flame_arm_x := [0.0, -0.36, 0.36, -0.68, 0.68]
	var flame_arm_y := [3.14, 2.91, 2.89, 2.72, 2.70]
	var f_idx := 0
	var c_flames_by_rack: Array[Array] = []
	for cs in cand_specs:
		var pos: Vector3 = cs[0]
		var sc: float = cs[1]
		_spawn_glb(MOD_V6, "v6_prop_candelabra.glb", pos, 0.0, Vector3.ONE * sc, true).name = "CandelabraV7_1"
		var rack_flames: Array[MeshInstance3D] = []
		for k in range(5):
			var fq := _spawn_flame_quad(pos + Vector3(flame_arm_x[k] * sc, flame_arm_y[k] * sc, 0.0), Vector2(0.46 * sc, 0.58 * sc), f_idx, 2.05)
			rack_flames.append(fq)
			f_idx += 1
		c_flames_by_rack.append(rack_flames)
		var ol := OmniLight3D.new()
		ol.position = pos + Vector3(0.0, 3.05 * sc, 0.72)
		ol.light_color = Color(1.0, 0.72, 0.34)
		ol.light_energy = cs[2]
		ol.omni_range = cs[3]
		ol.omni_attenuation = 1.88
		ol.light_volumetric_fog_energy = 0.42
		add_child(ol)
		_candle_lights.append(ol)
		_candle_base_e.append(cs[2])

	# Map 6 diegetic Hero-vital candles left-to-right across flanking racks for real combat HP feedback!
	_diegetic_flame_groups = [
		[c_flames_by_rack[0][3], c_flames_by_rack[0][1]],
		[c_flames_by_rack[0][0], c_flames_by_rack[0][2], c_flames_by_rack[0][4]],
		c_flames_by_rack[2],
		c_flames_by_rack[3],
		[c_flames_by_rack[1][3], c_flames_by_rack[1][1]],
		[c_flames_by_rack[1][0], c_flames_by_rack[1][2], c_flames_by_rack[1][4]],
	]

	# 2. Pierced Antique-Bronze Incense Censers flanking dais steps (calmed warm glow)
	for cx in [-6.80, 6.80]:
		var cpos := Vector3(cx, 1.00, -0.95)
		_spawn_glb(MOD_V6, "v6_prop_censer.glb", cpos, 15.0 if cx < 0 else -15.0, Vector3.ONE * 1.15, true).name = "IncenseCenserV7_1"
		var cl := OmniLight3D.new()
		cl.position = cpos + Vector3(0.0, 1.45, 0.25)
		cl.light_color = Color(1.0, 0.58, 0.22)
		cl.light_energy = 6.2
		cl.omni_range = 6.4
		cl.omni_attenuation = 1.90
		cl.light_volumetric_fog_energy = 0.24
		add_child(cl)
		_candle_lights.append(cl)
		_candle_base_e.append(6.2)

	# 3. Gothic Flying-Buttress Oak Lectern & Illuminated Tomes
	_spawn_glb(MOD_V7, "v7_prop_lectern_tomes.glb", Vector3(-11.80, 0.0, 3.60), 28.0, Vector3.ONE * 1.18, true).name = "ScriptureLecternV7_1"

	# 4. P1 #1 FIXED Hollow-Carved Gothic Oak Prie-Dieu Kneelers (ZERO cushion/rail penetration!)
	_spawn_glb(MOD_V7_1, "v7_1_prop_prie_dieu.glb", Vector3(-12.70, 0.0, 10.60),  44.0, Vector3.ONE * 1.15, true).name = "PrieDieuLeftV7_1"
	_spawn_glb(MOD_V7_1, "v7_1_prop_prie_dieu.glb", Vector3( 12.70, 0.0, 10.60), -44.0, Vector3.ONE * 1.15, true).name = "PrieDieuRightV7_1"

	# 5. Wax Candle Clusters
	var c_clusters := [
		[Vector3(-3.35, 1.00, -1.25),  12.0, 1.20, true],
		[Vector3( 3.55, 1.00, -1.15), -24.0, 1.15, true],
		[Vector3(-7.95, 0.20,  1.35),  38.0, 1.10, false],
		[Vector3( 8.20, 0.00,  2.05), -42.0, 1.15, true],
		[Vector3(-12.90, 0.00, 15.20), 18.0, 1.25, false],
	]
	for cc in c_clusters:
		_spawn_glb(MOD_V6, "v6_prop_candle_cluster.glb", cc[0], cc[1], Vector3.ONE * cc[2], true).name = "CandleClusterV7_1"
		if cc[3]:
			_spawn_flame_quad(cc[0] + Vector3(0.0, 0.50 * cc[2], 0.0), Vector2(0.24, 0.30), f_idx, 1.80)
			f_idx += 1
			_spawn_flame_quad(cc[0] + Vector3(0.16 * cc[2], 0.40 * cc[2], 0.05), Vector2(0.20, 0.26), f_idx, 1.65)
			f_idx += 1

	# 6. Chipped Sun-Eye Stone Relief Stele
	_spawn_glb(MOD_V6, "v6_prop_broken_relief.glb", Vector3(12.25, 0.0, 4.10), -34.0, Vector3.ONE * 1.18, true).name = "BrokenReliefV7_1"

	# 7. Four Embroidered Deep-Purple Sanctuary Banners
	var ban_specs := [
		[Vector3(-5.90, 15.80, -12.95),   0.0, 1.05, 0.2],
		[Vector3( 5.90, 15.80, -12.95),   0.0, 1.05, 1.9],
		[Vector3(-13.85, 16.50,  1.20),  20.0, 1.18, 3.1],
		[Vector3( 13.85, 16.50,  1.20), -20.0, 1.18, 4.6],
	]
	for bs in ban_specs:
		var bm := _make_fabric("sacred_banner", 0.048, float(bs[3]))
		_spawn_glb(MOD_V4, "v4_sacred_banner.glb", bs[0], float(bs[1]), Vector3.ONE * float(bs[2]), true, {"Mat_Banner_Cloth": bm}).name = "SacredBannerV7_1"


func _spawn_atmo_sheet(pos: Vector3, sz: Vector2, rot_deg: Vector3, col: Color, inten: float,
					   r_var: float, radial: bool, soft_d: float = 8.0) -> void:
	var sh := load("res://shaders/hd2d_sun_beam_v2.gdshader") as Shader
	var mi := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = sz
	mi.mesh = qm
	mi.position = pos
	mi.rotation_degrees = rot_deg
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("beam_color", col)
	m.set_shader_parameter("intensity", inten)
	m.set_shader_parameter("ray_variation", r_var)
	m.set_shader_parameter("soft_depth_m", soft_d)
	m.set_shader_parameter("radial_mode", radial)
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	_beam_mats.append(m)
	_beam_nodes.append(mi)


func _build_calibrated_beams_and_dust() -> void:
	# P1 #6: Narrower, crisper right-nave golden sun shaft — ZERO broad milky air washout!
	_spawn_atmo_sheet(Vector3(11.1, 14.6, 2.8), Vector2(6.2, 29.0), Vector3(8.0, -10.0, -34.0), Color(1.00, 0.86, 0.60), 0.094, 0.56, false, 8.5)
	_spawn_atmo_sheet(Vector3(10.6, 14.9, 2.5), Vector2(3.1, 25.0), Vector3(8.0, -10.0, -34.0), Color(1.00, 0.92, 0.74), 0.056, 0.62, false, 8.5)

	# Delicate localized stained-glass air halo strictly beneath side lancets
	_spawn_atmo_sheet(Vector3(-10.5, 10.2, -10.8), Vector2(6.2, 10.5), Vector3(-14.0, 0.0, -3.5), Color(0.56, 0.60, 0.94), 0.022, 0.18, true, 8.0)
	_spawn_atmo_sheet(Vector3( 10.5, 10.2, -10.8), Vector2(6.2, 10.5), Vector3(-14.0, 0.0, -3.5), Color(0.66, 0.52, 0.92), 0.022, 0.18, true, 8.0)

	# Deep cool slate-indigo depth veil strictly inside outer side aisles
	_spawn_atmo_sheet(Vector3(-23.0, 6.8, -10.0), Vector2(24.0, 17.0), Vector3(0,  12, 0), Color(0.20, 0.26, 0.44), 0.068, 0.10, true, 10.0)
	_spawn_atmo_sheet(Vector3( 23.0, 6.8, -10.0), Vector2(24.0, 17.0), Vector3(0, -12, 0), Color(0.20, 0.26, 0.44), 0.068, 0.10, true, 10.0)

	# 44 subtle sunlit drifting air dust motes
	var rng := RandomNumberGenerator.new()
	rng.seed = 7107
	var gsh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader
	var d_quad := QuadMesh.new()
	d_quad.size = Vector2(0.16, 0.16)
	for i in range(44):
		var dm := ShaderMaterial.new()
		dm.shader = gsh
		dm.set_shader_parameter("mode", 1)
		dm.set_shader_parameter("core_color", Color(1.0, 0.93, 0.76))
		dm.set_shader_parameter("halo_color", Color(0.90, 0.78, 0.62))
		dm.set_shader_parameter("intensity", rng.randf_range(0.28, 0.58))
		dm.set_shader_parameter("phase", rng.randf_range(0.0, TAU))
		_dust_mats.append(dm)
		var mi := MeshInstance3D.new()
		mi.mesh = d_quad
		mi.material_override = dm
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var bp := Vector3(rng.randf_range(-13.2, 13.2), rng.randf_range(1.6, 19.5), rng.randf_range(-10.5, 14.2))
		mi.position = bp
		mi.scale = Vector3.ONE * rng.randf_range(0.48, 1.15)
		add_child(mi)
		_dust_motes.append({
			"node": mi, "base": bp,
			"phase": rng.randf_range(0.0, TAU),
			"spd": rng.randf_range(0.22, 0.54),
			"amp": Vector3(rng.randf_range(0.18, 0.42), rng.randf_range(0.12, 0.32), rng.randf_range(0.08, 0.20)),
		})


func _build_v7_1_lighting() -> void:
	# 1. Cool Neutral Blue-Slate Architectural Fill
	_cool_fill_dir = DirectionalLight3D.new()
	_cool_fill_dir.name = "CoolArchitecturalSkyFill"
	_cool_fill_dir.light_color = Color(0.72, 0.82, 0.98)
	_cool_fill_dir.light_energy = 0.17
	_cool_fill_dir.light_volumetric_fog_energy = 0.03
	_cool_fill_dir.shadow_enabled = false
	_cool_fill_dir.look_at_from_position(Vector3(6.0, 28.0, 20.0), Vector3(-2.0, 5.0, -10.0), Vector3.UP)
	add_child(_cool_fill_dir)

	# 2. Focused Clerestory Golden Sun Key — P1 #5 calmed slightly (50 -> 41) & aimed at combat arena (not blowing out stairs!)
	_clerestory_sun = SpotLight3D.new()
	_clerestory_sun.name = "ClerestorySunKey"
	_clerestory_sun.light_color = Color(1.00, 0.88, 0.68)
	_clerestory_sun.light_energy = 41.0
	_clerestory_sun.spot_range = 62.0
	_clerestory_sun.spot_angle = 30.0
	_clerestory_sun.spot_attenuation = 1.02
	_clerestory_sun.light_volumetric_fog_energy = 0.62
	_clerestory_sun.shadow_enabled = true
	_clerestory_sun.shadow_bias = 0.07
	_clerestory_sun.shadow_blur = 2.6
	_clerestory_sun.look_at_from_position(Vector3(12.2, 22.8, 10.5), Vector3(-2.6, 1.5, 6.2), Vector3.UP)
	add_child(_clerestory_sun)

	# 3. High Stained-Glass Primary Light (illuminates combat arena & projections!)
	_triptych_spot = SpotLight3D.new()
	_triptych_spot.name = "StainedGlassPrimaryLight"
	_triptych_spot.light_color = Color(0.96, 0.90, 0.90)
	_triptych_spot.light_energy = 40.0
	_triptych_spot.spot_range = 58.0
	_triptych_spot.spot_angle = 55.0
	_triptych_spot.spot_attenuation = 0.95
	_triptych_spot.light_volumetric_fog_energy = 0.45
	_triptych_spot.light_projector = _load_tex(TEX_V2 + "glass_triptych_cookie.png")
	_triptych_spot.shadow_enabled = true
	_triptych_spot.shadow_bias = 0.07
	_triptych_spot.shadow_blur = 3.0
	_triptych_spot.look_at_from_position(Vector3(0.0, 14.5, -12.6), Vector3(0.0, 0.0, 9.2), Vector3.UP)
	add_child(_triptych_spot)

	# 4. Side-Aisle Rims & Right Foreground Pier Detail Lift
	_aisle_rim_l = SpotLight3D.new()
	_aisle_rim_l.light_color = Color(0.50, 0.66, 0.94)
	_aisle_rim_l.light_energy = 14.0
	_aisle_rim_l.spot_range = 46.0
	_aisle_rim_l.spot_angle = 46.0
	_aisle_rim_l.spot_attenuation = 1.20
	_aisle_rim_l.light_volumetric_fog_energy = 0.20
	_aisle_rim_l.look_at_from_position(Vector3(-30.0, 15.0, 8.0), Vector3(-14.8, 6.0, 4.0), Vector3.UP)
	add_child(_aisle_rim_l)

	_aisle_rim_r = SpotLight3D.new()
	_aisle_rim_r.light_color = Color(0.56, 0.72, 0.98)
	_aisle_rim_r.light_energy = 24.0
	_aisle_rim_r.spot_range = 52.0
	_aisle_rim_r.spot_angle = 50.0
	_aisle_rim_r.spot_attenuation = 1.05
	_aisle_rim_r.light_volumetric_fog_energy = 0.18
	_aisle_rim_r.look_at_from_position(Vector3(29.0, 14.5, 11.0), Vector3(14.8, 6.0, 6.0), Vector3.UP)
	add_child(_aisle_rim_r)

	_right_pier_rim = SpotLight3D.new()
	_right_pier_rim.light_color = Color(0.64, 0.76, 0.98)
	_right_pier_rim.light_energy = 17.5
	_right_pier_rim.spot_range = 34.0
	_right_pier_rim.spot_angle = 44.0
	_right_pier_rim.spot_attenuation = 1.15
	_right_pier_rim.light_volumetric_fog_energy = 0.06
	_right_pier_rim.look_at_from_position(Vector3(4.5, 7.5, 24.5), Vector3(15.2, 4.2, 12.0), Vector3.UP)
	add_child(_right_pier_rim)

	# 5. P1 #7: Localized Raking Architectural Graze Lights strictly sculpting rear apse archivolts & blind arcade!
	_apse_sculpt_l = SpotLight3D.new()
	_apse_sculpt_l.name = "ApseArchSculptGrazeL"
	_apse_sculpt_l.light_color = Color(0.76, 0.80, 0.98)
	_apse_sculpt_l.light_energy = 16.0
	_apse_sculpt_l.spot_range = 28.0
	_apse_sculpt_l.spot_angle = 36.0
	_apse_sculpt_l.spot_attenuation = 1.15
	_apse_sculpt_l.light_volumetric_fog_energy = 0.04
	_apse_sculpt_l.look_at_from_position(Vector3(-12.5, 2.2, -9.8), Vector3(-5.8, 17.8, -14.2), Vector3.UP)
	add_child(_apse_sculpt_l)

	_apse_sculpt_r = SpotLight3D.new()
	_apse_sculpt_r.name = "ApseArchSculptGrazeR"
	_apse_sculpt_r.light_color = Color(0.84, 0.78, 0.96)
	_apse_sculpt_r.light_energy = 16.0
	_apse_sculpt_r.spot_range = 28.0
	_apse_sculpt_r.spot_angle = 36.0
	_apse_sculpt_r.spot_attenuation = 1.15
	_apse_sculpt_r.light_volumetric_fog_energy = 0.04
	_apse_sculpt_r.look_at_from_position(Vector3(12.5, 2.2, -9.8), Vector3(5.8, 17.8, -14.2), Vector3.UP)
	add_child(_apse_sculpt_r)

	# 6. Cool Indigo-Violet Armillary Local Glow (zero rose-gold cast!)
	_armillary_arcane_light = OmniLight3D.new()
	_armillary_arcane_light.position = Vector3(0.0, 5.75, -1.85)
	_armillary_arcane_light.light_color = Color(0.46, 0.36, 1.00)
	_armillary_arcane_light.light_energy = 8.8
	_armillary_arcane_light.omni_range = 5.6
	_armillary_arcane_light.omni_attenuation = 2.05
	_armillary_arcane_light.light_volumetric_fog_energy = 0.32
	add_child(_armillary_arcane_light)

	# 7. Localized Stained-Glass Violet Reflections beneath side lancets
	_violet_bounce_l = OmniLight3D.new()
	_violet_bounce_l.position = Vector3(-10.5, 6.2, -10.8)
	_violet_bounce_l.light_color = Color(0.62, 0.48, 0.98)
	_violet_bounce_l.light_energy = 7.8
	_violet_bounce_l.omni_range = 10.2
	_violet_bounce_l.omni_attenuation = 1.88
	_violet_bounce_l.light_volumetric_fog_energy = 0.10
	add_child(_violet_bounce_l)

	_violet_bounce_r = OmniLight3D.new()
	_violet_bounce_r.position = Vector3(10.5, 6.2, -10.8)
	_violet_bounce_r.light_color = Color(0.68, 0.48, 0.98)
	_violet_bounce_r.light_energy = 7.8
	_violet_bounce_r.omni_range = 10.2
	_violet_bounce_r.omni_attenuation = 1.88
	_violet_bounce_r.light_volumetric_fog_energy = 0.10
	add_child(_violet_bounce_r)

	# 8. Calm Combat Readability Fill (evenly supports Hero dark-steel & Boss silhouette without washing floor!)
	_combat_clarity_fill = OmniLight3D.new()
	_combat_clarity_fill.position = Vector3(0.0, 11.2, 9.2)
	_combat_clarity_fill.light_color = Color(0.92, 0.92, 0.94)
	_combat_clarity_fill.light_energy = 13.8
	_combat_clarity_fill.omni_range = 24.0
	_combat_clarity_fill.omni_attenuation = 1.48
	_combat_clarity_fill.light_volumetric_fog_energy = 0.02
	add_child(_combat_clarity_fill)


func set_render_mode(mode: int) -> void:
	# mode = 2: Mode C (Default V7.1 Artistic HD-2D + Calibrated Beam + Filmic Grade + 55m+ Far DOF)
	# mode = 1: Mode B (Underlying Artistic HD-2D Low-FX Baseline — NO fog/beam/bloom/DOF!)
	render_mode = mode
	var is_c := (mode == 2)
	for m in _stone_mats:
		m.set_shader_parameter("hd2d_mode", mode)
		m.set_shader_parameter("enable_aerial_fog", is_c)
		m.set_shader_parameter("violet_accent_strength", 0.56 if is_c else 0.42)
	for mm in _metal_mats:
		mm.set_shader_parameter("hd2d_mode", mode)
		mm.set_shader_parameter("enable_aerial_fog", is_c)
	for arr in [_fabric_mats, _moss_mats, _foliage_mats]:
		for mat in arr:
			(mat as ShaderMaterial).set_shader_parameter("enable_aerial_fog", is_c)
	for bn in _beam_nodes:
		bn.visible = is_c
	for d in _dust_motes:
		(d["node"] as Node3D).visible = is_c

	env.volumetric_fog_enabled = is_c
	env.ssil_enabled = is_c
	env.glow_enabled = is_c
	env.adjustment_enabled = is_c
	cam_attr.dof_blur_far_enabled = is_c


func set_lit_candles(candles_left: int) -> void:
	_lit_candles = clampi(candles_left, 0, 6)
	for i in range(_diegetic_flame_groups.size()):
		var lit := (i < _lit_candles)
		for fq in _diegetic_flame_groups[i]:
			(fq as Node3D).visible = lit


func set_glass_damage_ratio(ratio: float, tremor: float = 0.0) -> void:
	_glass_damage_ratio = clampf(ratio, 0.0, 1.0)
	_glass_tremor = maxf(_glass_tremor, tremor)
	if _center_glass_mat != null:
		# Subtly boosts backlit daylight piercing through as Boss weakens across Phases I -> II -> III!
		_center_glass_mat.set_shader_parameter("daylight_intensity", 1.56 + _glass_damage_ratio * 0.42)


func sync_fighters(hero_world_pos: Vector3, boss_world_pos: Vector3, hero_vis: bool = true, boss_vis: bool = true) -> void:
	for m in _stone_mats:
		m.set_shader_parameter("hero_world_pos", hero_world_pos)
		m.set_shader_parameter("hero_shadow_active", 1.0 if hero_vis else 0.0)
		m.set_shader_parameter("boss_world_pos", boss_world_pos)
		m.set_shader_parameter("boss_shadow_active", 1.0 if boss_vis else 0.0)


func sample_environment_at(wp: Vector3) -> Dictionary:
	# Samples stained-glass projection & warm candle proximity cleanly for localized Hero rim/bounce (P0 #4)
	var l_ray := SUN_DIR.normalized()
	var t := (wp.z - GLASS_PLANE_Z) / maxf(l_ray.z, 0.05)
	var hit := wp + (-l_ray) * t
	var acc := Color(0, 0, 0, 1)
	for sp in [[_proj_img_c, -4.10, 8.20, 3.80, 17.80], [_proj_img_l, -13.05, 5.10, 4.20, 10.40], [_proj_img_r, 7.95, 5.10, 4.20, 10.40]]:
		var img: Image = sp[0]
		if img == null:
			continue
		var u := (hit.x - float(sp[1])) / float(sp[2])
		var v := 1.0 - (hit.y - float(sp[3])) / float(sp[4])
		if u >= 0.0 and u <= 1.0 and v >= 0.0 and v <= 1.0:
			var px := clampi(int(u * (img.get_width() - 1)), 0, img.get_width() - 1)
			var py := clampi(int(v * (img.get_height() - 1)), 0, img.get_height() - 1)
			var c := img.get_pixel(px, py)
			acc.r += c.r; acc.g += c.g; acc.b += c.b
	var pc := Color(clampf(acc.r, 0.0, 1.0), clampf(acc.g, 0.0, 1.0), clampf(acc.b, 0.0, 1.0), 1.0)
	var pl := 0.299 * pc.r + 0.587 * pc.g + 0.114 * pc.b
	var in_warm := clampf(1.0 - minf(wp.distance_to(Vector3(-9.6, 0.0, 0.4)), wp.distance_to(Vector3(9.6, 0.0, 0.4))) / 8.0, 0.0, 1.0)
	var rim := Color(0.60, 0.74, 0.96).lerp(Color(1.00, 0.80, 0.46), in_warm * 0.72)
	rim = rim.lerp(Color(0.84, 0.66, 0.98), clampf(pl * 0.75, 0.0, 0.45))
	return {
		"rim_tint": rim,
		"stain_bounce": Color(pc.r * 0.45, pc.g * 0.40, pc.b * 0.50),
	}


func step_ambiance(t: float, delta: float) -> void:
	for gm in _glass_mats:
		gm.set_shader_parameter("time_sec", t)
	for sgm in _side_glass_mats:
		sgm.set_shader_parameter("time_sec", t)
	for fl in _foliage_mats:
		fl.set_shader_parameter("time_sec", t)
	for fab in _fabric_mats:
		fab.set_shader_parameter("time_sec", t)
	for bm in _beam_mats:
		bm.set_shader_parameter("time_sec", t)
	for fm in _candle_flame_mats:
		fm.set_shader_parameter("time_sec", t)
	for dm in _dust_mats:
		dm.set_shader_parameter("time_sec", t)
	for stm in _stone_mats:
		stm.set_shader_parameter("time_sec", t)
	if _orb_mat != null:
		_orb_mat.set_shader_parameter("time_sec", t)

	if _glass_tremor > 0.001:
		_glass_tremor = maxf(0.0, _glass_tremor - delta * 2.8)

	if _arm_outer_ring != null:
		_arm_outer_ring.rotation = Vector3(sin(t * 0.22) * 0.08, t * 0.25, cos(t * 0.18) * 0.05)
	if _arm_inner_ring != null:
		_arm_inner_ring.rotation = Vector3(t * 0.35, -t * 0.44, sin(t * 0.28) * 0.18)
	if _arm_star_orb != null:
		_arm_star_orb.rotation = Vector3(0.0, t * 0.20, 0.0)

	for i in range(_candle_lights.size()):
		var fl := 1.0 + 0.05 * sin(t * 6.4 + i * 2.1) + 0.025 * cos(t * 11.0 + i * 3.7)
		_candle_lights[i].light_energy = _candle_base_e[i] * fl
	for k in range(_candle_flames.size()):
		var f := _candle_flames[k]
		var sy := 1.0 + 0.09 * sin(t * 8.4 + k * 1.7)
		f.scale = Vector3(1.0 + 0.04 * cos(t * 10.1 + k), sy, 1.0)
		f.position.y = _candle_base_y[k] + (sy - 1.0) * 0.06
	for d in _dust_motes:
		var nd: MeshInstance3D = d["node"]
		var bp: Vector3 = d["base"]
		var ph: float = d["phase"]
		var sp: float = d["spd"]
		var ap: Vector3 = d["amp"]
		nd.position = bp + Vector3(sin(t * sp + ph) * ap.x, cos(t * sp * 0.72 + ph) * ap.y, sin(t * sp * 0.55 - ph) * ap.z)
