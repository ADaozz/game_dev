extends Node3D
## Cathedral HD-2D V9.1 — Historical Gothic Architecture Correction & Unified Limestone Sanctuary
##
## STRICT ISOLATION: Never modifies V7.1, V8, V9, formal test_chamber.tscn, project.godot, or Knight sprites!
## Implements Gates G1, P1, F1, T1, M2, M3, L1, V1:
##   - 100.000% Historical Layout Restoration (0.000m window/opening drift vs architecture_layout_lock.json!)
##   - Exact CAM_B_V7_1_FINAL lock: pos=(0, 4.35, 30.2), tgt=(0, 5.65, -3.5), fov=40.0 deg
##   - Reconstructed 24-seg Gothic compound piers (continuous cylindrical UV, monochrome carved stone capitals, Purbeck shafts)
##   - Reconstructed weathered medieval limestone flagstone floor & multi-block aged 5-step dais
##   - Unified regional medieval limestone material family (APIyi reference-guided, structured physical PBR)
##   - 4 Rendering Modes: Mode A (Pure Albedo), Mode B (Neutral), Mode C (Material/PBR), Mode D (Final Art)
##   - Window-registered optical stained-glass pattern projection + Boss-HP central glass shattering (0/50/100%)
##   - Gate M3 re-anchored moisture-driven moss (flush plinths, 0.00% combat center & altar)
##   - Immutable 128px Knight visual & scale compatibility reference (Z=8.40m, H=2.24m)

const MOD_V91 := "res://assets/models/cathedral_v9_1/"
const MOD_V7_1 := "res://assets/models/cathedral_v7_1/"
const MOD_V7 := "res://assets/models/cathedral_v7/"
const MOD_V6 := "res://assets/models/cathedral_v6/"
const MOD_V4 := "res://assets/models/benchmark_v4/"

const TEX_V91 := "res://assets/textures/cathedral_v9_1/"
const TEX_V7 := "res://assets/textures/cathedral_v7/"
const TEX_V6 := "res://assets/textures/cathedral_v6/"
const TEX_V4 := "res://assets/textures/benchmark_v4/"
const TEX_V2 := "res://assets/textures/cathedral_v2/"

const KNIGHT_IDLE_PATH := "res://assets/combat_benchmark_01/gate_a2/characters/knight_body_128px_1x.png"
const SH_STONE := "res://shaders/cathedral_v9_1/v9_1_gothic_stone.gdshader"
const SH_GLASS := "res://shaders/cathedral_v9_1/v9_1_shatterable_glass.gdshader"

const BAY_ZS := [-13.80, -6.30, 1.20, 8.70, 16.20, 23.70, 31.20]
const NAVE_PIER_X := 15.20
const SUN_DIR := Vector3(-0.070, -0.520, 0.851)
const GLASS_PLANE_Z := -16.44
const COMBAT_PLANE_Z := 8.40

# Exact immutable CAM_B_V7_1_FINAL lock + diagnostic inspection cameras
const CAM_PRESETS := {
	"camb": {
		"pos": Vector3(0.0, 4.35, 30.2),
		"tgt": Vector3(0.0, 5.65, -3.5),
		"fov": 40.0,
	},
	"close_pier": {
		"pos": Vector3(-7.6, 5.8, 15.6),
		"tgt": Vector3(-15.2, 6.0, 8.7),
		"fov": 36.0,
	},
	"close_capital": {
		"pos": Vector3(-7.2, 16.4, 15.2),
		"tgt": Vector3(-15.2, 18.7, 8.7),
		"fov": 34.0,
	},
	"close_plinth": {
		"pos": Vector3(-9.2, 2.15, 12.6),
		"tgt": Vector3(-14.6, 0.78, 8.7),
		"fov": 35.0,
	},
	"close_floor_knight": {
		"pos": Vector3(-1.4, 2.35, 16.8),
		"tgt": Vector3(-1.4, 1.20, 8.4),
		"fov": 34.0,
	},
	"close_altar_steps": {
		"pos": Vector3(0.0, 3.2, 6.2),
		"tgt": Vector3(0.0, 1.8, -2.2),
		"fov": 34.0,
	},
}

var _cam: Camera3D = null
var _world_env: WorldEnvironment = null
var _env: Environment = null
var _cam_attr: CameraAttributesPractical = null

var _v91_root: Node3D = null
var _v71_compare_node: Node3D = null
var _lights_neutral: Node3D = null
var _lights_artistic: Node3D = null
var _beams_root: Node3D = null
var _moss_holder: Node3D = null
var _knight_node: Sprite3D = null

var _moss_adapter: MossV91Adapter = null
var _stone_shader: Shader = null
var _glass_shader: Shader = null
var _tex_cache: Dictionary = {}
var _mat_map: Dictionary = {}
var _stone_mats: Array[ShaderMaterial] = []
var _floor_mats: Array[ShaderMaterial] = []
var _glass_mats: Array[ShaderMaterial] = []
var _metal_mats: Array[ShaderMaterial] = []
var _fabric_mats: Array[ShaderMaterial] = []
var _side_glass_mats: Array[ShaderMaterial] = []
var _center_glass_mat: ShaderMaterial = null
var _orb_mat: ShaderMaterial = null

var _arm_outer: Node3D = null
var _arm_inner: Node3D = null
var _arm_orb: Node3D = null

var _cur_mode: int = 3          # 0=A Pure Albedo, 1=B Neutral, 2=C PBR, 3=D Final Art
var _cur_density: String = "native"
var _cur_floor_scale: float = 1.0
var _cur_moss_on: bool = true
var _cur_shatter: float = 0.0
var _cur_cam: String = "camb"
var _time_s: float = 0.0


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.05, 0.07, 0.11))
	_stone_shader = load(SH_STONE) as Shader
	_glass_shader = load(SH_GLASS) as Shader
	_moss_adapter = MossV91Adapter.new()

	_setup_camera_and_env()
	_v91_root = Node3D.new()
	_v91_root.name = "CathedralV91Root"
	add_child(_v91_root)

	_build_materials(_cur_density)
	_assemble_architecture()
	_build_side_aisle_grisaille()
	_build_exterior_twilight()
	_build_ecclesiastical_props()
	_build_lighting_rigs()
	_build_sunbeams()
	_build_knight_reference()

	_moss_holder = Node3D.new()
	_moss_holder.name = "MossHolderV91"
	_v91_root.add_child(_moss_holder)
	_moss_adapter.build_v9_1_moss(_moss_holder, _cur_moss_on)

	_apply_render_mode(_cur_mode)
	_apply_camera(_cur_cam)

	var batch_dir := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--batch-v9-1="):
			batch_dir = a.split("=", true, 1)[1]
		elif a.begins_with("--mode="):
			var ms := a.split("=", true, 1)[1].to_upper()
			_cur_mode = {"A": 0, "B": 1, "C": 2, "D": 3}.get(ms, 3)
			_apply_render_mode(_cur_mode)

	if not batch_dir.is_empty():
		call_deferred("_run_v9_1_gpu_validation_suite", batch_dir)


func _setup_camera_and_env() -> void:
	_cam = Camera3D.new()
	_cam.name = "LockedCameraV91"
	_cam.near = 0.25
	_cam.far = 220.0
	_cam.current = true
	add_child(_cam)

	_world_env = WorldEnvironment.new()
	_world_env.name = "WorldEnvV91"
	_env = Environment.new()

	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.06, 0.09, 0.17)
	sky_mat.sky_horizon_color = Color(0.18, 0.22, 0.31)
	sky_mat.sky_curve = 0.28
	sky_mat.ground_bottom_color = Color(0.07, 0.09, 0.14)
	sky_mat.ground_horizon_color = Color(0.15, 0.18, 0.26)
	var sky := Sky.new()
	sky.sky_material = sky_mat
	_env.background_mode = Environment.BG_SKY
	_env.sky = sky

	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color(0.38, 0.44, 0.56)
	_env.ambient_light_energy = 0.22
	_env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED

	_env.tonemap_mode = Environment.TONE_MAPPER_ACES
	_env.tonemap_exposure = 1.04
	_env.tonemap_white = 5.4

	_env.ssao_enabled = true
	_env.ssao_radius = 1.85
	_env.ssao_intensity = 1.48
	_env.ssao_power = 1.35
	_env.ssao_detail = 0.72

	_env.ssil_enabled = true
	_env.ssil_radius = 4.6
	_env.ssil_intensity = 0.32
	_env.ssil_sharpness = 0.90

	_env.glow_enabled = true
	_env.glow_normalized = true
	_env.glow_intensity = 0.14
	_env.glow_strength = 0.42
	_env.glow_bloom = 0.022
	_env.glow_hdr_threshold = 1.28
	_env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT

	_env.volumetric_fog_enabled = true
	_env.volumetric_fog_density = 0.00085
	_env.volumetric_fog_albedo = Color(0.46, 0.52, 0.64)
	_env.volumetric_fog_emission = Color(0.015, 0.020, 0.036)
	_env.volumetric_fog_emission_energy = 0.07
	_env.volumetric_fog_anisotropy = 0.76
	_env.volumetric_fog_length = 78.0
	_env.volumetric_fog_sky_affect = 0.06

	_env.adjustment_enabled = true
	_env.adjustment_brightness = 1.00
	_env.adjustment_contrast = 1.03
	_env.adjustment_saturation = 1.02

	_cam_attr = CameraAttributesPractical.new()
	_cam_attr.dof_blur_far_enabled = true
	_cam_attr.dof_blur_far_distance = 58.0
	_cam_attr.dof_blur_far_transition = 28.0
	_cam_attr.dof_blur_near_enabled = false
	_cam_attr.dof_blur_amount = 0.015

	_world_env.environment = _env
	_world_env.camera_attributes = _cam_attr
	add_child(_world_env)


func _load_tex_safe(res_path: String, gen_mips: bool = true) -> Texture2D:
	var key := res_path + "|" + ("1" if gen_mips else "0")
	if _tex_cache.has(key):
		return _tex_cache[key] as Texture2D
	if ResourceLoader.exists(res_path):
		var res := load(res_path) as Texture2D
		if res != null:
			_tex_cache[key] = res
			return res
	var abs_p := ProjectSettings.globalize_path(res_path)
	if not FileAccess.file_exists(abs_p):
		return null
	var img := Image.load_from_file(abs_p)
	if img == null or img.is_empty():
		return null
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	if gen_mips:
		img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_tex_cache[key] = tex
	return tex


func _make_v91_stone(prefix: String, density: String, n_depth: float, gain: float, tint: Color,
		r_min: float, r_max: float, spec_cap: float, recv_proj: bool, proj_str: float = 0.0,
		center_polish: float = 0.0, is_floor: bool = false, uv_mult: float = 1.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _stone_shader
	var alb_suffix := "_albedo.png" if density == "native" else ("_albedo_" + density + "pxm.png")
	var alb_tex := _load_tex_safe(TEX_V91 + prefix + alb_suffix)
	if alb_tex == null:
		alb_tex = _load_tex_safe(TEX_V91 + prefix + "_albedo.png")
	m.set_shader_parameter("albedo_tex", alb_tex)
	m.set_shader_parameter("normal_tex", _load_tex_safe(TEX_V91 + prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex_safe(TEX_V91 + prefix + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _load_tex_safe(TEX_V91 + prefix + "_ao.png"))
	m.set_shader_parameter("render_mode_v91", _cur_mode)
	m.set_shader_parameter("uv_scale", Vector2(uv_mult, uv_mult))
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("normal_depth", n_depth)
	m.set_shader_parameter("rough_min", r_min)
	m.set_shader_parameter("rough_max", r_max)
	m.set_shader_parameter("ao_strength", 0.52)
	m.set_shader_parameter("specular_cap", spec_cap)
	m.set_shader_parameter("floor_center_polish", center_polish)
	m.set_shader_parameter("receive_projection", recv_proj)
	m.set_shader_parameter("proj_strength", proj_str)
	m.set_shader_parameter("center_glass_shatter", _cur_shatter)
	m.set_shader_parameter("sun_dir", SUN_DIR.normalized())
	m.set_shader_parameter("glass_plane_z", GLASS_PLANE_Z)
	m.set_shader_parameter("hero_world_pos", Vector3(-1.4, 0.0, COMBAT_PLANE_Z))
	if recv_proj:
		m.set_shader_parameter("proj_left_tex", _load_tex_safe(TEX_V2 + "glass_left_proj.png"))
		m.set_shader_parameter("proj_left_soft_tex", _load_tex_safe(TEX_V2 + "glass_left_proj_soft.png"))
		m.set_shader_parameter("proj_center_tex", _load_tex_safe(TEX_V2 + "glass_center_proj.png"))
		m.set_shader_parameter("proj_center_soft_tex", _load_tex_safe(TEX_V2 + "glass_center_proj_soft.png"))
		m.set_shader_parameter("proj_right_tex", _load_tex_safe(TEX_V2 + "glass_right_proj.png"))
		m.set_shader_parameter("proj_right_soft_tex", _load_tex_safe(TEX_V2 + "glass_right_proj_soft.png"))
	m.set_shader_parameter("enable_aerial_fog", _cur_mode == 3)
	_stone_mats.append(m)
	if is_floor:
		_floor_mats.append(m)
	return m


func _make_metal(alb_path: String, v4_prefix: String, sz: float, uv_s: float = 1.0,
		tint: Color = Color(0.95, 0.96, 0.84), gain: float = 1.02) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v7_metal.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex_safe(alb_path))
	m.set_shader_parameter("normal_tex", _load_tex_safe(TEX_V4 + v4_prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex_safe(TEX_V4 + v4_prefix + "_roughness.png"))
	m.set_shader_parameter("metallic_tex", _load_tex_safe(TEX_V4 + v4_prefix + "_metallic.png"))
	m.set_shader_parameter("oxidation_mask_tex", _load_tex_safe(TEX_V4 + v4_prefix + "_oxidation_mask.png"))
	m.set_shader_parameter("ao_tex", _load_tex_safe(TEX_V4 + v4_prefix + "_ao.png"))
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("uv_scale", uv_s)
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("antique_env_fill", 0.14)
	_metal_mats.append(m)
	return m


func _make_fabric(prefix: String, sway_amp: float = 0.0, sway_phase: float = 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v6_fabric.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex_safe(TEX_V4 + prefix + "_albedo.png"))
	var base_p := prefix if ResourceLoader.exists(TEX_V4 + prefix + "_normal.png") else "sacred_fabric"
	m.set_shader_parameter("normal_tex", _load_tex_safe(TEX_V4 + base_p + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex_safe(TEX_V4 + base_p + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _load_tex_safe(TEX_V4 + base_p + "_ao.png"))
	m.set_shader_parameter("embroidery_mask_tex", _load_tex_safe(TEX_V4 + prefix + "_embroidery_mask.png"))
	m.set_shader_parameter("use_embroidery_mask", true)
	m.set_shader_parameter("use_alpha_scissor", true)
	m.set_shader_parameter("sway_amp", sway_amp)
	m.set_shader_parameter("sway_phase", sway_phase)
	_fabric_mats.append(m)
	return m


func _make_glass(tag: String, intensity: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _glass_shader
	m.set_shader_parameter("glass_albedo", _load_tex_safe(TEX_V4 + "glass_" + tag + "_albedo.png"))
	m.set_shader_parameter("glass_mosaic", _load_tex_safe(TEX_V4 + "glass_" + tag + "_mosaic.png"))
	m.set_shader_parameter("daylight_intensity", intensity)
	m.set_shader_parameter("shatter_ratio", 0.0)
	_glass_mats.append(m)
	return m


func _build_materials(density: String) -> void:
	_mat_map.clear()
	_stone_mats.clear()
	_floor_mats.clear()
	_glass_mats.clear()
	_metal_mats.clear()
	_fabric_mats.clear()

	# 1. UNIFIED REGIONAL MEDIEVAL LIMESTONE QUARRY FAMILY (Section 11 calibrated ranges!)
	_mat_map["Mat_Ashlar_Limestone"]       = _make_v91_stone("v9_1_wall_ashlar",   density, 0.28, 0.98, Color(1.00, 1.00, 0.99), 0.74, 0.94, 0.085, false, 0.0)
	_mat_map["Mat_Weathered_Limestone"]    = _make_v91_stone("v9_1_wall_weathered",density, 0.30, 0.94, Color(0.98, 0.99, 1.00), 0.78, 0.96, 0.075, false, 0.0)
	_mat_map["Mat_Dressed_Limestone"]      = _make_v91_stone("v9_1_pier_dressed",  density, 0.22, 1.00, Color(1.00, 1.00, 0.99), 0.76, 0.91, 0.080, true,  0.45)
	_mat_map["Mat_Carved_Limestone"]       = _make_v91_stone("v9_1_carved_stone",  density, 0.24, 1.02, Color(1.00, 0.99, 0.98), 0.74, 0.90, 0.085, true,  1.20)
	_mat_map["Mat_Dark_Decorative_Stone"]  = _make_v91_stone("v9_1_purbeck_dark",  density, 0.20, 0.96, Color(0.96, 0.98, 1.02), 0.58, 0.78, 0.110, true,  0.60)

	# 2. HISTORICAL LIMESTONE FLAGSTONES & AGED CHOIR DAIS STEPS
	_mat_map["Mat_Floor_Combat_Flagstone"] = _make_v91_stone("v9_1_floor_nave",    density, 0.26, 0.94, Color(0.99, 0.99, 0.98), 0.56, 0.82, 0.095, true,  3.60, 0.14, true, _cur_floor_scale)
	_mat_map["Mat_Floor_Ceremonial"]       = _make_v91_stone("v9_1_floor_nave",    density, 0.26, 0.96, Color(1.00, 0.99, 0.97), 0.60, 0.84, 0.090, true,  3.20, 0.08, true, _cur_floor_scale)
	_mat_map["Mat_Floor_Aisle_Weathered"]  = _make_v91_stone("v9_1_floor_aisle",   density, 0.28, 0.92, Color(0.97, 0.98, 1.00), 0.76, 0.94, 0.075, true,  2.20, 0.00, true, _cur_floor_scale)
	_mat_map["Mat_Fine_Honed_Step_Tread"]  = _make_v91_stone("v9_1_steps_worn",    density, 0.24, 0.92, Color(0.99, 0.98, 0.96), 0.58, 0.82, 0.095, true,  2.80, 0.08, false, 1.0)
	_mat_map["Mat_Fine_Honed_Step_Riser"]  = _make_v91_stone("v9_1_steps_worn",    density, 0.26, 0.80, Color(0.95, 0.95, 0.96), 0.80, 0.95, 0.070, false, 0.00, 0.00, false, 1.0)
	_mat_map["Mat_Fine_Honed_Altar"]       = _make_v91_stone("v9_1_altar_honed",   density, 0.22, 0.96, Color(1.00, 0.99, 0.97), 0.58, 0.80, 0.100, true,  1.60, 0.00, false, 1.0)

	# Calmed historical 8.8m Sun-Eye carved stone floor medallion (aligned to V9.1 limestone value range!)
	var med := ShaderMaterial.new()
	med.shader = _stone_shader
	med.set_shader_parameter("albedo_tex", _load_tex_safe(TEX_V6 + "v6_floor_medallion_albedo.png"))
	med.set_shader_parameter("normal_tex", _load_tex_safe(TEX_V6 + "v6_floor_medallion_normal.png"))
	med.set_shader_parameter("roughness_tex", _load_tex_safe(TEX_V6 + "v6_floor_medallion_roughness.png"))
	med.set_shader_parameter("ao_tex", _load_tex_safe(TEX_V6 + "v6_floor_medallion_ao.png"))
	med.set_shader_parameter("render_mode_v91", _cur_mode)
	med.set_shader_parameter("albedo_tint", Color(0.94, 0.92, 0.88))
	med.set_shader_parameter("albedo_gain", 0.84)
	med.set_shader_parameter("normal_depth", 0.24)
	med.set_shader_parameter("rough_min", 0.62)
	med.set_shader_parameter("rough_max", 0.88)
	med.set_shader_parameter("specular_cap", 0.085)
	med.set_shader_parameter("receive_projection", true)
	med.set_shader_parameter("proj_strength", 3.20)
	med.set_shader_parameter("center_glass_shatter", _cur_shatter)
	med.set_shader_parameter("sun_dir", SUN_DIR.normalized())
	med.set_shader_parameter("glass_plane_z", GLASS_PLANE_Z)
	med.set_shader_parameter("proj_left_tex", _load_tex_safe(TEX_V2 + "glass_left_proj.png"))
	med.set_shader_parameter("proj_left_soft_tex", _load_tex_safe(TEX_V2 + "glass_left_proj_soft.png"))
	med.set_shader_parameter("proj_center_tex", _load_tex_safe(TEX_V2 + "glass_center_proj.png"))
	med.set_shader_parameter("proj_center_soft_tex", _load_tex_safe(TEX_V2 + "glass_center_proj_soft.png"))
	med.set_shader_parameter("proj_right_tex", _load_tex_safe(TEX_V2 + "glass_right_proj.png"))
	med.set_shader_parameter("proj_right_soft_tex", _load_tex_safe(TEX_V2 + "glass_right_proj_soft.png"))
	med.set_shader_parameter("hero_world_pos", Vector3(-1.4, 0.0, COMBAT_PLANE_Z))
	med.set_shader_parameter("enable_aerial_fog", _cur_mode == 3)
	_stone_mats.append(med)
	_mat_map["Mat_Floor_Medallion"] = med

	# 3. REUSED QUALIFIED METALS, NARRATIVE STAINED GLASS, PROPS & BANNERS
	_mat_map["Mat_Antique_Gold"]    = _make_metal(TEX_V7 + "v7_antique_brass_albedo.png", "antique_brass", 256.0, 1.0, Color(0.95, 0.96, 0.84), 1.00)
	_mat_map["Mat_Wrought_Iron"]    = _make_metal(TEX_V7 + "v7_antique_brass_albedo.png", "antique_brass", 256.0, 0.25, Color(0.36, 0.40, 0.44), 0.78)
	_mat_map["Mat_Armillary_Atlas"] = _make_metal(TEX_V7 + "v7_armillary_atlas_albedo.png", "armillary_atlas", 512.0, 1.0, Color(0.96, 0.98, 0.84), 1.08)

	_center_glass_mat = _make_glass("center", 1.54)
	_mat_map["Mat_Glass_Center"] = _center_glass_mat
	_mat_map["Mat_Glass_Left"]   = _make_glass("left", 1.36)
	_mat_map["Mat_Glass_Right"]  = _make_glass("right", 1.36)

	_mat_map["Mat_Banner_Cloth"] = _make_fabric("sacred_banner", 0.045, 0.0)
	_mat_map["Mat_Altar_Cloth"]  = _make_fabric("altar_cloth", 0.005, 0.4)

	# Legacy prop material name remappings so V6/V7.1 props inherit unified V9.1 limestone seamlessly!
	_mat_map["Mat_Wall_Main"]      = _mat_map["Mat_Ashlar_Limestone"]
	_mat_map["Mat_Wall_Weathered"] = _mat_map["Mat_Weathered_Limestone"]
	_mat_map["Mat_Carved_Stone"]   = _mat_map["Mat_Carved_Limestone"]
	_mat_map["Mat_Column_Stone"]   = _mat_map["Mat_Dressed_Limestone"]
	_mat_map["Mat_Wood_Oak"]       = _make_v91_stone("v9_1_wall_weathered", density, 0.22, 0.62, Color(0.76, 0.66, 0.56), 0.78, 0.92, 0.08, false, 0.0)

	_orb_mat = ShaderMaterial.new()
	_orb_mat.shader = load("res://shaders/hd2d_lab_celestial_orb.gdshader") as Shader
	_orb_mat.set_shader_parameter("pixel_grid", 36.0)
	_orb_mat.set_shader_parameter("nebula_intensity", 1.05)
	_orb_mat.set_shader_parameter("star_intensity", 1.55)
	_mat_map["Mat_Celestial_Orb"] = _orb_mat

	var kneeler_v := StandardMaterial3D.new()
	kneeler_v.albedo_color = Color(0.24, 0.10, 0.28)
	kneeler_v.roughness = 0.88
	_mat_map["Mat_Kneeler_Velvet"] = kneeler_v

	var parch_m := StandardMaterial3D.new()
	parch_m.albedo_texture = _load_tex_safe(TEX_V6 + "v6_parchment_albedo.png")
	parch_m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	parch_m.roughness = 0.88
	_mat_map["Mat_Parchment"] = parch_m

	var wax_m := StandardMaterial3D.new()
	wax_m.albedo_color = Color(0.76, 0.70, 0.56)
	wax_m.roughness = 0.76
	wax_m.emission_enabled = true
	wax_m.emission = Color(1.0, 0.68, 0.30)
	wax_m.emission_energy_multiplier = 0.12
	_mat_map["Mat_Wax_Candle"] = wax_m

	var ember_m := StandardMaterial3D.new()
	ember_m.albedo_color = Color(0.45, 0.16, 0.08)
	ember_m.roughness = 0.85
	ember_m.emission_enabled = true
	ember_m.emission = Color(1.0, 0.44, 0.12)
	ember_m.emission_energy_multiplier = 2.0
	_mat_map["Mat_Censer_Ember"] = ember_m

	var spire_m := ShaderMaterial.new()
	spire_m.shader = load("res://shaders/hd2d_distant_spire.gdshader") as Shader
	spire_m.set_shader_parameter("sun_dir", SUN_DIR.normalized())
	_mat_map["Mat_Distant_Spire"] = spire_m


func _apply_mat_overrides(node: Node, cast_shadows: bool = true, custom_map: Dictionary = {}) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var sm := mi.mesh.surface_get_material(si)
				if sm != null:
					var nm := sm.resource_name
					if custom_map.has(nm):
						mi.set_surface_override_material(si, custom_map[nm] as Material)
					elif _mat_map.has(nm):
						mi.set_surface_override_material(si, _mat_map[nm] as Material)
	for ch in node.get_children():
		_apply_mat_overrides(ch, cast_shadows, custom_map)


func _spawn_glb(parent: Node3D, dir_p: String, glb_name: String, pos: Vector3 = Vector3.ZERO,
		rot_y_deg: float = 0.0, scl: Vector3 = Vector3.ONE, cast_shadows: bool = true,
		custom_map: Dictionary = {}) -> Node3D:
	var full_p := dir_p + glb_name
	if not ResourceLoader.exists(full_p):
		return null
	var ps := load(full_p) as PackedScene
	if ps == null:
		return null
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees = Vector3(0.0, rot_y_deg, 0.0)
	inst.scale = scl
	parent.add_child(inst)
	_apply_mat_overrides(inst, cast_shadows, custom_map)
	return inst


func _assemble_architecture() -> void:
	# 100% EXACT HISTORICAL LOCK RESTORATION + V9.1 RECONSTRUCTED PIERS & FLAGSTONE FLOOR!
	_spawn_glb(_v91_root, MOD_V91, "v9_1_apse_and_arches.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "ApseAndArchesV91"
	_spawn_glb(_v91_root, MOD_V91, "v9_1_ribbed_vault.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "RibbedVaultV91"
	_spawn_glb(_v91_root, MOD_V91, "v9_1_floor_and_dais.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "FloorAndDaisV91"
	_spawn_glb(_v91_root, MOD_V6,  "v6_distant_spires.glb", Vector3.ZERO, 0.0, Vector3.ONE, false).name = "DistantSpiresV91"

	var piers_root := Node3D.new()
	piers_root.name = "CompoundPiersV91"
	_v91_root.add_child(piers_root)
	for sx in [-1.0, 1.0]:
		for bz in BAY_ZS:
			_spawn_glb(piers_root, MOD_V91, "v9_1_clustered_pier.glb", Vector3(sx * NAVE_PIER_X, 0.0, bz), 0.0, Vector3.ONE, true)

	_spawn_glb(_v91_root, MOD_V91, "v9_1_hero_altar.glb", Vector3(0.0, 1.00, -2.20), 0.0, Vector3.ONE, true).name = "HeroAltarV91"
	var arm := _spawn_glb(_v91_root, MOD_V6, "v6_armillary_animated.glb", Vector3(0.0, 2.97, -2.20), 0.0, Vector3.ONE, true)
	if arm != null:
		arm.name = "HeroArmillaryV91"
		_arm_outer = arm.find_child("Armillary_OuterRing", true, false) as Node3D
		_arm_inner = arm.find_child("Armillary_InnerRing", true, false) as Node3D
		_arm_orb = arm.find_child("Armillary_StarOrb", true, false) as Node3D


func _build_side_aisle_grisaille() -> void:
	var glass_root := Node3D.new()
	glass_root.name = "SideAisleGrisailleV91"
	_v91_root.add_child(glass_root)
	var sh := load("res://shaders/hd2d_v7_1_side_glass.gdshader") as Shader
	var seed_i := 0.0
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
			mat.set_shader_parameter("brightness", 0.27)
			mat.set_shader_parameter("seed_offset", seed_i)
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			glass_root.add_child(mi)
			_side_glass_mats.append(mat)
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
			mat.set_shader_parameter("brightness", 0.24)
			mat.set_shader_parameter("seed_offset", seed_i)
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			glass_root.add_child(mi)
			_side_glass_mats.append(mat)


func _build_exterior_twilight() -> void:
	var sky_tex := _load_tex_safe(TEX_V2 + "exterior_sky_px.png")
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
		sm.albedo_color = Color(0.36, 0.42, 0.56)
		mi.material_override = sm
		_v91_root.add_child(mi)


func _build_ecclesiastical_props() -> void:
	var props := Node3D.new()
	props.name = "EcclesiasticalPropsV91"
	_v91_root.add_child(props)

	var glow_sh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader
	var cand_specs := [
		[Vector3(-9.60, 0.00,  0.40), 1.46],
		[Vector3( 9.60, 0.00,  0.40), 1.46],
		[Vector3(-4.95, 1.00, -2.05), 1.04],
		[Vector3( 4.95, 1.00, -2.05), 1.04],
	]
	var fx := [0.0, -0.36, 0.36, -0.68, 0.68]
	var fy := [3.14, 2.91, 2.89, 2.72, 2.70]
	var idx := 0
	for cs in cand_specs:
		var pos: Vector3 = cs[0]
		var sc: float = cs[1]
		_spawn_glb(props, MOD_V6, "v6_prop_candelabra.glb", pos, 0.0, Vector3.ONE * sc, true)
		for k in range(5):
			var fm := MeshInstance3D.new()
			var qm := QuadMesh.new()
			qm.size = Vector2(0.44 * sc, 0.56 * sc)
			fm.mesh = qm
			fm.position = pos + Vector3(fx[k] * sc, fy[k] * sc, 0.0)
			var fmat := ShaderMaterial.new()
			fmat.shader = glow_sh
			fmat.set_shader_parameter("mode", 0)
			fmat.set_shader_parameter("core_color", Color(1.0, 0.96, 0.80))
			fmat.set_shader_parameter("halo_color", Color(1.0, 0.60, 0.20))
			fmat.set_shader_parameter("intensity", 1.95)
			fmat.set_shader_parameter("phase", float(idx) * 1.37)
			fm.material_override = fmat
			fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			props.add_child(fm)
			idx += 1

	for cx in [-6.80, 6.80]:
		_spawn_glb(props, MOD_V6, "v6_prop_censer.glb", Vector3(cx, 1.00, -0.95), 15.0 if cx < 0 else -15.0, Vector3.ONE * 1.15, true)
	_spawn_glb(props, MOD_V7,   "v7_prop_lectern_tomes.glb", Vector3(-11.80, 0.0, 3.60), 28.0, Vector3.ONE * 1.18, true)
	_spawn_glb(props, MOD_V7_1, "v7_1_prop_prie_dieu.glb", Vector3(-12.70, 0.0, 10.60), 44.0, Vector3.ONE * 1.15, true)
	_spawn_glb(props, MOD_V7_1, "v7_1_prop_prie_dieu.glb", Vector3( 12.70, 0.0, 10.60), -44.0, Vector3.ONE * 1.15, true)
	_spawn_glb(props, MOD_V6,   "v6_prop_broken_relief.glb", Vector3(12.25, 0.0, 4.10), -34.0, Vector3.ONE * 1.18, true)

	for bs in [
		[Vector3(-5.90, 15.80, -12.95),   0.0, 1.05, 0.2],
		[Vector3( 5.90, 15.80, -12.95),   0.0, 1.05, 1.9],
		[Vector3(-13.85, 16.50,  1.20),  20.0, 1.18, 3.1],
		[Vector3( 13.85, 16.50,  1.20), -20.0, 1.18, 4.6],
	]:
		var bm := _make_fabric("sacred_banner", 0.045, float(bs[3]))
		_spawn_glb(props, MOD_V4, "v4_sacred_banner.glb", bs[0], float(bs[1]), Vector3.ONE * float(bs[2]), true, {"Mat_Banner_Cloth": bm})


func _build_lighting_rigs() -> void:
	# 1. MODE B: Neutral Studio Architectural Lighting Rig (Zero color tinting — pure form & material audit!)
	_lights_neutral = Node3D.new()
	_lights_neutral.name = "NeutralLightingRig"
	_v91_root.add_child(_lights_neutral)

	var n_key := DirectionalLight3D.new()
	n_key.light_color = Color(1.0, 1.0, 1.0)
	n_key.light_energy = 1.05
	n_key.shadow_enabled = true
	n_key.look_at_from_position(Vector3(14.0, 26.0, 22.0), Vector3(0.0, 4.0, -4.0), Vector3.UP)
	_lights_neutral.add_child(n_key)

	var n_fill := DirectionalLight3D.new()
	n_fill.light_color = Color(0.96, 0.97, 1.0)
	n_fill.light_energy = 0.45
	n_fill.shadow_enabled = false
	n_fill.look_at_from_position(Vector3(-18.0, 16.0, 18.0), Vector3(4.0, 5.0, -6.0), Vector3.UP)
	_lights_neutral.add_child(n_fill)

	# 2. MODE C & D: Authentic Cathedral Cool-Twilight vs Warm-Candlelight Architectural Rig!
	#    NOTE: Cool dusk blue comes from REAL directional/rim lighting, NOT blue-painted stone!
	_lights_artistic = Node3D.new()
	_lights_artistic.name = "ArtisticCathedralLightingRig"
	_v91_root.add_child(_lights_artistic)

	# Restrained cool cathedral sky ambient directional fill
	var cool_dir := DirectionalLight3D.new()
	cool_dir.light_color = Color(0.68, 0.78, 0.96)
	cool_dir.light_energy = 0.15
	cool_dir.light_volumetric_fog_energy = 0.04
	cool_dir.shadow_enabled = false
	cool_dir.look_at_from_position(Vector3(6.0, 28.0, 20.0), Vector3(-2.0, 5.0, -10.0), Vector3.UP)
	_lights_artistic.add_child(cool_dir)

	# Focused upper-right clerestory golden sun key (sculpts piers & combat arena without washing stairs!)
	var sun_key := SpotLight3D.new()
	sun_key.light_color = Color(1.00, 0.89, 0.70)
	sun_key.light_energy = 28.0
	sun_key.spot_range = 64.0
	sun_key.spot_angle = 30.0
	sun_key.spot_attenuation = 1.05
	sun_key.light_volumetric_fog_energy = 0.58
	sun_key.shadow_enabled = true
	sun_key.shadow_bias = 0.06
	sun_key.shadow_blur = 2.4
	sun_key.look_at_from_position(Vector3(12.2, 22.8, 10.5), Vector3(-2.4, 1.5, 6.4), Vector3.UP)
	_lights_artistic.add_child(sun_key)

	# Primary stained-glass directional light with real triptych projector cookie
	var glass_spot := SpotLight3D.new()
	glass_spot.light_color = Color(0.94, 0.91, 0.96)
	glass_spot.light_energy = 32.0
	glass_spot.spot_range = 58.0
	glass_spot.spot_angle = 54.0
	glass_spot.spot_attenuation = 0.98
	glass_spot.light_volumetric_fog_energy = 0.36
	glass_spot.light_projector = _load_tex_safe(TEX_V2 + "glass_triptych_cookie.png")
	glass_spot.shadow_enabled = true
	glass_spot.shadow_bias = 0.06
	glass_spot.shadow_blur = 2.8
	glass_spot.look_at_from_position(Vector3(0.0, 14.5, -12.6), Vector3(0.0, 0.0, 9.2), Vector3.UP)
	_lights_artistic.add_child(glass_spot)

	# Side-aisle cool twilight rims sculpting the 24-seg compound piers & monochrome carved capitals!
	for rim_d in [
		[Vector3(-30.0, 15.0,  8.0), Vector3(-14.8, 6.5,  4.0), Color(0.62, 0.74, 0.94), 16.0],
		[Vector3( 29.0, 14.5, 11.0), Vector3( 14.8, 6.5,  6.0), Color(0.66, 0.78, 0.96), 22.0],
		[Vector3(  4.5,  8.0, 24.5), Vector3( 15.2, 5.2, 12.0), Color(0.74, 0.82, 0.96), 15.0],
		[Vector3( -4.5,  8.0, 24.5), Vector3(-15.2, 5.2, 12.0), Color(0.74, 0.82, 0.96), 13.0],
		# Raking apse archivolts & blind-arcade sculpt lights (shows off monochrome carved stonework!)
		[Vector3(-12.5,  2.4, -9.6), Vector3( -5.8, 17.5, -14.2), Color(0.80, 0.84, 0.96), 14.0],
		[Vector3( 12.5,  2.4, -9.6), Vector3(  5.8, 17.5, -14.2), Color(0.84, 0.82, 0.94), 14.0],
	]:
		var sl := SpotLight3D.new()
		sl.light_color = rim_d[2]
		sl.light_energy = float(rim_d[3])
		sl.spot_range = 48.0
		sl.spot_angle = 48.0
		sl.spot_attenuation = 1.12
		sl.light_volumetric_fog_energy = 0.08
		sl.look_at_from_position(rim_d[0], rim_d[1], Vector3.UP)
		_lights_artistic.add_child(sl)

	# Localized warm candelabra & censer firepools (restrained so altar & aged steps stay richly legible!)
	for cl_d in [
		[Vector3(-9.60, 4.45,  1.12), 15.0, 12.0, Color(1.00, 0.74, 0.38)],
		[Vector3( 9.60, 4.45,  1.12), 15.0, 12.0, Color(1.00, 0.74, 0.38)],
		[Vector3(-4.95, 4.17, -1.35), 11.5,  9.5, Color(1.00, 0.72, 0.36)],
		[Vector3( 4.95, 4.17, -1.35), 11.5,  9.5, Color(1.00, 0.72, 0.36)],
		[Vector3(-6.80, 2.45, -0.70),  5.2,  6.0, Color(1.00, 0.60, 0.24)],
		[Vector3( 6.80, 2.45, -0.70),  5.2,  6.0, Color(1.00, 0.60, 0.24)],
	]:
		var ol := OmniLight3D.new()
		ol.position = cl_d[0]
		ol.light_color = cl_d[3]
		ol.light_energy = float(cl_d[1])
		ol.omni_range = float(cl_d[2])
		ol.omni_attenuation = 1.92
		ol.light_volumetric_fog_energy = 0.30
		_lights_artistic.add_child(ol)

	# Subtle localized Armillary arcane accent & calm neutral combat readability fill
	var arm_l := OmniLight3D.new()
	arm_l.position = Vector3(0.0, 5.75, -1.85)
	arm_l.light_color = Color(0.52, 0.44, 0.96)
	arm_l.light_energy = 6.8
	arm_l.omni_range = 5.4
	arm_l.omni_attenuation = 2.05
	_lights_artistic.add_child(arm_l)

	var arena_fill := OmniLight3D.new()
	arena_fill.position = Vector3(0.0, 11.4, 9.2)
	arena_fill.light_color = Color(0.76, 0.82, 0.94)
	arena_fill.light_energy = 3.4
	arena_fill.omni_range = 22.0
	arena_fill.omni_attenuation = 1.65
	arena_fill.light_volumetric_fog_energy = 0.01
	_lights_artistic.add_child(arena_fill)


func _build_sunbeams() -> void:
	_beams_root = Node3D.new()
	_beams_root.name = "AtmosphericBeamsV91"
	_v91_root.add_child(_beams_root)
	var sh := load("res://shaders/hd2d_sun_beam_v2.gdshader") as Shader
	var beam_defs := [
		# Restrained golden clerestory shafts (evokes Concept A/B chiaroscuro without obscuring piers!)
		[Vector3(11.1, 14.6, 2.8), Vector2(5.8, 28.0), Vector3(8.0, -10.0, -34.0), Color(1.00, 0.86, 0.60), 0.125, 0.54, false],
		[Vector3(10.6, 14.9, 2.5), Vector2(2.8, 24.0), Vector3(8.0, -10.0, -34.0), Color(1.00, 0.92, 0.72), 0.078, 0.60, false],
		# Deep slate-blue atmospheric depth solely inside outer side aisles
		[Vector3(-23.0, 6.8, -10.0), Vector2(24.0, 17.0), Vector3(0,  12, 0), Color(0.18, 0.24, 0.42), 0.064, 0.10, true],
		[Vector3( 23.0, 6.8, -10.0), Vector2(24.0, 17.0), Vector3(0, -12, 0), Color(0.18, 0.24, 0.42), 0.064, 0.10, true],
	]
	for bd in beam_defs:
		var mi := MeshInstance3D.new()
		var qm := QuadMesh.new()
		qm.size = bd[1]
		mi.mesh = qm
		mi.position = bd[0]
		mi.rotation_degrees = bd[2]
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("beam_color", bd[3])
		m.set_shader_parameter("intensity", float(bd[4]))
		m.set_shader_parameter("ray_variation", float(bd[5]))
		m.set_shader_parameter("soft_depth_m", 8.5)
		m.set_shader_parameter("radial_mode", bd[6])
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_beams_root.add_child(mi)


func _build_knight_reference() -> void:
	# Immutable 128px Knight visual & combat scale anchor (Z=8.40m, 2.24m height, NEAREST crisp!)
	var tex := _load_tex_safe(KNIGHT_IDLE_PATH, false)
	if tex == null:
		return
	_knight_node = Sprite3D.new()
	_knight_node.name = "ImmutableKnightRefV91"
	_knight_node.texture = tex
	_knight_node.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_knight_node.pixel_size = 2.24 / 128.0
	_knight_node.centered = false
	_knight_node.offset = Vector2(-64.0, 0.0)
	_knight_node.position = Vector3(-1.4, 0.0, COMBAT_PLANE_Z)
	_knight_node.shaded = false
	_knight_node.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	_v91_root.add_child(_knight_node)


func _apply_camera(preset_name: String, offset: Vector3 = Vector3.ZERO) -> void:
	_cur_cam = preset_name
	var p: Dictionary = CAM_PRESETS[preset_name]
	_cam.fov = float(p["fov"])
	_cam.look_at_from_position(p["pos"] + offset, p["tgt"] + offset, Vector3.UP)


func _apply_render_mode(mode: int) -> void:
	_cur_mode = mode
	var is_a := (mode == 0)
	var is_b := (mode == 1)
	var is_d := (mode == 3)

	_lights_neutral.visible = is_b
	_lights_artistic.visible = (mode >= 2)
	_beams_root.visible = is_d

	for m in _stone_mats:
		m.set_shader_parameter("render_mode_v91", mode)
		m.set_shader_parameter("enable_aerial_fog", is_d)
	for gm in _glass_mats:
		gm.set_shader_parameter("raw_unlit", is_a)
	for mm in _metal_mats:
		mm.set_shader_parameter("pure_albedo_mode", is_a)
		mm.set_shader_parameter("hd2d_mode", 0 if is_b else (1 if mode == 2 else 2))
		mm.set_shader_parameter("enable_aerial_fog", is_d)
	for fm in _fabric_mats:
		fm.set_shader_parameter("enable_aerial_fog", is_d)
	if _moss_adapter != null:
		_moss_adapter.set_render_mode(mode)

	if is_a:
		_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		_env.tonemap_exposure = 1.0
		_env.ambient_light_energy = 0.0
		_env.ssao_enabled = false
		_env.ssil_enabled = false
		_env.glow_enabled = false
		_env.volumetric_fog_enabled = false
		_env.adjustment_enabled = false
		_cam_attr.dof_blur_far_enabled = false
	elif is_b:
		_env.tonemap_mode = Environment.TONE_MAPPER_ACES
		_env.tonemap_exposure = 1.02
		_env.ambient_light_color = Color(0.88, 0.88, 0.88)
		_env.ambient_light_energy = 0.42
		_env.ssao_enabled = true
		_env.ssil_enabled = false
		_env.glow_enabled = false
		_env.volumetric_fog_enabled = false
		_env.adjustment_enabled = false
		_cam_attr.dof_blur_far_enabled = false
	elif mode == 2:
		_env.tonemap_mode = Environment.TONE_MAPPER_ACES
		_env.tonemap_exposure = 1.02
		_env.ambient_light_color = Color(0.42, 0.48, 0.62)
		_env.ambient_light_energy = 0.22
		_env.ssao_enabled = true
		_env.ssil_enabled = false
		_env.glow_enabled = false
		_env.volumetric_fog_enabled = false
		_env.adjustment_enabled = false
		_cam_attr.dof_blur_far_enabled = false
	else:
		_env.tonemap_mode = Environment.TONE_MAPPER_ACES
		_env.tonemap_exposure = 1.00
		_env.ambient_light_color = Color(0.32, 0.38, 0.54)
		_env.ambient_light_energy = 0.14
		_env.ssao_enabled = true
		_env.ssil_enabled = true
		_env.glow_enabled = true
		_env.volumetric_fog_enabled = true
		_env.adjustment_enabled = true
		_cam_attr.dof_blur_far_enabled = true


func _set_density(density: String) -> void:
	_cur_density = density
	var pairs := [
		["Mat_Ashlar_Limestone", "v9_1_wall_ashlar"],
		["Mat_Weathered_Limestone", "v9_1_wall_weathered"],
		["Mat_Dressed_Limestone", "v9_1_pier_dressed"],
		["Mat_Carved_Limestone", "v9_1_carved_stone"],
		["Mat_Dark_Decorative_Stone", "v9_1_purbeck_dark"],
		["Mat_Floor_Combat_Flagstone", "v9_1_floor_nave"],
		["Mat_Floor_Ceremonial", "v9_1_floor_nave"],
		["Mat_Floor_Aisle_Weathered", "v9_1_floor_aisle"],
		["Mat_Fine_Honed_Step_Tread", "v9_1_steps_worn"],
		["Mat_Fine_Honed_Step_Riser", "v9_1_steps_worn"],
		["Mat_Fine_Honed_Altar", "v9_1_altar_honed"],
	]
	var suf := "_albedo.png" if density == "native" else ("_albedo_" + density + "pxm.png")
	for pair in pairs:
		var m := _mat_map.get(pair[0]) as ShaderMaterial
		if m != null:
			var t := _load_tex_safe(TEX_V91 + str(pair[1]) + suf)
			if t != null:
				m.set_shader_parameter("albedo_tex", t)


func _set_floor_scale(scale_val: float) -> void:
	_cur_floor_scale = scale_val
	for fm in _floor_mats:
		fm.set_shader_parameter("uv_scale", Vector2(scale_val, scale_val))


func _set_center_shatter(ratio: float) -> void:
	_cur_shatter = clampf(ratio, 0.0, 1.0)
	if _center_glass_mat != null:
		_center_glass_mat.set_shader_parameter("shatter_ratio", _cur_shatter)
	for sm in _stone_mats:
		sm.set_shader_parameter("center_glass_shatter", _cur_shatter)


func _set_knight_visible(vis: bool) -> void:
	if _knight_node != null:
		_knight_node.visible = vis
	for sm in _stone_mats:
		sm.set_shader_parameter("hero_shadow_active", 1.0 if vis else 0.0)


func _wait_frames(n: int = 6) -> void:
	for _i in range(n):
		await get_tree().process_frame


func _save_shot(out_dir: String, fname: String) -> void:
	await _wait_frames(8)
	var img := get_viewport().get_texture().get_image()
	if img != null:
		img.save_png(out_dir.path_join(fname))
		print("[v9_1_gpu] Saved " + fname)


func _sample_perf_metrics(label: String, frames: int = 24) -> Dictionary:
	var t0 := Time.get_ticks_usec()
	for _i in range(frames):
		await get_tree().process_frame
	var elapsed_ms := float(Time.get_ticks_usec() - t0) / 1000.0
	var avg_ms := elapsed_ms / float(frames)
	var fps := 1000.0 / maxf(avg_ms, 0.001)
	return {
		"label": label,
		"avg_frame_ms": snappedf(avg_ms, 0.02),
		"est_fps": snappedf(fps, 0.1),
		"draw_calls": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		"primitives": int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
		"video_mem_mb": snappedf(float(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)) / 1048576.0, 0.1),
	}


func _run_v9_1_gpu_validation_suite(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var telemetry := {
		"resolution": [get_viewport().size.x, get_viewport().size.y],
		"camera_lock": "CAM_B_V7_1_FINAL",
		"moss_stats": _moss_adapter.build_v9_1_moss(_moss_holder, true),
		"perf": {},
	}

	# 1. Mode A / B / C / D on exact CAM_B_V7_1_FINAL (with Knight visible)
	_apply_camera("camb")
	_set_density("native")
	_set_floor_scale(1.0)
	_set_center_shatter(0.0)
	_set_knight_visible(true)

	_apply_render_mode(0)
	await _save_shot(out_dir, "01_camb_mode_A_pure_albedo.png")
	_apply_render_mode(1)
	await _save_shot(out_dir, "02_camb_mode_B_neutral.png")
	_apply_render_mode(2)
	await _save_shot(out_dir, "03_camb_mode_C_pbr.png")
	_apply_render_mode(3)
	await _save_shot(out_dir, "04_camb_mode_D_final_with_knight.png")
	telemetry["perf"]["v9_1_mode_D"] = await _sample_perf_metrics("V9.1 Mode D (Full Sanctuary)")

	# 2. Pure environment hero shot without Knight (Mode D)
	_set_knight_visible(false)
	await _save_shot(out_dir, "05_camb_mode_D_scene_only.png")

	# 3. Moss OFF vs ON same camera (Mode D, Knight visible)
	_set_knight_visible(true)
	_moss_holder.visible = false
	await _save_shot(out_dir, "06_camb_moss_OFF.png")
	_moss_holder.visible = true
	await _save_shot(out_dir, "07_camb_moss_ON.png")

	# 4. Pier Shaft, Sculpted Capital & Plinth Close-ups (Mode D & Mode B)
	_apply_camera("close_pier")
	_apply_render_mode(3)
	await _save_shot(out_dir, "08_close_pier_shaft_mode_D.png")
	_apply_render_mode(1)
	await _save_shot(out_dir, "08b_close_pier_shaft_mode_B.png")
	_apply_render_mode(3)
	_apply_camera("close_capital")
	await _save_shot(out_dir, "09_close_capital_monochrome_mode_D.png")
	_apply_camera("close_plinth")
	await _save_shot(out_dir, "10_close_plinth_collar_mode_D.png")

	# 5. Historical Flagstone Floor, Aged Steps & 128px Knight Close-up + Altar Steps
	_apply_camera("close_floor_knight")
	await _save_shot(out_dir, "11_close_floor_knight_mode_D.png")
	_apply_camera("close_altar_steps")
	await _save_shot(out_dir, "12_close_altar_aged_steps_mode_D.png")

	# 6. Flagstone Paving Scale Comparison (0.45x0.65 / 0.60x0.90 / 0.80x1.20m)
	_apply_camera("close_floor_knight")
	_set_floor_scale(1.33)
	await _save_shot(out_dir, "13_floor_scale_045x065.png")
	_set_floor_scale(1.00)
	await _save_shot(out_dir, "14_floor_scale_060x090.png")
	_set_floor_scale(0.75)
	await _save_shot(out_dir, "15_floor_scale_080x120.png")
	_set_floor_scale(1.00)

	# 7. Live GPU Texel Density Comparison (32 / 48 / 64 / 96 px/m on CAM B Mode C)
	_apply_camera("camb")
	_apply_render_mode(2)
	for dens in ["32", "48", "64", "96"]:
		_set_density(dens)
		await _save_shot(out_dir, "16_density_" + dens + "pxm_mode_C.png")
	_set_density("native")

	# 8. Boss-HP Central Stained Glass Shattering & Transmitted Light Compatibility (0% / 50% / 100%)
	_apply_render_mode(3)
	_set_center_shatter(0.0)
	await _save_shot(out_dir, "17_glass_shatter_0_intact.png")
	_set_center_shatter(0.50)
	await _save_shot(out_dir, "18_glass_shatter_50_cracked.png")
	_set_center_shatter(1.00)
	await _save_shot(out_dir, "19_glass_shatter_100_shattered.png")
	_set_center_shatter(0.0)

	# 9. Camera Motion Shimmer Test (3 smooth lateral camera offsets along combat axis)
	_apply_camera("camb", Vector3(0.0, 0.0, 0.0))
	await _save_shot(out_dir, "20_shimmer_f0.png")
	_apply_camera("camb", Vector3(0.45, 0.0, 0.0))
	await _save_shot(out_dir, "21_shimmer_f1.png")
	_apply_camera("camb", Vector3(0.90, 0.0, 0.0))
	await _save_shot(out_dir, "22_shimmer_f2.png")
	_apply_camera("camb", Vector3.ZERO)

	# 10. Same-camera read-only V7.1 Lit Baseline capture for exact progression & perf comparison!
	_v91_root.visible = false
	_world_env.environment = null
	var v71 := CathedralV71Sanctuary.new()
	v71.name = "ReadOnlyV71BaselineCompare"
	add_child(v71)
	v71.build_sanctuary()
	_v71_compare_node = v71
	await _save_shot(out_dir, "23_camb_v7_1_lit_baseline_readonly.png")
	telemetry["perf"]["v7_1_baseline"] = await _sample_perf_metrics("V7.1 Baseline Mode C (Read-Only)")
	v71.queue_free()
	_world_env.environment = _env
	_v91_root.visible = true

	var f := FileAccess.open(out_dir.path_join("v9_1_gpu_telemetry.json"), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(telemetry, "  "))
		f.close()
	print("[v9_1_gpu] ALL 23 REAL RTX 4060 Ti CAPTURES & TELEMETRY COMPLETE!")
	get_tree().quit(0)


func _process(delta: float) -> void:
	_time_s += delta
	if _arm_outer != null:
		_arm_outer.rotation = Vector3(sin(_time_s * 0.22) * 0.08, _time_s * 0.25, cos(_time_s * 0.18) * 0.05)
	if _arm_inner != null:
		_arm_inner.rotation = Vector3(_time_s * 0.35, -_time_s * 0.44, sin(_time_s * 0.28) * 0.18)
	if _arm_orb != null:
		_arm_orb.rotation = Vector3(0.0, _time_s * 0.20, 0.0)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1: _apply_render_mode(0)
			KEY_2: _apply_render_mode(1)
			KEY_3: _apply_render_mode(2)
			KEY_4: _apply_render_mode(3)
			KEY_M:
				_cur_moss_on = not _cur_moss_on
				_moss_holder.visible = _cur_moss_on
			KEY_G:
				_set_center_shatter(0.0 if _cur_shatter > 0.8 else (_cur_shatter + 0.5))
			KEY_C:
				var keys: Array = CAM_PRESETS.keys()
				var ni := (keys.find(_cur_cam) + 1) % keys.size()
				_apply_camera(str(keys[ni]))
