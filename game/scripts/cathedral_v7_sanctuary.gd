extends Node3D
## Cathedral HD-2D V7 — Art Direction Polish, Independent Craft Materials, HD-2D A/B/C Rendering & Fixed-Camera Combat Integration
## STRICT ISOLATION: Never overwrites V3/V4/V6 baselines or formal test_chamber.tscn!
##
## Interactive Keys:
##   A/D/W/S : Move 2D Hero across lighting zones
##   1 / 2 / 3 : Cycle Fixed Camera Hero Screen-Height Ratios (11.8% Baseline / 15% Medium / 18% Action)
##   F1 : Cycle HD-2D Render Candidates (A: V6 PBR Baseline / B: Artistic HD-2D / C: HD-2D + Diorama Grade)
##   F2 : Toggle ALL Post-Processing OFF (DOF/Fog/Bloom/Grading OFF)
##   F3 : Toggle Pure Albedo Audit Mode

const TEX_V7 := "res://assets/textures/cathedral_v7/"
const TEX_V6 := "res://assets/textures/cathedral_v6/"
const TEX_V4 := "res://assets/textures/benchmark_v4/"
const TEX_V2 := "res://assets/textures/cathedral_v2/"
const MOD_V7 := "res://assets/models/cathedral_v7/"
const MOD_V6 := "res://assets/models/cathedral_v6/"
const MOD_V4 := "res://assets/models/benchmark_v4/"
const HERO_SHEET_DIR := "res://assets/sprites/hero/"
const BOSS_SHEET_DIR := "res://assets/sprites/boss/"

const BAY_ZS := [-13.80, -6.30, 1.20, 8.70, 16.20, 23.70, 31.20]
const NAVE_PIER_X := 15.20
const SUN_DIR := Vector3(-0.070, -0.520, 0.851)
const GLASS_PLANE_Z := -16.44

# 3 Fixed-Camera Candidate Ratios (Section 7 — Baseline untouched ~11.7%, Medium ~15.0%, Action ~18.0%!)
const CAM_PRESETS := {
	"11_8pct_baseline": {"pos": Vector3(0.0, 5.10, 35.6), "tgt": Vector3(0.0, 9.25, -6.0), "fov": 41.0},
	"15pct_medium":     {"pos": Vector3(0.0, 4.45, 30.2), "tgt": Vector3(0.0, 6.95, -3.5), "fov": 40.0},
	"18pct_action":     {"pos": Vector3(0.0, 3.85, 26.8), "tgt": Vector3(0.0, 5.65, -2.5), "fov": 39.5},
}

var _world_env: WorldEnvironment
var _env: Environment
var _cam_attr: CameraAttributesPractical
var _cam: Camera3D

# Layered V7 Lighting Rig (Section 4)
var _cool_fill_dir: DirectionalLight3D
var _clerestory_sun: SpotLight3D
var _triptych_spot: SpotLight3D
var _aisle_rim_l: SpotLight3D
var _aisle_rim_r: SpotLight3D
var _right_pier_rim: SpotLight3D
var _armillary_arcane_light: OmniLight3D
var _combat_clarity_fill: OmniLight3D
var _violet_bounce_l: OmniLight3D
var _violet_bounce_r: OmniLight3D
var _candle_lights: Array[OmniLight3D] = []
var _candle_base_e: Array[float] = []
var _candle_flames: Array[MeshInstance3D] = []
var _candle_flame_mats: Array[ShaderMaterial] = []
var _candle_base_y: Array[float] = []
var _hero_bounce_light: OmniLight3D

# Material registries
var _stone_mats: Array[ShaderMaterial] = []
var _metal_mats: Array[ShaderMaterial] = []
var _fabric_mats: Array[ShaderMaterial] = []
var _moss_mats: Array[ShaderMaterial] = []
var _foliage_mats: Array[ShaderMaterial] = []
var _glass_mats: Array[ShaderMaterial] = []
var _sprite_mats: Array[ShaderMaterial] = []
var _std_mats_audit: Array[Dictionary] = []
var _beam_nodes: Array[Node3D] = []
var _beam_mats: Array[ShaderMaterial] = []
var _dust_mats: Array[ShaderMaterial] = []
var _dust_motes: Array[Dictionary] = []
var _orb_mat: ShaderMaterial
var _mat_map := {}

# Animated Armillary pivots
var _arm_outer_ring: Node3D
var _arm_inner_ring: Node3D
var _arm_star_orb: Node3D

# Real Combat Animated 2D Cast (Hero 11x19 sheet + Boss 12x10 sheet + Parry/Forge Combat VFX!)
var _hero_root: Node3D
var _hero_quad: MeshInstance3D
var _hero_mat: ShaderMaterial
var _hero_pos := Vector3(-5.20, 0.0, 9.20)
var _hero_anim_row := 0
var _hero_anim_frame := 0

var _boss_root: Node3D
var _boss_quad: MeshInstance3D
var _boss_mat: ShaderMaterial
var _boss_pos := Vector3(4.80, 0.0, 8.20)
var _boss_anim_row := 0
var _boss_anim_frame := 0

# Real-time Combat Clash / Perfect Parry & Weapon Forge VFX nodes (pixel-coherent!) + Ground Contact Shadows!
var _parry_flash_quad: MeshInstance3D
var _parry_flash_mat: ShaderMaterial
var _parry_light: OmniLight3D
var _forge_aura_quad: MeshInstance3D
var _forge_aura_mat: ShaderMaterial
var _hero_contact_shadow: MeshInstance3D
var _boss_contact_shadow: MeshInstance3D

var _proj_img_l: Image
var _proj_img_c: Image
var _proj_img_r: Image

var _time_s := 0.0
var _hd2d_mode := 2        # 0=Candidate A (V6 PBR), 1=Candidate B (Artistic HD-2D), 2=Candidate C (HD-2D + Diorama Grade)
var _pure_albedo := false
var _all_post_off := false
var _cam_preset_idx := 0
var _batch_running := false


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.06, 0.08, 0.13))
	_build_environment()
	_load_projection_images()
	_build_materials()
	_assemble_cathedral_architecture()
	_build_exterior_twilight_world()
	_build_expanded_moss_overlays()
	_build_ecclesiastical_props_and_banners()
	_build_organic_hanging_vines()
	_build_calibrated_beams_and_dust()
	_build_v7_lighting()
	_build_combat_cast_and_vfx()
	_build_camera()
	_apply_cam_preset("11_8pct_baseline", true)
	_apply_render_candidate(2)
	_sync_character_lighting()

	var batch_dir := OS.get_environment("CD_V7_BATCH_DIR")
	if not batch_dir.is_empty():
		_batch_running = true
		call_deferred("_run_v7_acceptance_suite", batch_dir)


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
	_world_env = WorldEnvironment.new()
	_env = Environment.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.09, 0.13, 0.24)
	sky_mat.sky_horizon_color = Color(0.32, 0.36, 0.48)
	sky_mat.sky_curve = 0.28
	sky_mat.ground_bottom_color = Color(0.10, 0.12, 0.18)
	sky_mat.ground_horizon_color = Color(0.24, 0.28, 0.38)
	sky_mat.ground_curve = 0.24
	var sky := Sky.new()
	sky.sky_material = sky_mat
	_env.background_mode = Environment.BG_SKY
	_env.sky = sky

	# Cool deep blue-slate ambient fill (ZERO uniform grey or purple wash!)
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color(0.34, 0.42, 0.58)
	_env.ambient_light_energy = 0.20
	_env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED

	_env.tonemap_mode = Environment.TONE_MAPPER_ACES
	_env.tonemap_exposure = 1.04
	_env.tonemap_white = 5.6

	# Architectural contact SSAO grounding plinths, hollow prie-dieu legs, steps & blind arches
	_env.ssao_enabled = true
	_env.ssao_radius = 2.00
	_env.ssao_intensity = 1.65
	_env.ssao_power = 1.38
	_env.ssao_detail = 0.74

	# Restrained indirect bounce preserving deep side-aisle contrast
	_env.ssil_enabled = true
	_env.ssil_radius = 5.2
	_env.ssil_intensity = 0.42
	_env.ssil_sharpness = 0.90
	_env.ssil_normal_rejection = 0.85

	# Selective restrained Glow ONLY on candle flame cores & parry flashes (NEVER hazy!)
	_env.glow_enabled = true
	_env.glow_normalized = true
	_env.glow_intensity = 0.18
	_env.glow_strength = 0.48
	_env.glow_bloom = 0.032
	_env.glow_hdr_threshold = 1.18
	_env.glow_hdr_scale = 1.36
	_env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT

	# Subtle calibrated neutral-cool Volumetric Fog (never milky over stained glass!)
	_env.volumetric_fog_enabled = true
	_env.volumetric_fog_density = 0.0016
	_env.volumetric_fog_albedo = Color(0.52, 0.58, 0.72)
	_env.volumetric_fog_emission = Color(0.028, 0.034, 0.056)
	_env.volumetric_fog_emission_energy = 0.12
	_env.volumetric_fog_anisotropy = 0.72
	_env.volumetric_fog_length = 84.0
	_env.volumetric_fog_sky_affect = 0.10

	# Refined HD-2D filmic color grading (Candidate C — subtle richness without tinting stone!)
	_env.adjustment_enabled = true
	_env.adjustment_brightness = 1.00
	_env.adjustment_contrast = 1.06
	_env.adjustment_saturation = 1.05

	# Non-combat Miniature Diorama DOF (Candidate C ONLY — 100% combat arena & central Sun-Eye glass stay RAZOR SHARP!)
	_cam_attr = CameraAttributesPractical.new()
	_cam_attr.dof_blur_far_enabled = true
	_cam_attr.dof_blur_far_distance = 55.0
	_cam_attr.dof_blur_far_transition = 28.0
	_cam_attr.dof_blur_near_enabled = false
	_cam_attr.dof_blur_amount = 0.018

	_world_env.environment = _env
	_world_env.camera_attributes = _cam_attr
	add_child(_world_env)


func _make_v7_stone(dir_p: String, prefix: String, sz: float, n_depth: float, gain: float, tint: Color,
					r_min: float, r_max: float, spec: float, recv_proj: bool,
					proj_str: float = 0.0, vault_dark: float = 0.24, apse_dim: float = 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v7_stone.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex(dir_p + prefix + "_albedo.png"))
	m.set_shader_parameter("normal_tex", _load_tex(dir_p + prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex(dir_p + prefix + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _load_tex(dir_p + prefix + "_ao.png"))
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("pixel_sharpness", 0.88)
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("normal_depth", n_depth)
	m.set_shader_parameter("rough_min", r_min)
	m.set_shader_parameter("rough_max", r_max)
	m.set_shader_parameter("specular_level", spec)
	m.set_shader_parameter("ao_strength", 0.48)
	m.set_shader_parameter("macro_weather_amp", 0.045)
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
	m.set_shader_parameter("hero_world_pos", _hero_pos)
	m.set_shader_parameter("hero_shadow_active", 1.0)
	m.set_shader_parameter("boss_world_pos", _boss_pos)
	m.set_shader_parameter("boss_shadow_active", 1.0)
	m.set_shader_parameter("enable_aerial_fog", true)
	m.set_shader_parameter("violet_accent_strength", 0.55)
	_stone_mats.append(m)
	return m


func _make_v7_metal(alb_path: String, v4_prefix: String, sz: float, uv_s: float = 1.0,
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


func _make_v7_fabric(prefix: String, sway_amp: float = 0.0, sway_phase: float = 0.0) -> ShaderMaterial:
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


func _make_v7_glass(tag: String, intensity: float) -> ShaderMaterial:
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


func _make_v7_moss_mat(moss_id: String, gain: float = 1.00, tint: Color = Color(0.95, 1.00, 0.92)) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v6_moss_decal.gdshader") as Shader
	m.set_shader_parameter("moss_rgba", _load_tex(TEX_V6 + "v6_" + moss_id + "_rgba.png"))
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("moss_tint", tint)
	m.set_shader_parameter("enable_aerial_fog", true)
	_moss_mats.append(m)
	return m


func _register_std_mat(m: StandardMaterial3D, base_emis: bool, base_emis_e: float) -> StandardMaterial3D:
	_std_mats_audit.append({"mat": m, "emis": base_emis, "emis_e": base_emis_e})
	return m


func _build_materials() -> void:
	# 1. Walls: Approved V5 Wall A v2 (main) & Wall B (weathered side aisles)
	_mat_map["Mat_Wall_Main"]        = _make_v7_stone(TEX_V6, "v6_wall_main",         384.0, 0.34, 1.00, Color(0.99, 1.00, 1.00), 0.80, 0.95, 0.10, false, 0.0,  0.28, 0.14)
	_mat_map["Mat_Wall_Weathered"]   = _make_v7_stone(TEX_V6, "v6_wall_weathered",    384.0, 0.38, 0.98, Color(0.98, 0.99, 1.00), 0.82, 0.96, 0.09, false, 0.0,  0.28, 0.12)

	# 2. FIVE BRAND-NEW INDEPENDENT V7 ART MASTERS (ZERO shared brick layout!)
	_mat_map["Mat_Column_Stone"]     = _make_v7_stone(TEX_V7, "v7_column_limestone",  384.0, 0.30, 0.96, Color(0.98, 0.99, 1.00), 0.84, 0.96, 0.08, true,  0.48, 0.18, 0.10)
	_mat_map["Mat_Carved_Stone"]     = _make_v7_stone(TEX_V7, "v7_carved_limestone",  384.0, 0.34, 1.00, Color(1.00, 0.99, 0.98), 0.80, 0.94, 0.10, true,  2.40, 0.20, 0.08)
	_mat_map["Mat_Step_Tread"]       = _make_v7_stone(TEX_V7, "v7_worn_stair_stone",  384.0, 0.30, 1.02, Color(1.00, 0.99, 0.98), 0.72, 0.92, 0.15, true,  3.80, 0.0,  0.0)
	_mat_map["Mat_Step_Riser"]       = _make_v7_stone(TEX_V7, "v7_worn_stair_stone",  384.0, 0.32, 0.86, Color(0.95, 0.97, 0.99), 0.84, 0.96, 0.08, false, 0.0,  0.0,  0.0)
	_mat_map["Mat_Hero_Altar_Stone"] = _make_v7_stone(TEX_V7, "v7_hero_altar_stone",  384.0, 0.32, 1.02, Color(1.00, 0.99, 0.97), 0.74, 0.92, 0.14, true,  2.20, 0.0,  0.0)
	_mat_map["Mat_Wood_Oak"]         = _make_v7_stone(TEX_V7, "v7_antique_oak",       384.0, 0.32, 1.08, Color(1.00, 0.97, 0.93), 0.72, 0.90, 0.14, false, 0.0,  0.0,  0.0)

	# 3. 6-Zone Cathedral Floor Suite (Floor B v2, Floor C v2, Calm Combat, 8.8m Sun-Eye Medallion)
	_mat_map["Mat_Floor_Ceremonial"] = _make_v7_stone(TEX_V6, "v6_floor_ceremonial",  384.0, 0.32, 1.00, Color(1.00, 0.99, 0.98), 0.72, 0.94, 0.14, true,  4.40, 0.0,  0.0)
	_mat_map["Mat_Floor_Slate"]      = _make_v7_stone(TEX_V6, "v6_floor_slate",       384.0, 0.30, 0.96, Color(0.98, 0.99, 1.00), 0.76, 0.95, 0.13, true,  2.80, 0.0,  0.0)
	_mat_map["Mat_Floor_Combat"]     = _make_v7_stone(TEX_V6, "v6_floor_combat_calm", 384.0, 0.24, 1.00, Color(0.99, 0.99, 1.00), 0.75, 0.93, 0.13, true,  4.80, 0.0,  0.0)
	_mat_map["Mat_Floor_Medallion"]  = _make_v7_stone(TEX_V6, "v6_floor_medallion",   512.0, 0.32, 1.03, Color(1.00, 0.99, 0.97), 0.72, 0.94, 0.15, true,  4.30, 0.0,  0.0)

	# 4. Authentic Antique Yellow-Brass & Olive-Verdigris Oxidized Bronze (ZERO rose-gold!)
	_mat_map["Mat_Antique_Gold"]     = _make_v7_metal(TEX_V7 + "v7_antique_brass_albedo.png",   "antique_brass",   256.0, 1.0,  Color(0.95, 0.98, 0.84), 1.04, 0.14)
	_mat_map["Mat_Wrought_Iron"]     = _make_v7_metal(TEX_V7 + "v7_antique_brass_albedo.png",   "antique_brass",   256.0, 0.25, Color(0.40, 0.44, 0.48), 0.82, 0.07)
	_mat_map["Mat_Armillary_Atlas"]  = _make_v7_metal(TEX_V7 + "v7_armillary_atlas_albedo.png", "armillary_atlas", 512.0, 1.0,  Color(0.96, 0.99, 0.84), 1.12, 0.18)

	# 5. Jewel-Tone Stained Glass (100% clear of upper-right volumetric washout!)
	_mat_map["Mat_Glass_Center"]     = _make_v7_glass("center", 1.56)
	_mat_map["Mat_Glass_Left"]       = _make_v7_glass("left",   1.38)
	_mat_map["Mat_Glass_Right"]      = _make_v7_glass("right",  1.38)

	# 6. Deep Royal Ecclesiastical Purple Velvet Banners & Altar Runners
	_mat_map["Mat_Banner_Cloth"]     = _make_v7_fabric("sacred_banner", 0.048, 0.0)
	_mat_map["Mat_Altar_Cloth"]      = _make_v7_fabric("altar_cloth",   0.005, 0.6)

	# 7. Abyssal Starfield Crystal Orb inside the Armillary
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
	_mat_map["Mat_Parchment"] = _register_std_mat(parch_m, false, 0.0)

	var wax_m := StandardMaterial3D.new()
	wax_m.albedo_color = Color(0.76, 0.70, 0.56)
	wax_m.roughness = 0.76
	wax_m.emission_enabled = true
	wax_m.emission = Color(1.0, 0.64, 0.24)
	wax_m.emission_energy_multiplier = 0.12
	_mat_map["Mat_Wax_Candle"] = _register_std_mat(wax_m, true, 0.12)

	var ember_m := StandardMaterial3D.new()
	ember_m.albedo_color = Color(0.45, 0.16, 0.08)
	ember_m.roughness = 0.85
	ember_m.emission_enabled = true
	ember_m.emission = Color(1.0, 0.44, 0.12)
	ember_m.emission_energy_multiplier = 2.4
	_mat_map["Mat_Censer_Ember"] = _register_std_mat(ember_m, true, 2.4)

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
	# Reuses V6 architectural layout (ZERO pointless geometry churn!) mapped to our 5 brand-new V7 independent materials!
	_spawn_glb(MOD_V6, "v6_apse_and_arches.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "ApseAndArchesV7"
	_spawn_glb(MOD_V6, "v6_ribbed_vault.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "RibbedVaultV7"
	_spawn_glb(MOD_V6, "v6_distant_spires.glb", Vector3.ZERO, 0.0, Vector3.ONE, false).name = "DistantSpiresV7"
	_spawn_glb(MOD_V6, "v6_floor_and_dais.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "FloorAndDaisV7"

	var piers_root := Node3D.new()
	piers_root.name = "CompoundPiersV7"
	add_child(piers_root)
	for sx in [-1.0, 1.0]:
		for bz in BAY_ZS:
			var p := _spawn_glb(MOD_V6, "v6_clustered_pier.glb", Vector3(sx * NAVE_PIER_X, 0.0, bz), 0.0, Vector3.ONE, true)
			p.reparent(piers_root)

	# Dedicated V7 Hero Altar (mapped to Mat_Hero_Altar_Stone!) + Split Rotating Armillary Sphere!
	_spawn_glb(MOD_V7, "v7_hero_altar.glb", Vector3(0.0, 1.00, -2.20), 0.0, Vector3.ONE, true).name = "HeroAltarV7"
	var arm := _spawn_glb(MOD_V6, "v6_armillary_animated.glb", Vector3(0.0, 2.97, -2.20), 0.0, Vector3.ONE, true)
	arm.name = "HeroArmillaryV7"
	_arm_outer_ring = arm.find_child("Armillary_OuterRing", true, false) as Node3D
	_arm_inner_ring = arm.find_child("Armillary_InnerRing", true, false) as Node3D
	_arm_star_orb = arm.find_child("Armillary_StarOrb", true, false) as Node3D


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
		sm.albedo_color = Color(0.56, 0.64, 0.82)
		mi.material_override = sm
		add_child(mi)


func _spawn_moss_patch(moss_id: String, pos: Vector3, sz: Vector2, rot_deg: Vector3,
					   flip_x: bool = false, gain: float = 1.00) -> void:
	var mi := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = sz
	mi.mesh = qm
	mi.position = pos
	mi.rotation_degrees = rot_deg
	var mat := _make_v7_moss_mat(moss_id, gain)
	mat.set_shader_parameter("flip_x", flip_x)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _build_expanded_moss_overlays() -> void:
	# Section 5: Expanded 1.5x-2.5x multi-scale organic moss colonies spanning multiple masonry blocks!
	# Clearly readable at final fixed gameplay camera distance, anchored strictly to real damp architectural seams!
	var moss_root := Node3D.new()
	moss_root.name = "ExpandedMossColoniesV7"
	add_child(moss_root)

	# 1. Back Apse Wall: Broad spanning colonies, dramatic 3-4.5m vertical sill moisture cascades & lush wall-base mounds!
	_spawn_moss_patch("moss_07_vertical_sill",   Vector3(-11.40, 2.55, -13.90), Vector2(3.10, 4.45), Vector3(0, 0, 0), false, 1.02)
	_spawn_moss_patch("moss_08_vertical_corner", Vector3(  8.85, 2.75, -13.90), Vector2(2.65, 4.30), Vector3(0, 0, 0), true,  1.00)
	_spawn_moss_patch("moss_07_vertical_sill",   Vector3( -3.65, 2.45, -13.90), Vector2(2.55, 3.80), Vector3(0, 0, 0), false, 1.00)
	_spawn_moss_patch("moss_01_clump_large",     Vector3(-13.85, 5.10, -13.94), Vector2(3.25, 3.15), Vector3(0, 0, 0), false, 0.98)
	_spawn_moss_patch("moss_02_clump_medium",    Vector3( 13.45, 5.45, -13.94), Vector2(2.90, 2.45), Vector3(0, 0, 0), true,  0.96)
	_spawn_moss_patch("moss_05_seam_horiz",      Vector3(  3.55, 3.55, -13.88), Vector2(3.35, 1.15), Vector3(0, 0, 0), true,  1.00)
	_spawn_moss_patch("moss_05_seam_horiz",      Vector3( -8.10, 3.60, -13.88), Vector2(3.45, 1.20), Vector3(0, 0, 0), false, 1.00)
	_spawn_moss_patch("moss_03_wall_base",       Vector3(-13.10, 1.08, -13.84), Vector2(4.50, 2.35), Vector3(0, 0, 0), false, 1.00)
	_spawn_moss_patch("moss_03_wall_base",       Vector3( 12.60, 1.05, -13.84), Vector2(4.20, 2.20), Vector3(0, 0, 0), true,  0.98)

	# 2. Expanded Foreground & Midground Pier Plinth Cushions & Flush Climbing Stone-Seam Colonies!
	#    Pressed flush onto stone plinth bevels & lower shafts + spreading floor skirts (ZERO upright shrub silhouette!)
	var pier_moss := [
		["moss_03_wall_base",    Vector3(-14.24, 0.56, 17.02), Vector2(2.35, 1.15), Vector3(0,  45, 0), false, 1.04],
		["moss_03_wall_base",    Vector3(-14.08, 0.52, 16.20), Vector2(2.65, 1.12), Vector3(0,  90, 0), false, 1.02],
		["moss_05_seam_horiz",   Vector3(-14.26, 1.52, 17.00), Vector2(1.95, 0.62), Vector3(0,  45, 0), false, 1.00],
		["moss_03_wall_base",    Vector3( 14.24, 0.54, 17.02), Vector2(2.25, 1.12), Vector3(0, -45, 0), true,  1.04],
		["moss_03_wall_base",    Vector3( 14.08, 0.50, 16.20), Vector2(2.55, 1.10), Vector3(0, -90, 0), true,  1.02],
		# Midground piers (Z = 8.70 & Z = 1.20) — flush creeping cushions along plinths & mortar collars
		["moss_03_wall_base",    Vector3(-14.08, 0.58,  8.70), Vector2(2.85, 1.22), Vector3(0,  90, 0), false, 1.02],
		["moss_05_seam_horiz",   Vector3(-14.26, 1.56,  9.48), Vector2(2.05, 0.68), Vector3(0,  45, 0), false, 1.00],
		["moss_03_wall_base",    Vector3( 14.24, 0.58,  9.48), Vector2(2.45, 1.18), Vector3(0, -45, 0), true,  1.02],
		["moss_03_wall_base",    Vector3( 14.08, 0.56,  8.70), Vector2(2.75, 1.18), Vector3(0, -90, 0), true,  1.00],
		["moss_03_wall_base",    Vector3(-14.08, 0.58,  1.20), Vector2(2.75, 1.20), Vector3(0,  90, 0), true,  1.00],
		["moss_03_wall_base",    Vector3( 14.24, 0.58,  2.02), Vector2(2.35, 1.15), Vector3(0, -45, 0), false, 1.00],
		["moss_08_vertical_corner", Vector3(-14.28, 4.10, -6.30), Vector2(1.85, 3.85), Vector3(0, 90, 0), false, 0.98],
		["moss_08_vertical_corner", Vector3( 14.28, 3.60, -6.30), Vector2(1.70, 3.40), Vector3(0, -90, 0), true, 0.98],
	]
	for pm in pier_moss:
		_spawn_moss_patch(pm[0], pm[1], pm[2], pm[3], pm[4], pm[5])

	# 3. Dais Step-Edge, Foreground Curb & Damp Floor-Margin Moss Colonies (wide creeping stone-hugging rugs!)
	var floor_moss := [
		["moss_05_seam_horiz",   Vector3( -9.10, 0.025,  1.96), Vector2(4.20, 1.42), Vector3(-90,   4, 0), false, 1.02],
		["moss_06_seam_corner",  Vector3(  8.85, 0.025,  2.18), Vector2(2.95, 2.65), Vector3(-90, -10, 0), true,  1.02],
		["moss_02_clump_medium", Vector3( -7.35, 0.425,  0.60), Vector2(2.55, 2.05), Vector3(-90,  16, 0), false, 1.00],
		["moss_05_seam_horiz",   Vector3(  6.70, 0.625, -0.04), Vector2(3.25, 1.12), Vector3(-90,  -6, 0), true,  1.00],
		# Foreground broken corner curb creeping moss blankets (low hugging mounds, ZERO upright shrub!)
		["moss_03_wall_base",    Vector3(-10.70, 0.48, 15.26), Vector2(4.10, 1.18), Vector3(  0,   4, 0), false, 1.04],
		["moss_02_clump_medium", Vector3( -8.10, 0.025, 15.10), Vector2(3.10, 2.45), Vector3(-90,  14, 0), false, 1.02],
		["moss_03_wall_base",    Vector3( 11.20, 0.46, 15.26), Vector2(4.00, 1.15), Vector3(  0,  -4, 0), true,  1.02],
		["moss_06_seam_corner",  Vector3(  8.50, 0.025, 14.95), Vector2(2.95, 2.60), Vector3(-90, -22, 0), false, 1.02],
		# Spreading floor-margin colonies hugging outer pier plinth bases
		["moss_01_clump_large",  Vector3(-13.45, 0.025, 10.60), Vector2(3.60, 3.25), Vector3(-90,  22, 0), false, 1.02],
		["moss_02_clump_medium", Vector3( 13.35, 0.025,  7.10), Vector2(3.15, 2.60), Vector3(-90, -16, 0), true,  1.02],
		["moss_01_clump_large",  Vector3(-13.20, 0.025, 16.40), Vector2(3.40, 2.95), Vector3(-90,  12, 0), true,  1.04],
		["moss_01_clump_large",  Vector3( 13.20, 0.025, 16.40), Vector2(3.30, 2.85), Vector3(-90, -14, 0), false, 1.04],
	]
	for fm in floor_moss:
		_spawn_moss_patch(fm[0], fm[1], fm[2], fm[3], fm[4], fm[5])


func _spawn_flame_quad(pos: Vector3, sz: Vector2, idx: int, inten: float = 2.25) -> void:
	var glow_sh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader
	var fm := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = sz
	fm.mesh = qm
	fm.position = pos
	var fmat := ShaderMaterial.new()
	fmat.shader = glow_sh
	fmat.set_shader_parameter("mode", 0)
	fmat.set_shader_parameter("core_color", Color(1.0, 0.96, 0.78))
	fmat.set_shader_parameter("halo_color", Color(1.0, 0.56, 0.16))
	fmat.set_shader_parameter("intensity", inten)
	fmat.set_shader_parameter("phase", float(idx) * 1.43)
	fm.material_override = fmat
	fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(fm)
	_candle_flames.append(fm)
	_candle_flame_mats.append(fmat)
	_candle_base_y.append(pos.y)


func _build_ecclesiastical_props_and_banners() -> void:
	# 1. Four Gothic Candelabras + Rich Warm Golden Candlelight Pools & Soft Contact Glow!
	var cand_specs := [
		[Vector3(-9.60, 0.00,  0.40), 1.46, 28.0, 16.0],
		[Vector3( 9.60, 0.00,  0.40), 1.46, 28.0, 16.0],
		[Vector3(-4.95, 1.00, -2.05), 1.04, 21.0, 12.5],
		[Vector3( 4.95, 1.00, -2.05), 1.04, 21.0, 12.5],
	]
	var flame_arm_x := [0.0, -0.36, 0.36, -0.68, 0.68]
	var flame_arm_y := [3.14, 2.91, 2.89, 2.72, 2.70]
	var f_idx := 0
	for cs in cand_specs:
		var pos: Vector3 = cs[0]
		var sc: float = cs[1]
		_spawn_glb(MOD_V6, "v6_prop_candelabra.glb", pos, 0.0, Vector3.ONE * sc, true).name = "CandelabraV7"
		for k in range(5):
			_spawn_flame_quad(pos + Vector3(flame_arm_x[k] * sc, flame_arm_y[k] * sc, 0.0), Vector2(0.50 * sc, 0.62 * sc), f_idx, 2.25)
			f_idx += 1
		var ol := OmniLight3D.new()
		ol.position = pos + Vector3(0.0, 3.05 * sc, 0.72)
		ol.light_color = Color(1.0, 0.66, 0.24)
		ol.light_energy = cs[2]
		ol.omni_range = cs[3]
		ol.omni_attenuation = 1.78
		ol.light_volumetric_fog_energy = 0.55
		add_child(ol)
		_candle_lights.append(ol)
		_candle_base_e.append(cs[2])

	# 2. Pierced Antique-Bronze Incense Censers flanking dais steps
	for cx in [-6.80, 6.80]:
		var cpos := Vector3(cx, 1.00, -0.95)
		_spawn_glb(MOD_V6, "v6_prop_censer.glb", cpos, 15.0 if cx < 0 else -15.0, Vector3.ONE * 1.15, true).name = "IncenseCenserV7"
		var cl := OmniLight3D.new()
		cl.position = cpos + Vector3(0.0, 1.45, 0.25)
		cl.light_color = Color(1.0, 0.54, 0.18)
		cl.light_energy = 9.0
		cl.omni_range = 7.6
		cl.omni_attenuation = 1.80
		cl.light_volumetric_fog_energy = 0.35
		add_child(cl)
		_candle_lights.append(cl)
		_candle_base_e.append(9.0)

	# 3. UPGRADED V7 Gothic Flying-Buttress Oak Lectern & Illuminated Tomes
	_spawn_glb(MOD_V7, "v7_prop_lectern_tomes.glb", Vector3(-11.80, 0.0, 3.60), 28.0, Vector3.ONE * 1.18, true).name = "ScriptureLecternV7"

	# 4. COMPLETELY REBUILT V7 Hollow-Carved Gothic Oak Prie-Dieu Kneelers!
	#    Dedicated deep-plum woven velvet kneeler cushion (no repeating banner sword emblem!)
	var kneeler_velvet := StandardMaterial3D.new()
	kneeler_velvet.albedo_color = Color(0.28, 0.11, 0.34)
	kneeler_velvet.roughness = 0.86
	kneeler_velvet.metallic = 0.02
	_std_mats_audit.append({"mat": kneeler_velvet, "emis": false})
	_spawn_glb(MOD_V7, "v7_prop_prie_dieu.glb", Vector3(-12.70, 0.0, 10.60),  44.0, Vector3.ONE * 1.15, true, {"Mat_Sacred_Fabric": kneeler_velvet}).name = "PrieDieuLeftV7"
	_spawn_glb(MOD_V7, "v7_prop_prie_dieu.glb", Vector3( 12.70, 0.0, 10.60), -44.0, Vector3.ONE * 1.15, true, {"Mat_Sacred_Fabric": kneeler_velvet}).name = "PrieDieuRightV7"

	# 5. Melted & Extinguished Wax Candle Clusters
	var c_clusters := [
		[Vector3(-3.35, 1.00, -1.25),  12.0, 1.20, true],
		[Vector3( 3.55, 1.00, -1.15), -24.0, 1.15, true],
		[Vector3(-7.95, 0.20,  1.35),  38.0, 1.10, false],
		[Vector3( 8.20, 0.00,  2.05), -42.0, 1.15, true],
		[Vector3(-12.90, 0.00, 15.20), 18.0, 1.25, false],
	]
	for cc in c_clusters:
		_spawn_glb(MOD_V6, "v6_prop_candle_cluster.glb", cc[0], cc[1], Vector3.ONE * cc[2], true).name = "CandleClusterV7"
		if cc[3]:
			_spawn_flame_quad(cc[0] + Vector3(0.0, 0.50 * cc[2], 0.0), Vector2(0.25, 0.32), f_idx, 1.95)
			f_idx += 1
			_spawn_flame_quad(cc[0] + Vector3(0.16 * cc[2], 0.40 * cc[2], 0.05), Vector2(0.21, 0.27), f_idx, 1.75)
			f_idx += 1

	# 6. Weathered Chipped Sun-Eye Stone Relief Stele & Fallen Finial Fragment
	_spawn_glb(MOD_V6, "v6_prop_broken_relief.glb", Vector3(12.25, 0.0, 4.10), -34.0, Vector3.ONE * 1.18, true).name = "BrokenReliefV7"

	# 7. Four Embroidered Deep-Purple Sanctuary Banners
	var ban_specs := [
		[Vector3(-5.90, 15.80, -12.95),   0.0, 1.05, 0.2],
		[Vector3( 5.90, 15.80, -12.95),   0.0, 1.05, 1.9],
		[Vector3(-13.85, 16.50,  1.20),  20.0, 1.18, 3.1],
		[Vector3( 13.85, 16.50,  1.20), -20.0, 1.18, 4.6],
	]
	for bs in ban_specs:
		var bm := _make_v7_fabric("sacred_banner", 0.048, float(bs[3]))
		_spawn_glb(MOD_V4, "v4_sacred_banner.glb", bs[0], float(bs[1]), Vector3.ONE * float(bs[2]), true, {"Mat_Banner_Cloth": bm}).name = "SacredBannerV7"


func _make_tapered_vine_mesh(w: float, h: float, bow_z: float) -> ArrayMesh:
	"""Organic curved & gently tapering hanging vine ribbon (eliminates rectangular sheet look!)."""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nu := 5
	var nv := 8
	for iv in range(nv):
		for iu in range(nu):
			for q in [[iu, iv], [iu + 1, iv], [iu + 1, iv + 1], [iu, iv], [iu + 1, iv + 1], [iu, iv + 1]]:
				var u := float(q[0]) / float(nu)
				var v := float(q[1]) / float(nv)
				# Organic arch-hugging taper at top & graceful natural spread mid-length!
				var width_prof := 0.72 + 0.34 * sin(v * PI) - 0.14 * v * v
				var x := (u - 0.5) * w * width_prof + sin(v * PI * 1.6) * w * 0.06
				var y := (0.5 - v) * h
				var z := sin(u * PI) * bow_z * (0.4 + 0.6 * v) + sin(v * PI * 1.4) * bow_z * 0.35
				st.set_uv(Vector2(u, v))
				st.add_vertex(Vector3(x, y, z))
	st.generate_normals()
	return st.commit()


func _build_organic_hanging_vines() -> void:
	# Asymmetrical, naturally tapered vines emerging from under stone capitals & pointed nave archivolts!
	var ivy_specs := [
		[Vector3(-14.25, 16.4,  8.35), Vector2(3.2, 7.8), "ivy_px_a.png",  16.0, 0.3, false],
		[Vector3(-14.00, 17.6,  0.85), Vector2(3.6, 9.2), "ivy_px_b.png",  12.0, 1.7, false],
		[Vector3(-14.45, 18.4, -6.55), Vector2(2.7, 6.8), "ivy_px_a.png",   9.0, 2.5, true],
		[Vector3( 14.20, 16.8,  8.15), Vector2(3.0, 7.2), "ivy_px_b.png", -19.0, 2.8, true],
		[Vector3( 13.95, 16.8,  0.60), Vector2(3.7, 9.4), "ivy_px_a.png", -14.0, 4.1, false],
		[Vector3( 14.35, 18.0, -6.70), Vector2(2.8, 7.2), "ivy_px_b.png", -11.0, 5.2, true],
	]
	var sh := load("res://shaders/hd2d_v7_foliage.gdshader") as Shader
	for iv in ivy_specs:
		var sz: Vector2 = iv[1]
		var mat := ShaderMaterial.new()
		mat.shader = sh
		mat.set_shader_parameter("albedo_tex", _load_tex(TEX_V4 + str(iv[2])))
		mat.set_shader_parameter("tint", Color(0.84, 0.92, 0.78))
		mat.set_shader_parameter("flip_x", iv[5])
		mat.set_shader_parameter("sway_amp", 0.056)
		mat.set_shader_parameter("sway_speed", 0.80)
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
			add_child(mi)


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
	# Section 4: Steered cleanly to the RIGHT-MID NAVE so the CENTRAL SUN-EYE STAINED GLASS stays 100% jewel-clear (ZERO glare washout!)
	_spawn_atmo_sheet(Vector3(10.8, 14.8, 2.6), Vector2(9.2, 31.0), Vector3(8.0, -10.0, -34.0), Color(1.00, 0.88, 0.66), 0.138, 0.44, false, 8.5)
	_spawn_atmo_sheet(Vector3(10.2, 15.0, 2.2), Vector2(5.0, 27.0), Vector3(8.0, -10.0, -34.0), Color(1.00, 0.94, 0.78), 0.078, 0.48, false, 8.5)

	# Delicate localized stained-glass air halo ONLY around side lancets & low choir (NOT covering central Eye!)
	_spawn_atmo_sheet(Vector3(-10.5, 10.2, -10.8), Vector2(7.0, 11.2), Vector3(-14.0, 0.0, -3.5), Color(0.58, 0.62, 0.96), 0.026, 0.18, true, 8.0)
	_spawn_atmo_sheet(Vector3( 10.5, 10.2, -10.8), Vector2(7.0, 11.2), Vector3(-14.0, 0.0, -3.5), Color(0.70, 0.56, 0.94), 0.026, 0.18, true, 8.0)

	# Deep cool slate-indigo depth veil strictly inside outer side aisles
	_spawn_atmo_sheet(Vector3(-23.0, 6.8, -10.0), Vector2(24.0, 17.0), Vector3(0,  12, 0), Color(0.24, 0.30, 0.48), 0.080, 0.10, true, 10.0)
	_spawn_atmo_sheet(Vector3( 23.0, 6.8, -10.0), Vector2(24.0, 17.0), Vector3(0, -12, 0), Color(0.24, 0.30, 0.48), 0.080, 0.10, true, 10.0)

	# 48 subtle sunlit drifting air dust motes
	var rng := RandomNumberGenerator.new()
	rng.seed = 7007
	var gsh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader
	var d_quad := QuadMesh.new()
	d_quad.size = Vector2(0.17, 0.17)
	for i in range(48):
		var dm := ShaderMaterial.new()
		dm.shader = gsh
		dm.set_shader_parameter("mode", 1)
		dm.set_shader_parameter("core_color", Color(1.0, 0.94, 0.78))
		dm.set_shader_parameter("halo_color", Color(0.92, 0.80, 0.64))
		dm.set_shader_parameter("intensity", rng.randf_range(0.30, 0.64))
		dm.set_shader_parameter("phase", rng.randf_range(0.0, TAU))
		_dust_mats.append(dm)
		var mi := MeshInstance3D.new()
		mi.mesh = d_quad
		mi.material_override = dm
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var bp := Vector3(rng.randf_range(-13.2, 13.2), rng.randf_range(1.6, 19.5), rng.randf_range(-10.5, 14.2))
		mi.position = bp
		mi.scale = Vector3.ONE * rng.randf_range(0.48, 1.20)
		add_child(mi)
		_dust_motes.append({
			"node": mi, "base": bp,
			"phase": rng.randf_range(0.0, TAU),
			"spd": rng.randf_range(0.22, 0.54),
			"amp": Vector3(rng.randf_range(0.18, 0.42), rng.randf_range(0.12, 0.32), rng.randf_range(0.08, 0.20)),
		})


func _build_v7_lighting() -> void:
	# 1. Cool Neutral Blue-Slate Architectural Fill
	_cool_fill_dir = DirectionalLight3D.new()
	_cool_fill_dir.name = "CoolArchitecturalSkyFill"
	_cool_fill_dir.light_color = Color(0.72, 0.82, 0.98)
	_cool_fill_dir.light_energy = 0.18
	_cool_fill_dir.light_volumetric_fog_energy = 0.04
	_cool_fill_dir.shadow_enabled = false
	_cool_fill_dir.look_at_from_position(Vector3(6.0, 28.0, 20.0), Vector3(-2.0, 5.0, -10.0), Vector3.UP)
	add_child(_cool_fill_dir)

	# 2. Focused Clerestory Golden Sun Key — aimed cleanly at midground arena (CALMS over-bright left foreground pier!)
	_clerestory_sun = SpotLight3D.new()
	_clerestory_sun.name = "ClerestorySunKey"
	_clerestory_sun.light_color = Color(1.00, 0.86, 0.64)
	_clerestory_sun.light_energy = 50.0
	_clerestory_sun.spot_range = 62.0
	_clerestory_sun.spot_angle = 31.0
	_clerestory_sun.spot_attenuation = 0.98
	_clerestory_sun.light_volumetric_fog_energy = 0.90
	_clerestory_sun.shadow_enabled = true
	_clerestory_sun.shadow_bias = 0.07
	_clerestory_sun.shadow_blur = 2.6
	_clerestory_sun.look_at_from_position(Vector3(12.2, 22.8, 10.5), Vector3(-3.2, 2.0, 5.2), Vector3.UP)
	add_child(_clerestory_sun)

	# 3. High Stained-Glass Primary Light (illuminates combat arena & projections!)
	_triptych_spot = SpotLight3D.new()
	_triptych_spot.name = "StainedGlassPrimaryLight"
	_triptych_spot.light_color = Color(0.98, 0.90, 0.88)
	_triptych_spot.light_energy = 44.0
	_triptych_spot.spot_range = 58.0
	_triptych_spot.spot_angle = 56.0
	_triptych_spot.spot_attenuation = 0.92
	_triptych_spot.light_volumetric_fog_energy = 0.65
	_triptych_spot.light_projector = _load_tex(TEX_V2 + "glass_triptych_cookie.png")
	_triptych_spot.shadow_enabled = true
	_triptych_spot.shadow_bias = 0.07
	_triptych_spot.shadow_blur = 3.0
	_triptych_spot.look_at_from_position(Vector3(0.0, 14.5, -12.6), Vector3(0.0, 0.0, 9.2), Vector3.UP)
	add_child(_triptych_spot)

	# 4. Left & Right Cool Deep-Slate Side-Aisle Rims + Dedicated Right Foreground Pier Silhouette Lift!
	_aisle_rim_l = SpotLight3D.new()
	_aisle_rim_l.name = "LeftAisleCoolRim"
	_aisle_rim_l.light_color = Color(0.50, 0.66, 0.94)
	_aisle_rim_l.light_energy = 14.0
	_aisle_rim_l.spot_range = 46.0
	_aisle_rim_l.spot_angle = 46.0
	_aisle_rim_l.spot_attenuation = 1.20
	_aisle_rim_l.light_volumetric_fog_energy = 0.28
	_aisle_rim_l.look_at_from_position(Vector3(-30.0, 15.0, 8.0), Vector3(-14.8, 6.0, 4.0), Vector3.UP)
	add_child(_aisle_rim_l)

	_aisle_rim_r = SpotLight3D.new()
	_aisle_rim_r.name = "RightAisleCoolRim"
	_aisle_rim_r.light_color = Color(0.56, 0.72, 0.98)
	_aisle_rim_r.light_energy = 26.0
	_aisle_rim_r.spot_range = 52.0
	_aisle_rim_r.spot_angle = 50.0
	_aisle_rim_r.spot_attenuation = 1.05
	_aisle_rim_r.light_volumetric_fog_energy = 0.25
	_aisle_rim_r.look_at_from_position(Vector3(29.0, 14.5, 11.0), Vector3(14.8, 6.0, 6.0), Vector3.UP)
	add_child(_aisle_rim_r)

	# Dedicated delicate cool rim grazing the inner-front facets of the right foreground & midground piers (Section 4!)
	_right_pier_rim = SpotLight3D.new()
	_right_pier_rim.name = "RightPierDetailRim"
	_right_pier_rim.light_color = Color(0.64, 0.76, 0.98)
	_right_pier_rim.light_energy = 18.0
	_right_pier_rim.spot_range = 34.0
	_right_pier_rim.spot_angle = 44.0
	_right_pier_rim.spot_attenuation = 1.15
	_right_pier_rim.light_volumetric_fog_energy = 0.08
	_right_pier_rim.look_at_from_position(Vector3(4.5, 7.5, 24.5), Vector3(15.2, 4.2, 12.0), Vector3.UP)
	add_child(_right_pier_rim)

	# 5. Restrained Cool Astral Indigo-Violet Armillary Glow (ZERO rose-gold shift on antique yellow brass!)
	_armillary_arcane_light = OmniLight3D.new()
	_armillary_arcane_light.name = "ArmillaryAstralLocalGlow"
	_armillary_arcane_light.position = Vector3(0.0, 5.75, -1.85)
	_armillary_arcane_light.light_color = Color(0.46, 0.36, 1.00)
	_armillary_arcane_light.light_energy = 9.5
	_armillary_arcane_light.omni_range = 5.8
	_armillary_arcane_light.omni_attenuation = 2.00
	_armillary_arcane_light.light_volumetric_fog_energy = 0.40
	add_child(_armillary_arcane_light)

	# 6. Localized Delicate Violet-Amethyst Stained-Glass Reflections beneath left/right lancets (Section 4!)
	_violet_bounce_l = OmniLight3D.new()
	_violet_bounce_l.name = "LeftGlassVioletBounce"
	_violet_bounce_l.position = Vector3(-10.5, 6.2, -10.8)
	_violet_bounce_l.light_color = Color(0.62, 0.48, 0.98)
	_violet_bounce_l.light_energy = 8.5
	_violet_bounce_l.omni_range = 10.5
	_violet_bounce_l.omni_attenuation = 1.85
	_violet_bounce_l.light_volumetric_fog_energy = 0.14
	add_child(_violet_bounce_l)

	_violet_bounce_r = OmniLight3D.new()
	_violet_bounce_r.name = "RightGlassVioletBounce"
	_violet_bounce_r.position = Vector3(10.5, 6.2, -10.8)
	_violet_bounce_r.light_color = Color(0.68, 0.48, 0.98)
	_violet_bounce_r.light_energy = 8.5
	_violet_bounce_r.omni_range = 10.5
	_violet_bounce_r.omni_attenuation = 1.85
	_violet_bounce_r.light_volumetric_fog_energy = 0.14
	add_child(_violet_bounce_r)

	# 7. Focused Gameplay Combat Clarity Overhead Fill (stable bright midground readability!)
	_combat_clarity_fill = OmniLight3D.new()
	_combat_clarity_fill.name = "CombatArenaReadabilityFill"
	_combat_clarity_fill.position = Vector3(0.0, 11.2, 8.8)
	_combat_clarity_fill.light_color = Color(0.94, 0.92, 0.88)
	_combat_clarity_fill.light_energy = 15.5
	_combat_clarity_fill.omni_range = 24.0
	_combat_clarity_fill.omni_attenuation = 1.42
	_combat_clarity_fill.light_volumetric_fog_energy = 0.03
	add_child(_combat_clarity_fill)

	_hero_bounce_light = OmniLight3D.new()
	_hero_bounce_light.name = "HeroFloorProjectionBounce"
	_hero_bounce_light.omni_range = 3.4
	_hero_bounce_light.omni_attenuation = 1.80
	_hero_bounce_light.light_energy = 1.15
	_hero_bounce_light.light_volumetric_fog_energy = 0.0
	add_child(_hero_bounce_light)


func _build_combat_cast_and_vfx() -> void:
	var spr_sh := load("res://shaders/hd2d_v7_sprite_lit.gdshader") as Shader
	var vfx_sh := load("res://shaders/hd2d_v7_combat_vfx.gdshader") as Shader

	# 1. REAL ANIMATED HERO WARRIOR (11x19 Combat Sprite Sheet: calibrated armor exposure — zero white blowout!)
	_hero_root = Node3D.new()
	_hero_root.name = "HeroWarriorCombat2D"
	_hero_root.position = _hero_pos
	add_child(_hero_root)

	_hero_mat = ShaderMaterial.new()
	_hero_mat.shader = spr_sh
	_hero_mat.set_shader_parameter("albedo_tex", _load_tex(HERO_SHEET_DIR + "hero_albedo.png"))
	_hero_mat.set_shader_parameter("normal_tex", _load_tex(HERO_SHEET_DIR + "hero_normal.png"))
	_hero_mat.set_shader_parameter("orm_tex", _load_tex(HERO_SHEET_DIR + "hero_material.png"))
	_hero_mat.set_shader_parameter("grid_size", Vector2(11.0, 19.0))
	_hero_mat.set_shader_parameter("frame_coord", Vector2(0.0, 0.0))
	_hero_mat.set_shader_parameter("albedo_tint", Color(0.76, 0.75, 0.80))
	_hero_mat.set_shader_parameter("diffuse_scale", 0.50)
	_hero_mat.set_shader_parameter("normal_strength", 1.40)
	_hero_mat.set_shader_parameter("cel_steps", 4.0)
	_hero_mat.set_shader_parameter("cel_blend", 0.48)
	_hero_mat.set_shader_parameter("shadow_lift", 0.12)
	_hero_mat.set_shader_parameter("rim_strength", 0.56)
	_sprite_mats.append(_hero_mat)

	# Frame size 160x128, foot_baseline_y = 114/128 = 0.89 -> character body occupies ~70% of cell -> quad height 3.20m yields 2.24m hero!
	var hq := QuadMesh.new()
	hq.size = Vector2(3.20 * (160.0 / 128.0), 3.20)
	_hero_quad = MeshInstance3D.new()
	_hero_quad.mesh = hq
	_hero_quad.position = Vector3(0.0, 3.20 * (114.0 / 128.0 - 0.5) + 0.01, 0.0)
	_hero_quad.material_override = _hero_mat
	_hero_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_hero_root.add_child(_hero_quad)

	# Grounded contact shadow directly beneath Hero boots!
	_hero_contact_shadow = MeshInstance3D.new()
	var hcs := QuadMesh.new(); hcs.size = Vector2(1.95, 1.15)
	_hero_contact_shadow.mesh = hcs
	_hero_contact_shadow.position = Vector3(0.0, 0.022, 0.02)
	_hero_contact_shadow.rotation_degrees.x = -90.0
	var hcs_m := ShaderMaterial.new()
	hcs_m.shader = vfx_sh
	hcs_m.set_shader_parameter("vfx_mode", 2)
	hcs_m.set_shader_parameter("intensity", 0.58)
	_hero_contact_shadow.material_override = hcs_m
	_hero_contact_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_hero_root.add_child(_hero_contact_shadow)

	# 2. REAL ANIMATED BOSS HIERARCH (12x10 Combat Sheet: idle, glide, attack_sweep, attack_slam, cast_rift, stagger!)
	_boss_root = Node3D.new()
	_boss_root.name = "BossHierarchCombat2D"
	_boss_root.position = _boss_pos
	add_child(_boss_root)

	_boss_mat = ShaderMaterial.new()
	_boss_mat.shader = spr_sh
	_boss_mat.set_shader_parameter("albedo_tex", _load_tex(BOSS_SHEET_DIR + "boss_albedo.png"))
	_boss_mat.set_shader_parameter("normal_tex", _load_tex(BOSS_SHEET_DIR + "boss_normal.png"))
	_boss_mat.set_shader_parameter("orm_tex", _load_tex(BOSS_SHEET_DIR + "boss_material.png"))
	_boss_mat.set_shader_parameter("grid_size", Vector2(12.0, 10.0))
	_boss_mat.set_shader_parameter("frame_coord", Vector2(0.0, 0.0))
	_boss_mat.set_shader_parameter("flip_h", true)
	_boss_mat.set_shader_parameter("albedo_tint", Color(0.84, 0.80, 0.88))
	_boss_mat.set_shader_parameter("diffuse_scale", 0.54)
	_boss_mat.set_shader_parameter("normal_strength", 1.30)
	_boss_mat.set_shader_parameter("rim_color", Color(0.82, 0.64, 1.00))
	_sprite_mats.append(_boss_mat)

	var b_h := 3.65
	var bq := QuadMesh.new()
	bq.size = Vector2(b_h * (192.0 / 160.0), b_h)
	_boss_quad = MeshInstance3D.new()
	_boss_quad.mesh = bq
	_boss_quad.position = Vector3(0.0, b_h * (147.0 / 160.0 - 0.5), 0.0)
	_boss_quad.material_override = _boss_mat
	_boss_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_boss_root.add_child(_boss_quad)

	# Grounded contact shadow directly beneath Boss hem!
	_boss_contact_shadow = MeshInstance3D.new()
	var bcs := QuadMesh.new(); bcs.size = Vector2(2.65, 1.45)
	_boss_contact_shadow.mesh = bcs
	_boss_contact_shadow.position = Vector3(0.0, 0.022, 0.02)
	_boss_contact_shadow.rotation_degrees.x = -90.0
	var bcs_m := ShaderMaterial.new()
	bcs_m.shader = vfx_sh
	bcs_m.set_shader_parameter("vfx_mode", 2)
	bcs_m.set_shader_parameter("intensity", 0.62)
	_boss_contact_shadow.material_override = bcs_m
	_boss_contact_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_boss_root.add_child(_boss_contact_shadow)

	# 3. Razor-Sharp 4-Point Perfect-Parry Starburst & Rising Blood-Forge Blade Wisps (NEVER obscures silhouettes!)
	_parry_flash_quad = MeshInstance3D.new()
	var pq := QuadMesh.new(); pq.size = Vector2(2.15, 2.15)
	_parry_flash_quad.mesh = pq
	_parry_flash_mat = ShaderMaterial.new()
	_parry_flash_mat.shader = vfx_sh
	_parry_flash_mat.set_shader_parameter("vfx_mode", 0)
	_parry_flash_mat.set_shader_parameter("core_color", Color(1.0, 0.99, 0.90))
	_parry_flash_mat.set_shader_parameter("outer_color", Color(1.0, 0.72, 0.18))
	_parry_flash_mat.set_shader_parameter("intensity", 2.6)
	_parry_flash_mat.set_shader_parameter("progress", 0.35)
	_parry_flash_quad.material_override = _parry_flash_mat
	_parry_flash_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_parry_flash_quad.visible = false
	add_child(_parry_flash_quad)

	_parry_light = OmniLight3D.new()
	_parry_light.light_color = Color(1.0, 0.80, 0.34)
	_parry_light.light_energy = 0.0
	_parry_light.omni_range = 7.5
	add_child(_parry_light)

	_forge_aura_quad = MeshInstance3D.new()
	var fq := QuadMesh.new(); fq.size = Vector2(1.85, 2.55)
	_forge_aura_quad.mesh = fq
	_forge_aura_mat = ShaderMaterial.new()
	_forge_aura_mat.shader = vfx_sh
	_forge_aura_mat.set_shader_parameter("vfx_mode", 1)
	_forge_aura_mat.set_shader_parameter("core_color", Color(1.0, 0.42, 0.62))
	_forge_aura_mat.set_shader_parameter("outer_color", Color(0.56, 0.20, 0.94))
	_forge_aura_mat.set_shader_parameter("intensity", 2.0)
	_forge_aura_quad.material_override = _forge_aura_mat
	_forge_aura_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_forge_aura_quad.visible = false
	add_child(_forge_aura_quad)


func _sample_glass_proj_at_world(wp: Vector3) -> Color:
	var l_ray := SUN_DIR.normalized()
	var t := (wp.z - GLASS_PLANE_Z) / maxf(l_ray.z, 0.05)
	var hit := wp + (-l_ray) * t
	var acc := Color(0, 0, 0, 1)
	var specs := [
		[_proj_img_c,  -4.10, 8.20, 3.80, 17.80],
		[_proj_img_l, -13.05, 5.10, 4.20, 10.40],
		[_proj_img_r,   7.95, 5.10, 4.20, 10.40],
	]
	for sp in specs:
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
	return Color(clampf(acc.r, 0.0, 1.2), clampf(acc.g, 0.0, 1.2), clampf(acc.b, 0.0, 1.2), 1.0)


func _sync_character_lighting() -> void:
	if _hero_root != null:
		_hero_root.position = _hero_pos
	if _boss_root != null:
		_boss_root.position = _boss_pos
	for m in _stone_mats:
		m.set_shader_parameter("hero_world_pos", _hero_pos)
		m.set_shader_parameter("hero_shadow_active", 1.0 if (_hero_root != null and _hero_root.visible) else 0.0)
		m.set_shader_parameter("boss_world_pos", _boss_pos)
		m.set_shader_parameter("boss_shadow_active", 1.0 if (_boss_root != null and _boss_root.visible) else 0.0)
	if _hero_mat == null:
		return
	var pc := _sample_glass_proj_at_world(_hero_pos + Vector3(0.0, 0.20, 0.0))
	if _pure_albedo:
		pc = Color(0.10, 0.10, 0.10)
	var pl := 0.299 * pc.r + 0.587 * pc.g + 0.114 * pc.b
	# Adapt sprite tint, rim & floor bounce cleanly to each local lighting zone (cool aisle vs candle vs stained glass!)
	var in_warm_zone := clampf(1.0 - minf(_hero_pos.distance_to(Vector3(-9.6, 0.0, 0.4)), _hero_pos.distance_to(Vector3(9.6, 0.0, 0.4))) / 7.5, 0.0, 1.0)
	var in_cool_aisle := clampf((absf(_hero_pos.x) - 8.5) / 5.5, 0.0, 1.0)
	var zone_tint := Color(0.78, 0.77, 0.82).lerp(Color(0.64, 0.70, 0.88), in_cool_aisle * 0.65)
	zone_tint = zone_tint.lerp(Color(0.90, 0.79, 0.66), in_warm_zone * 0.75)
	zone_tint = zone_tint.lerp(Color(0.84, 0.76, 0.92), clampf(pl * 0.70, 0.0, 0.45))
	var rim_c := Color(0.62, 0.76, 0.98).lerp(Color(1.00, 0.78, 0.42), in_warm_zone * 0.80)
	rim_c = rim_c.lerp(Color(0.88, 0.66, 1.00), clampf(pl * 0.85, 0.0, 0.55))
	var amb_c := Color(0.22, 0.26, 0.40).lerp(Color(0.42, 0.30, 0.18), in_warm_zone * 0.75)
	_hero_mat.set_shader_parameter("albedo_tint", zone_tint)
	_hero_mat.set_shader_parameter("rim_color", rim_c)
	_hero_mat.set_shader_parameter("zone_ambient_tint", amb_c)
	_hero_mat.set_shader_parameter("stain_bounce", Color(pc.r * 0.54, pc.g * 0.48, pc.b * 0.60))
	if _hero_contact_shadow != null:
		_hero_contact_shadow.visible = _hero_root.visible and (not _pure_albedo)
	if _boss_contact_shadow != null:
		_boss_contact_shadow.visible = _boss_root.visible and (not _pure_albedo)
	if _hero_bounce_light != null:
		_hero_bounce_light.visible = _hero_root.visible and (not _pure_albedo)
		_hero_bounce_light.position = _hero_pos + Vector3(0.0, 0.75, 1.40)
		_hero_bounce_light.light_color = Color(clampf(0.38 + pc.r * 0.42 + in_warm_zone * 0.38, 0.20, 0.95), clampf(0.38 + pc.g * 0.38 + in_warm_zone * 0.16, 0.20, 0.88), clampf(0.46 + pc.b * 0.44, 0.20, 0.96))
		_hero_bounce_light.light_energy = 0.42 + clampf(pl, 0.0, 0.75) * 0.52 + in_warm_zone * 0.35


func _build_camera() -> void:
	_cam = Camera3D.new()
	_cam.name = "FixedCombatCameraV7"
	_cam.near = 0.25
	_cam.far = 220.0
	_cam.current = true
	add_child(_cam)


func _set_cam(pos: Vector3, tgt: Vector3, fov_deg: float, dof_on: bool = true) -> void:
	_cam.fov = fov_deg
	_cam.look_at_from_position(pos, tgt, Vector3.UP)
	if _cam_attr != null:
		_cam_attr.dof_blur_far_enabled = dof_on and (_hd2d_mode == 2) and (not _all_post_off) and (not _pure_albedo)


func _apply_cam_preset(key: String, dof_on: bool = true) -> void:
	var p: Dictionary = CAM_PRESETS[key]
	_set_cam(p["pos"], p["tgt"], float(p["fov"]), dof_on)


func _set_lighting_ablation(beam_on: bool, local_fill_on: bool, grade_on: bool, dof_on: bool, bloom_on: bool) -> void:
	_env.volumetric_fog_enabled = beam_on
	for bn in _beam_nodes:
		bn.visible = beam_on
	for d in _dust_motes:
		(d["node"] as Node3D).visible = beam_on
	for m in _stone_mats:
		m.set_shader_parameter("enable_aerial_fog", beam_on)
	for mm in _metal_mats:
		mm.set_shader_parameter("enable_aerial_fog", beam_on)
	for fm in _fabric_mats:
		fm.set_shader_parameter("enable_aerial_fog", beam_on)
	for ms in _moss_mats:
		ms.set_shader_parameter("enable_aerial_fog", beam_on)
	for fl in _foliage_mats:
		fl.set_shader_parameter("enable_aerial_fog", beam_on)

	_right_pier_rim.light_energy = 18.0 if local_fill_on else 0.0
	_violet_bounce_l.light_energy = 8.5 if local_fill_on else 0.0
	_violet_bounce_r.light_energy = 8.5 if local_fill_on else 0.0
	_combat_clarity_fill.light_energy = 15.5 if local_fill_on else 6.0

	_env.adjustment_enabled = grade_on
	_env.adjustment_contrast = 1.06 if grade_on else 1.00
	_env.adjustment_saturation = 1.05 if grade_on else 1.00
	_env.glow_enabled = bloom_on
	_cam_attr.dof_blur_far_enabled = dof_on


func _apply_render_candidate(mode: int, all_post_off: bool = false, pure_albedo: bool = false) -> void:
	# mode: 0 = Candidate A (V6 PBR Baseline), 1 = Candidate B (Artistic HD-2D), 2 = Candidate C (HD-2D + Diorama Grade)
	_hd2d_mode = mode
	_all_post_off = all_post_off
	_pure_albedo = pure_albedo

	for m in _stone_mats:
		m.set_shader_parameter("hd2d_mode", mode)
		m.set_shader_parameter("pure_albedo_mode", pure_albedo)
		m.set_shader_parameter("violet_accent_strength", 0.0 if mode == 0 else (0.45 if mode == 1 else 0.62))
	for mm in _metal_mats:
		mm.set_shader_parameter("hd2d_mode", mode)
		mm.set_shader_parameter("pure_albedo_mode", pure_albedo)
	for arr in [_fabric_mats, _moss_mats, _foliage_mats, _sprite_mats]:
		for mat in arr:
			(mat as ShaderMaterial).set_shader_parameter("pure_albedo_mode", pure_albedo)
	for gm in _glass_mats:
		gm.set_shader_parameter("raw_unlit", pure_albedo)
	if _orb_mat != null:
		_orb_mat.set_shader_parameter("raw_unlit", pure_albedo)
	for sd in _std_mats_audit:
		var sm: StandardMaterial3D = sd["mat"]
		sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if pure_albedo else BaseMaterial3D.SHADING_MODE_PER_PIXEL
		sm.emission_enabled = false if pure_albedo else sd["emis"]

	if pure_albedo:
		_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		_env.tonemap_exposure = 1.0
		_env.ssao_enabled = false
		_env.ssil_enabled = false
		_set_lighting_ablation(false, false, false, false, false)
		for f in _candle_flames:
			f.visible = false
	elif all_post_off:
		_env.tonemap_mode = Environment.TONE_MAPPER_ACES
		_env.tonemap_exposure = 1.04
		_env.ssao_enabled = true
		_env.ssil_enabled = false
		_set_lighting_ablation(false, true, false, false, false)
		for f in _candle_flames:
			f.visible = true
	else:
		_env.tonemap_mode = Environment.TONE_MAPPER_ACES
		_env.tonemap_exposure = 1.04
		_env.ssao_enabled = true
		_env.ssil_enabled = (mode == 2)
		for f in _candle_flames:
			f.visible = true
		match mode:
			0:  # Candidate A: V6 Realistic Forward+ Baseline
				_set_lighting_ablation(true, true, false, false, true)
			1:  # Candidate B: Artistic HD-2D Shading ONLY (no DOF, no color grading, pure craft & stylized light!)
				_set_lighting_ablation(false, true, false, false, false)
			2:  # Candidate C: Artistic HD-2D + Non-Combat Diorama DOF + Calibrated Beams + Filmic Grading!
				_set_lighting_ablation(true, true, true, true, true)
	_sync_character_lighting()


func _advance_living_scene(t: float) -> void:
	for gm in _glass_mats:
		gm.set_shader_parameter("time_sec", t)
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

	if _arm_outer_ring != null:
		_arm_outer_ring.rotation = Vector3(sin(t * 0.22) * 0.08, t * 0.25, cos(t * 0.18) * 0.05)
	if _arm_inner_ring != null:
		_arm_inner_ring.rotation = Vector3(t * 0.35, -t * 0.44, sin(t * 0.28) * 0.18)
	if _arm_star_orb != null:
		_arm_star_orb.rotation = Vector3(0.0, t * 0.20, 0.0)

	if not _pure_albedo:
		for i in range(_candle_lights.size()):
			var fl := 1.0 + 0.06 * sin(t * 6.4 + i * 2.1) + 0.03 * cos(t * 11.0 + i * 3.7)
			_candle_lights[i].light_energy = _candle_base_e[i] * fl
	for k in range(_candle_flames.size()):
		var f := _candle_flames[k]
		var sy := 1.0 + 0.10 * sin(t * 8.4 + k * 1.7)
		f.scale = Vector3(1.0 + 0.04 * cos(t * 10.1 + k), sy, 1.0)
		f.position.y = _candle_base_y[k] + (sy - 1.0) * 0.07
	for d in _dust_motes:
		var nd: MeshInstance3D = d["node"]
		var bp: Vector3 = d["base"]
		var ph: float = d["phase"]
		var sp: float = d["spd"]
		var ap: Vector3 = d["amp"]
		nd.position = bp + Vector3(sin(t * sp + ph) * ap.x, cos(t * sp * 0.72 + ph) * ap.y, sin(t * sp * 0.55 - ph) * ap.z)

	if _hero_mat != null:
		_hero_mat.set_shader_parameter("frame_coord", Vector2(float(_hero_anim_frame), float(_hero_anim_row)))
	if _boss_mat != null:
		_boss_mat.set_shader_parameter("frame_coord", Vector2(float(_boss_anim_frame), float(_boss_anim_row)))


func _set_combat_choreography(t: float) -> void:
	# Authentic 4.00s real-animation boss fight sequence (Section 7 & Item #7):
	#   0.00-0.75s : Hero sprints across arena (run_loop row 2) | Boss glides & starts attack_sweep windup (row 2)
	#   0.75-1.35s : Boss active golden attack_sweep meets Hero parry_guard (row 15) -> PERFECT PARRY CLASH FLASH!
	#   1.35-2.05s : Boss staggered (row 7) | Hero performs blood_rite weapon forge (row 16) + astral crimson forge aura!
	#   2.05-2.95s : Close-quarters Hero attack_light_1 (row 10) -> attack_heavy (row 13) | Boss hurt/recovers into cast_rift (row 5)!
	#   2.95-3.55s : Boss casts rift / slam (row 3) | Hero dodge_roll (row 9) cleanly across Sun-Eye medallion!
	#   3.55-4.00s : Hero lands & stances (idle row 0) | Boss idle (row 0)
	_parry_flash_quad.visible = false
	_parry_light.light_energy = 0.0
	_forge_aura_quad.visible = false

	if t < 0.75:
		var u := t / 0.75
		_hero_pos = Vector3(lerpf(-7.8, -1.6, u), 0.0, lerpf(10.2, 8.2, u))
		_boss_pos = Vector3(lerpf(5.2, 1.8, u), 0.0, 8.0)
		_hero_mat.set_shader_parameter("flip_h", false)
		_boss_mat.set_shader_parameter("flip_h", true)
		_hero_anim_row = 2; _hero_anim_frame = int(floor(t * 14.0)) % 8
		_boss_anim_row = 2; _boss_anim_frame = mini(4, int(floor(u * 5.0)))
	elif t < 1.35:
		var u := (t - 0.75) / 0.60
		_hero_pos = Vector3(-1.35 - u * 0.35, 0.0, 8.2)
		_boss_pos = Vector3(1.55, 0.0, 8.0)
		_hero_mat.set_shader_parameter("flip_h", false)
		_boss_mat.set_shader_parameter("flip_h", true)
		_hero_anim_row = 15; _hero_anim_frame = mini(5, int(floor(u * 6.0)))  # parry_guard!
		_boss_anim_row = 2;  _boss_anim_frame = mini(10, 4 + int(floor(u * 7.0)))  # active attack_sweep slash arc!
		if u >= 0.16 and u <= 0.68:
			var pu := (u - 0.16) / 0.52
			var pulse := sin(pu * PI)
			_parry_flash_quad.visible = true
			_parry_flash_quad.position = Vector3(0.10, 1.48, 8.30)
			_parry_flash_quad.scale = Vector3.ONE * (0.72 + pu * 0.42)
			_parry_flash_mat.set_shader_parameter("progress", pu)
			_parry_flash_mat.set_shader_parameter("intensity", 1.8 + pulse * 1.9)
			_parry_light.position = Vector3(0.10, 1.60, 8.65)
			_parry_light.light_energy = pulse * 18.0
	elif t < 2.05:
		var u := (t - 1.35) / 0.70
		_hero_pos = Vector3(-1.70, 0.0, 8.2)
		_boss_pos = Vector3(1.85 + u * 0.45, 0.0, 8.0)
		_hero_anim_row = 16; _hero_anim_frame = mini(8, int(floor(u * 9.0)))  # blood_rite weapon forging!
		_boss_anim_row = 7;  _boss_anim_frame = mini(5, int(floor(u * 6.0)))  # Boss staggered!
		var fp := sin(u * PI)
		_forge_aura_quad.visible = true
		_forge_aura_quad.position = _hero_pos + Vector3(0.10, 1.32, 0.22)
		_forge_aura_quad.scale = Vector3.ONE * (0.82 + fp * 0.22)
		_forge_aura_mat.set_shader_parameter("time_sec", t)
		_forge_aura_mat.set_shader_parameter("intensity", 1.3 + fp * 1.3)
	elif t < 2.95:
		var u := (t - 2.05) / 0.90
		_hero_pos = Vector3(lerpf(-1.5, 0.4, u), 0.0, 8.1)
		_boss_pos = Vector3(2.35, 0.0, 8.0)
		if u < 0.42:
			_hero_anim_row = 10; _hero_anim_frame = mini(7, int(floor((u / 0.42) * 8.0)))  # attack_light_1!
			_boss_anim_row = 8;  _boss_anim_frame = mini(3, int(floor((u / 0.42) * 4.0)))  # Boss hurt!
		else:
			var u2 := (u - 0.42) / 0.58
			_hero_anim_row = 13; _hero_anim_frame = mini(10, int(floor(u2 * 11.0)))  # attack_heavy cleave!
			_boss_anim_row = 5;  _boss_anim_frame = mini(10, int(floor(u2 * 10.0)))  # Boss cast_rift counter!
	elif t < 3.55:
		var u := (t - 2.95) / 0.60
		_hero_pos = Vector3(lerpf(0.2, -4.6, u), 0.0, lerpf(8.1, 9.6, u))
		_boss_pos = Vector3(2.40, 0.0, 8.0)
		_hero_mat.set_shader_parameter("flip_h", true)
		_hero_anim_row = 9; _hero_anim_frame = mini(7, int(floor(u * 8.0)))  # dodge_roll!
		_boss_anim_row = 3; _boss_anim_frame = mini(11, int(floor(u * 12.0))) # Boss attack_slam!
	else:
		var u := (t - 3.55) / 0.45
		_hero_pos = Vector3(-4.6, 0.0, 9.6)
		_boss_pos = Vector3(2.8, 0.0, 8.0)
		_hero_mat.set_shader_parameter("flip_h", false)
		_hero_anim_row = 0; _hero_anim_frame = int(floor(u * 6.0)) % 8
		_boss_anim_row = 0; _boss_anim_frame = int(floor(u * 6.0)) % 8
	_sync_character_lighting()


func _process(delta: float) -> void:
	if _batch_running:
		return
	_time_s += delta
	var mv := Vector3.ZERO
	if Input.is_key_pressed(KEY_A): mv.x -= 1.0
	if Input.is_key_pressed(KEY_D): mv.x += 1.0
	if Input.is_key_pressed(KEY_W): mv.z -= 1.0
	if Input.is_key_pressed(KEY_S): mv.z += 1.0
	if mv.length_squared() > 0.01:
		mv = mv.normalized()
		_hero_pos += mv * delta * 5.2
		_hero_pos.x = clampf(_hero_pos.x, -12.4, 12.4)
		_hero_pos.z = clampf(_hero_pos.z, 2.4, 14.4)
		_hero_mat.set_shader_parameter("flip_h", mv.x < -0.05)
		_hero_anim_row = 2
		_hero_anim_frame = int(floor(_time_s * 14.0)) % 8
		_sync_character_lighting()
	else:
		_hero_anim_row = 0
		_hero_anim_frame = int(floor(_time_s * 8.0)) % 8
	_boss_anim_row = 0
	_boss_anim_frame = int(floor(_time_s * 7.5)) % 8
	_advance_living_scene(_time_s)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1: _apply_cam_preset("11_8pct_baseline", true)
			KEY_2: _apply_cam_preset("15pct_medium", true)
			KEY_3: _apply_cam_preset("18pct_action", true)
			KEY_F1: _apply_render_candidate((_hd2d_mode + 1) % 3, false, false)
			KEY_F2: _apply_render_candidate(_hd2d_mode, not _all_post_off, false)
			KEY_F3: _apply_render_candidate(_hd2d_mode, false, not _pure_albedo)


func _wait_frames(n: int = 5) -> void:
	for _i in range(n):
		await get_tree().process_frame
		await RenderingServer.frame_post_draw


func _save_shot(path: String) -> void:
	get_viewport().get_texture().get_image().save_png(path)


func _measure_hero_boss_px() -> Dictionary:
	# Actual Hero visible height ~2.24m, Boss visible height ~3.55m
	var hb := _cam.unproject_position(_hero_pos)
	var ht := _cam.unproject_position(_hero_pos + Vector3(0.0, 2.24, 0.0))
	var bb := _cam.unproject_position(_boss_pos)
	var bt := _cam.unproject_position(_boss_pos + Vector3(0.0, 3.55, 0.0))
	var hpx := absf(hb.y - ht.y)
	var bpx := absf(bb.y - bt.y)
	return {
		"hero_px": snappedf(hpx, 0.1), "hero_pct": snappedf(hpx / 900.0 * 100.0, 0.1),
		"boss_px": snappedf(bpx, 0.1), "boss_pct": snappedf(bpx / 900.0 * 100.0, 0.1),
	}


func _benchmark_gpu_mode(label: String, mode: int, n_frames: int = 120) -> Dictionary:
	_apply_render_candidate(mode, false, false)
	_apply_cam_preset("15pct_medium", mode == 2)
	await _wait_frames(15)  # Warmup pipeline & caches
	var dts: Array[float] = []
	var prev_us := Time.get_ticks_usec()
	for i in range(n_frames):
		_advance_living_scene(float(i) / 60.0)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var now_us := Time.get_ticks_usec()
		dts.append(float(now_us - prev_us) / 1000.0)
		prev_us = now_us
	dts.sort()
	var sum_ms := 0.0
	for v in dts:
		sum_ms += v
	var avg_ms := sum_ms / maxf(1.0, float(dts.size()))
	var p50_ms := dts[dts.size() / 2]
	var p99_idx := mini(dts.size() - 1, int(floor(float(dts.size()) * 0.99)))
	var p99_ms := dts[p99_idx]
	return {
		"mode_label": label,
		"frames_measured": n_frames,
		"avg_frame_ms": snappedf(avg_ms, 0.02),
		"median_frame_ms": snappedf(p50_ms, 0.02),
		"p99_1pct_low_ms": snappedf(p99_ms, 0.02),
		"avg_fps": snappedf(1000.0 / maxf(avg_ms, 0.1), 0.1),
		"one_pct_low_fps": snappedf(1000.0 / maxf(p99_ms, 0.1), 0.1),
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		"objects": Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
		"video_mem_mb": snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / (1024.0 * 1024.0), 0.1),
	}


func _run_v7_acceptance_suite(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var win := get_window()
	win.size = Vector2i(1600, 900)
	_hero_anim_row = 0; _hero_anim_frame = 0
	_boss_anim_row = 0; _boss_anim_frame = 0
	_advance_living_scene(1.6)
	await _wait_frames(8)

	# ITEM #1: V6 vs V7 EXACT SAME BASELINE CAMERA (11.8% Hero!)
	_hero_root.visible = false
	_boss_root.visible = false
	_apply_render_candidate(2, false, false)
	_apply_cam_preset("11_8pct_baseline", true)
	await _wait_frames(6)
	_save_shot(out_dir.path_join("01a_v7_baseline_cam_scene_only.png"))

	_hero_root.visible = true
	_boss_root.visible = true
	_hero_pos = Vector3(-5.80, 0.0, 9.20)
	_boss_pos = Vector3( 5.20, 0.0, 7.60)
	_hero_mat.set_shader_parameter("flip_h", false)
	_boss_mat.set_shader_parameter("flip_h", true)
	_sync_character_lighting()
	await _wait_frames(6)
	_save_shot(out_dir.path_join("01b_v7_baseline_cam_hero_boss.png"))

	# ITEM #9: ALL POST-PROCESSING OFF (DOF=OFF, VolFog=OFF, Aerial=OFF, Bloom=OFF, Grading=OFF!)
	_apply_render_candidate(1, true, false)
	_apply_cam_preset("11_8pct_baseline", false)
	await _wait_frames(6)
	_save_shot(out_dir.path_join("09_v7_all_post_off.png"))

	# Pure Albedo check too
	_hero_root.visible = false
	_boss_root.visible = false
	_apply_render_candidate(2, false, true)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("09b_v7_pure_albedo.png"))

	# SECTION 8: HD-2D RENDER CANDIDATES A / B / C (Exact same fixed camera @ 15% Hero framing!)
	_hero_root.visible = true
	_boss_root.visible = true
	_hero_pos = Vector3(-4.20, 0.0, 8.80)
	_boss_pos = Vector3( 4.10, 0.0, 7.80)
	_sync_character_lighting()
	for pair in [["08a_render_cand_A_v6_pbr.png", 0], ["08b_render_cand_B_hd2d_artistic.png", 1], ["08c_render_cand_C_hd2d_diorama.png", 2]]:
		_apply_render_candidate(pair[1], false, false)
		_apply_cam_preset("15pct_medium", pair[1] == 2)
		await _wait_frames(6)
		_save_shot(out_dir.path_join(pair[0]))

	# ITEM #4: VOLUMETRIC LIGHT, LOCAL FILL & COLOR GRADING INDEPENDENT ABLATION (Exact same baseline cam!)
	_apply_render_candidate(2, false, false)
	_apply_cam_preset("11_8pct_baseline", false)
	_set_lighting_ablation(false, false, false, false, false)
	await _wait_frames(5); _save_shot(out_dir.path_join("04a_light_base_no_beam_no_fill.png"))
	_set_lighting_ablation(true, false, false, false, false)
	await _wait_frames(5); _save_shot(out_dir.path_join("04b_light_calibrated_beam_only.png"))
	_set_lighting_ablation(true, true, false, false, false)
	await _wait_frames(5); _save_shot(out_dir.path_join("04c_light_beam_plus_local_fill.png"))
	_set_lighting_ablation(true, true, true, true, true)
	await _wait_frames(5); _save_shot(out_dir.path_join("04d_light_full_v7_graded.png"))

	# ITEM #6: THREE FIXED-CAMERA CHARACTER SCREEN-HEIGHT RATIOS (11.8% vs 15% vs 18%!)
	_apply_render_candidate(2, false, false)
	_hero_pos = Vector3(-4.40, 0.0, 9.00)
	_boss_pos = Vector3( 4.20, 0.0, 7.80)
	_hero_anim_row = 10; _hero_anim_frame = 3  # Mid-slash pose showing weapon clarity!
	_boss_anim_row = 2;  _boss_anim_frame = 5  # Boss golden sweep pose!
	_advance_living_scene(1.8)
	_sync_character_lighting()
	var cam_metrics := {}
	for cp in [["06a_cam_11_8pct.png", "11_8pct_baseline"], ["06b_cam_15pct.png", "15pct_medium"], ["06c_cam_18pct.png", "18pct_action"]]:
		_apply_cam_preset(cp[1], true)
		await _wait_frames(6)
		cam_metrics[cp[1]] = _measure_hero_boss_px()
		_save_shot(out_dir.path_join(cp[0]))

	# ITEM #3: DEDICATED CRAFT MACROS (Column, Carved Capital, Worn Steps, Hero Altar, Hollow Prie-Dieu & Lectern!)
	_hero_root.visible = false
	_boss_root.visible = false
	_apply_render_candidate(2, false, false)
	# 3A: Compound Pier Shaft (v7_column_limestone) & Trefoil Plinth + Expanded Moss
	_set_cam(Vector3(-8.4, 3.0, 22.8), Vector3(-15.0, 2.5, 16.0), 34.0, false)
	await _wait_frames(5); _save_shot(out_dir.path_join("03a_macro_column_plinth.png"))
	# 3B: Sculpted Stone Capital (v7_carved_limestone) & Organic Tapered Vines
	_set_cam(Vector3(-4.4, 13.8, 16.8), Vector3(-14.6, 17.5, 1.4), 32.0, false)
	await _wait_frames(5); _save_shot(out_dir.path_join("03b_macro_carved_capital_vines.png"))
	# 3C: Dedicated Hero Altar (v7_hero_altar_stone) & Authentic Antique-Brass/Bronze Armillary!
	_set_cam(Vector3(1.1, 4.3, 7.6), Vector3(0.0, 3.8, -2.2), 34.0, false)
	await _wait_frames(5); _save_shot(out_dir.path_join("03c_macro_hero_altar_armillary.png"))
	# 3D: Worn Stair Stone (v7_worn_stair_stone) + Upgraded Gothic Oak Lectern + Censers
	_set_cam(Vector3(-6.2, 3.2, 9.6), Vector3(-9.2, 1.1, 2.2), 36.0, false)
	await _wait_frames(5); _save_shot(out_dir.path_join("03d_macro_worn_stairs_lectern.png"))
	# 3E: Completely Rebuilt Hollow Carved Gothic Oak Prie-Dieu Kneeler (v7_antique_oak!)
	_set_cam(Vector3(-9.2, 2.0, 14.4), Vector3(-12.7, 0.72, 10.6), 30.0, false)
	await _wait_frames(5); _save_shot(out_dir.path_join("03e_macro_hollow_prie_dieu.png"))
	# 3F: 2.5m Recessed Stained Glass + Blind-Arcade Dado + Expanded 3-4m Sill Moss!
	_set_cam(Vector3(-2.4, 7.6, 5.2), Vector3(-2.0, 6.2, -14.2), 40.0, false)
	await _wait_frames(5); _save_shot(out_dir.path_join("03f_macro_window_dado_moss.png"))

	# ITEM #8: CHARACTER LIGHTING-ZONE CONSISTENCY TEST (4 Unobstructed Distinct Illumination Zones!)
	_hero_root.visible = true
	_boss_root.visible = false
	_hero_anim_row = 0; _hero_anim_frame = 2
	_hero_mat.set_shader_parameter("flip_h", false)
	var zones := [
		["08z_zone1_cool_aisle_shadow.png", Vector3(-12.2, 0.0,  6.2), Vector3( 2.8, 2.05, 6.4)],
		["08z_zone2_warm_candle_pool.png",  Vector3( -8.4, 0.0,  2.8), Vector3( 0.0, 2.15, 7.2)],
		["08z_zone3_stained_glass_proj.png",Vector3( -1.2, 0.0,  9.2), Vector3( 0.0, 2.15, 7.2)],
		["08z_zone4_right_rim_shadow.png",  Vector3( 11.2, 0.0, 11.4), Vector3(-1.4, 2.10, 7.0)],
	]
	for zp in zones:
		_hero_pos = zp[1]
		_sync_character_lighting()
		_advance_living_scene(1.8)
		_set_cam(_hero_pos + zp[2], _hero_pos + Vector3(0.0, 1.20, 0.0), 34.0, false)
		await _wait_frames(5)
		_save_shot(out_dir.path_join(zp[0]))

	# ITEM #10: REAL MEASURED GPU FRAME TIME / FPS / 1% LOW / VRAM / DRAW CALLS ACROSS MODES A, B, C!
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	_hero_root.visible = true
	_boss_root.visible = true
	_hero_pos = Vector3(-4.2, 0.0, 8.8)
	_boss_pos = Vector3( 4.1, 0.0, 7.8)
	_sync_character_lighting()
	var bench := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"renderer": "Forward+ (Vulkan)",
		"vsync": "DISABLED",
		"resolution": [1600, 900],
		"camera_ratio_measurements": cam_metrics,
		"modes": {
			"A_v6_pbr_baseline": await _benchmark_gpu_mode("Mode A (V6 PBR Baseline)", 0, 120),
			"B_hd2d_artistic":   await _benchmark_gpu_mode("Mode B (Artistic HD-2D)", 1, 120),
			"C_hd2d_diorama":    await _benchmark_gpu_mode("Mode C (HD-2D + Diorama Grade)", 2, 120),
		},
	}
	var jf := FileAccess.open(out_dir.path_join("v7_perf_benchmark.json"), FileAccess.WRITE)
	jf.store_string(JSON.stringify(bench, "\t"))
	jf.close()
	print("[cathedral_v7] perf: ", JSON.stringify(bench))

	# ITEM #7: REAL PERFECT-PARRY, WEAPON FORGE & BOSS ATTACK COMBAT MOTION CAPTURE (120 frames @ 1280x720 30fps!)
	if OS.get_environment("CD_V7_CAPTURE_VIDEO") == "1":
		var fdir := out_dir.path_join("frames_combat")
		DirAccess.make_dir_recursive_absolute(fdir)
		win.size = Vector2i(1280, 720)
		_apply_render_candidate(2, false, false)
		# Capture at recommended 15% HD-2D combat stage camera!
		_apply_cam_preset("15pct_medium", true)
		await _wait_frames(6)
		var total_f := 120
		for fi in range(total_f):
			var t := float(fi) / 30.0
			_set_combat_choreography(t)
			_advance_living_scene(t)
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			_save_shot(fdir.path_join("f_%04d.png" % fi))
		print("[cathedral_v7] captured %d continuous combat parry/attack/forge frames!" % total_f)

	print("[cathedral_v7] ALL V7 ACCEPTANCE CAPTURES COMPLETE -> ", out_dir)
	get_tree().quit(0)
