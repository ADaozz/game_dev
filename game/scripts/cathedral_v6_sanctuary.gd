extends Node3D
## Cathedral HD-2D V6 — Fixed-Camera Gothic Sanctuary Craftsmanship & Lighting Remaster
## Isolated Benchmark Scene (NEVER modifies frozen V3/V4 baseline or test_chamber.tscn!)
##
## Architectural Craft & Visual Philosophy:
##   * True Gothic compound piers (keeled limestone shafts, recessed trefoil plinths, stone-body acanthus capitals
##     with restrained antique-brass gilding — ZERO metallic pipes!)
##   * 3-tier apse wall (recessed blind-arcade dado + 2.5m deep recessed stained-glass embrasures + upper formerets)
##   * 6-zone cathedral floor architecture (Floor C v2 dark slate aisles, Floor B v2 ceremonial nave & dais,
##     calm readable central combat plaza, monumental 8.8m Sun-Eye carved stone medallion, bevelled overhanging treads!)
##   * Dedicated Hero Gothic Altar matching the counter-rotating Astral Armillary Sphere
##   * Independent hand-painted multi-scale Moss Colony overlay atlas (8 decals across 5 moisture archetypes)
##   * Motivated layered lighting (cool blue-grey architectural fill + stained-glass primary light + warm orange-gold
##     candlelight pools + restrained local purple Armillary glow — ZERO uniform purple fog wash!)
##   * Built to look commercial-grade EVEN WITH DOF=OFF, Bloom=OFF, and VolumetricFog=OFF!
##
## Interactive Keys:
##   A/D/W/S : Move 2D Hero Warrior across combat plaza
##   F1      : Toggle Hero + Boss visibility
##   F2      : Cycle Audit Modes (0=Artistic, 1=All Post OFF, 2=Neutral White Daylight, 3=Pure Albedo)
##   1 / 2 / 3 / 4 : Fixed Combat Camera / Pier+Capital Macro / Altar+Armillary Macro / Window+Dado Macro

const TEX_V6 := "res://assets/textures/cathedral_v6/"
const TEX_V4 := "res://assets/textures/benchmark_v4/"
const TEX_V2 := "res://assets/textures/cathedral_v2/"
const MOD_V6 := "res://assets/models/cathedral_v6/"
const MOD_V4 := "res://assets/models/benchmark_v4/"
const HERO_DIR := "res://assets/sprites/hd2d_hero/"
const BOSS_DIR := "res://assets/sprites/boss/"

const BAY_ZS := [-13.80, -6.30, 1.20, 8.70, 16.20, 23.70, 31.20]
const NAVE_PIER_X := 15.20
const SUN_DIR := Vector3(-0.070, -0.520, 0.851)
const GLASS_PLANE_Z := -16.44

var _world_env: WorldEnvironment
var _env: Environment
var _cam_attr: CameraAttributesPractical
var _cam: Camera3D

# Layered Motivated Lighting Rig (Section 6)
var _cool_fill_dir: DirectionalLight3D
var _clerestory_sun: SpotLight3D
var _triptych_spot: SpotLight3D
var _aisle_rim_l: SpotLight3D
var _aisle_rim_r: SpotLight3D
var _armillary_purple_glow: OmniLight3D
var _combat_clarity_fill: OmniLight3D
var _candle_lights: Array[OmniLight3D] = []
var _candle_base_e: Array[float] = []
var _candle_flames: Array[MeshInstance3D] = []
var _candle_flame_mats: Array[ShaderMaterial] = []
var _candle_base_y: Array[float] = []
var _hero_bounce_light: OmniLight3D

# Material registries for clean Pure Albedo / Neutral / Post-OFF audit toggles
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

# Animated Hero Armillary Rings
var _arm_outer_ring: Node3D
var _arm_inner_ring: Node3D
var _arm_star_orb: Node3D

# 2D Combat Cast: Hero Warrior + Boss Hierarch
var _hero_root: Node3D
var _hero_quad: MeshInstance3D
var _hero_mat: ShaderMaterial
var _hero_frames_alb: Array[Texture2D] = []
var _hero_frames_nrm: Array[Texture2D] = []
var _hero_frames_orm: Array[Texture2D] = []
var _hero_pos := Vector3(-5.80, 0.0, 9.20)

var _boss_root: Node3D
var _boss_quad: MeshInstance3D
var _boss_mat: ShaderMaterial
var _boss_pos := Vector3(5.20, 0.0, 7.60)
var _boss_anim_row := 0
var _boss_anim_frames := 8

var _proj_img_l: Image
var _proj_img_c: Image
var _proj_img_r: Image

var _time_s := 0.0
var _audit_mode := 0  # 0=Artistic, 1=All Post OFF, 2=Neutral White Daylight, 3=Pure Albedo
var _batch_running := false


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.08, 0.10, 0.14))
	_build_environment()
	_load_projection_images()
	_build_materials()
	_assemble_cathedral_architecture()
	_build_exterior_twilight_world()
	_build_independent_moss_overlays()
	_build_ecclesiastical_props_and_banners()
	_build_hanging_vines()
	_build_motivated_beams_and_dust()
	_build_motivated_lighting()
	_build_hero_and_boss()
	_build_camera()
	_apply_camera_main()
	_sync_character_lighting()

	var batch_dir := OS.get_environment("CD_V6_BATCH_DIR")
	if not batch_dir.is_empty():
		_batch_running = true
		call_deferred("_run_v6_acceptance_suite", batch_dir)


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
	# Cool solemn twilight blue-slate sky (ZERO uniform magenta/purple wash!)
	sky_mat.sky_top_color = Color(0.11, 0.16, 0.28)
	sky_mat.sky_horizon_color = Color(0.40, 0.44, 0.54)
	sky_mat.sky_curve = 0.28
	sky_mat.ground_bottom_color = Color(0.14, 0.16, 0.22)
	sky_mat.ground_horizon_color = Color(0.30, 0.34, 0.42)
	sky_mat.ground_curve = 0.24
	var sky := Sky.new()
	sky.sky_material = sky_mat
	_env.background_mode = Environment.BG_SKY
	_env.sky = sky

	# Motivated cool slate-blue architectural ambient fill (deep dramatic Gothic shadow depth, ZERO purple cast!)
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color(0.36, 0.44, 0.58)
	_env.ambient_light_energy = 0.22
	_env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED

	_env.tonemap_mode = Environment.TONE_MAPPER_ACES
	_env.tonemap_exposure = 1.04
	_env.tonemap_white = 5.6

	# Architectural contact SSAO grounding plinths, blind-arcade recesses & stair risers!
	_env.ssao_enabled = true
	_env.ssao_radius = 2.10
	_env.ssao_intensity = 1.55
	_env.ssao_power = 1.35
	_env.ssao_detail = 0.72

	# Restrained indirect bounce (preserves shadow clarity!)
	_env.ssil_enabled = true
	_env.ssil_radius = 5.5
	_env.ssil_intensity = 0.45
	_env.ssil_sharpness = 0.90
	_env.ssil_normal_rejection = 0.85

	# Restrained selective Glow (ONLY touches genuine HDR candle cores & brightest sun-eye highlights!)
	_env.glow_enabled = true
	_env.glow_normalized = true
	_env.glow_intensity = 0.22
	_env.glow_strength = 0.52
	_env.glow_bloom = 0.04
	_env.glow_hdr_threshold = 1.12
	_env.glow_hdr_scale = 1.40
	_env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT

	# Subtle neutral cool-silver Volumetric Fog (50% lighter than V4, ZERO purple fog filter!)
	_env.volumetric_fog_enabled = true
	_env.volumetric_fog_density = 0.0020
	_env.volumetric_fog_albedo = Color(0.56, 0.62, 0.72)
	_env.volumetric_fog_emission = Color(0.035, 0.042, 0.062)
	_env.volumetric_fog_emission_energy = 0.14
	_env.volumetric_fog_anisotropy = 0.68
	_env.volumetric_fog_length = 82.0
	_env.volumetric_fog_sky_affect = 0.12

	_env.adjustment_enabled = true
	_env.adjustment_brightness = 1.00
	_env.adjustment_contrast = 1.03
	_env.adjustment_saturation = 1.00

	# Gameplay-First Diorama DOF: ZERO blur across the entire combat arena (Z = 2..16m)!
	# Only ultra-gentle far depth breathing beyond the stained glass (> 54m) & very near camera edge!
	_cam_attr = CameraAttributesPractical.new()
	_cam_attr.dof_blur_far_enabled = true
	_cam_attr.dof_blur_far_distance = 54.0
	_cam_attr.dof_blur_far_transition = 28.0
	_cam_attr.dof_blur_near_enabled = false
	_cam_attr.dof_blur_amount = 0.018

	_world_env.environment = _env
	_world_env.camera_attributes = _cam_attr
	add_child(_world_env)


func _make_v6_stone(prefix: String, sz: float, n_depth: float, gain: float, tint: Color,
					r_min: float, r_max: float, spec: float, recv_proj: bool,
					proj_str: float = 0.0, vault_dark: float = 0.24, apse_dim: float = 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v6_stone.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex(TEX_V6 + prefix + "_albedo.png"))
	m.set_shader_parameter("normal_tex", _load_tex(TEX_V6 + prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex(TEX_V6 + prefix + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _load_tex(TEX_V6 + prefix + "_ao.png"))
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("pixel_sharpness", 0.86)
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("normal_depth", n_depth)
	m.set_shader_parameter("rough_min", r_min)
	m.set_shader_parameter("rough_max", r_max)
	m.set_shader_parameter("specular_level", spec)
	m.set_shader_parameter("ao_strength", 0.46)
	m.set_shader_parameter("macro_weather_amp", 0.045)
	m.set_shader_parameter("vault_darken_start", 20.5)
	m.set_shader_parameter("vault_darken_strength", vault_dark)
	m.set_shader_parameter("base_damp_strength", 0.20)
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
	_stone_mats.append(m)
	return m


func _make_v6_metal(prefix: String, sz: float, uv_s: float = 1.0, tint: Color = Color(0.98, 0.94, 0.86),
					gain: float = 1.08, env_fill: float = 0.16) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_v6_metal.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex(TEX_V4 + prefix + "_albedo.png"))
	m.set_shader_parameter("normal_tex", _load_tex(TEX_V4 + prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex(TEX_V4 + prefix + "_roughness.png"))
	m.set_shader_parameter("metallic_tex", _load_tex(TEX_V4 + prefix + "_metallic.png"))
	m.set_shader_parameter("oxidation_mask_tex", _load_tex(TEX_V4 + prefix + "_oxidation_mask.png"))
	m.set_shader_parameter("ao_tex", _load_tex(TEX_V4 + prefix + "_ao.png"))
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("uv_scale", uv_s)
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("antique_env_fill", env_fill)
	m.set_shader_parameter("enable_aerial_fog", true)
	_metal_mats.append(m)
	return m


func _make_v6_fabric(prefix: String, sway_amp: float = 0.0, sway_phase: float = 0.0) -> ShaderMaterial:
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


func _make_v6_glass(tag: String, intensity: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_lab_glass.gdshader") as Shader
	m.set_shader_parameter("glass_albedo", _load_tex(TEX_V4 + "glass_" + tag + "_albedo.png"))
	m.set_shader_parameter("glass_mosaic", _load_tex(TEX_V4 + "glass_" + tag + "_mosaic.png"))
	m.set_shader_parameter("raw_unlit", false)
	m.set_shader_parameter("daylight_intensity", intensity)
	m.set_shader_parameter("sun_warmth", 0.24)
	m.set_shader_parameter("lead_darkness", 0.90)
	m.set_shader_parameter("saturation", 0.98)
	m.set_shader_parameter("jamb_vignette", 0.28)
	m.set_shader_parameter("sky_tint", Color(1.02, 0.98, 1.00))
	_glass_mats.append(m)
	return m


func _make_v6_moss_mat(moss_id: String, gain: float = 0.98, tint: Color = Color(0.96, 0.98, 0.94)) -> ShaderMaterial:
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
	# Neutral Cool-Slate Gothic Limestone Suite (ZERO purple tint in Albedo, ZERO metallic sheen on columns!)
	_mat_map["Mat_Wall_Main"]        = _make_v6_stone("v6_wall_main",         384.0, 0.34, 1.00, Color(0.99, 1.00, 1.00), 0.80, 0.95, 0.12, false, 0.0,  0.28, 0.12)
	_mat_map["Mat_Wall_Weathered"]   = _make_v6_stone("v6_wall_weathered",    384.0, 0.38, 0.98, Color(0.98, 0.99, 0.99), 0.82, 0.96, 0.11, false, 0.0,  0.28, 0.10)
	_mat_map["Mat_Column_Stone"]     = _make_v6_stone("v6_column_stone",      384.0, 0.30, 1.00, Color(0.99, 1.00, 1.00), 0.84, 0.96, 0.10, true,  0.40, 0.18, 0.08)
	_mat_map["Mat_Carved_Stone"]     = _make_v6_stone("v6_carved_trim",       384.0, 0.34, 1.02, Color(1.00, 0.99, 0.97), 0.80, 0.94, 0.13, true,  2.20, 0.20, 0.06)

	# 6-Zone Floor Architecture Materials (distinct tactile wear & hierarchy!)
	_mat_map["Mat_Floor_Ceremonial"] = _make_v6_stone("v6_floor_ceremonial",  384.0, 0.32, 1.00, Color(1.00, 0.99, 0.98), 0.72, 0.94, 0.17, true,  3.80, 0.0,  0.0)
	_mat_map["Mat_Floor_Slate"]      = _make_v6_stone("v6_floor_slate",       384.0, 0.30, 0.96, Color(0.98, 0.99, 1.00), 0.76, 0.95, 0.15, true,  2.40, 0.0,  0.0)
	_mat_map["Mat_Floor_Combat"]     = _make_v6_stone("v6_floor_combat_calm", 384.0, 0.26, 1.02, Color(0.99, 0.99, 1.00), 0.75, 0.93, 0.16, true,  3.90, 0.0,  0.0)
	_mat_map["Mat_Floor_Medallion"]  = _make_v6_stone("v6_floor_medallion",   512.0, 0.34, 1.04, Color(1.00, 0.99, 0.97), 0.72, 0.94, 0.18, true,  3.60, 0.0,  0.0)
	_mat_map["Mat_Step_Tread"]       = _make_v6_stone("v6_step_stone",        384.0, 0.32, 1.04, Color(1.00, 0.99, 0.98), 0.74, 0.93, 0.16, true,  3.40, 0.0,  0.0)
	_mat_map["Mat_Step_Riser"]       = _make_v6_stone("v6_step_stone",        384.0, 0.34, 0.90, Color(0.96, 0.97, 0.99), 0.84, 0.96, 0.10, false, 0.0,  0.0,  0.0)

	# Aged Oak Wood for Lecterns & Prie-Dieu Kneelers
	_mat_map["Mat_Wood_Oak"]         = _make_v6_stone("v6_wood_oak",          256.0, 0.28, 1.00, Color(1.00, 0.97, 0.94), 0.76, 0.92, 0.14, false, 0.0,  0.0,  0.0)

	# Restrained Oxidized Antique Brass & Wrought Iron
	_mat_map["Mat_Antique_Gold"]     = _make_v6_metal("antique_brass",   256.0, 1.0,  Color(0.98, 0.94, 0.86), 1.06, 0.16)
	_mat_map["Mat_Wrought_Iron"]     = _make_v6_metal("antique_brass",   256.0, 0.25, Color(0.42, 0.44, 0.50), 0.84, 0.08)
	_mat_map["Mat_Armillary_Atlas"]  = _make_v6_metal("armillary_atlas", 512.0, 1.0,  Color(1.00, 0.96, 0.88), 1.14, 0.20)

	# Jewel-Tone Sun-Eye Triptych Leaded Stained Glass
	_mat_map["Mat_Glass_Center"]     = _make_v6_glass("center", 1.52)
	_mat_map["Mat_Glass_Left"]       = _make_v6_glass("left",   1.34)
	_mat_map["Mat_Glass_Right"]      = _make_v6_glass("right",  1.34)

	# Deep Royal Ecclesiastical Purple Velvet & Gold Bullion Embroidery
	_mat_map["Mat_Banner_Cloth"]     = _make_v6_fabric("sacred_banner", 0.048, 0.0)
	_mat_map["Mat_Altar_Cloth"]      = _make_v6_fabric("altar_cloth",   0.005, 0.6)

	# Animated Abyssal Starfield Crystal Orb inside the Armillary Sphere
	_orb_mat = ShaderMaterial.new()
	_orb_mat.shader = load("res://shaders/hd2d_lab_celestial_orb.gdshader") as Shader
	_orb_mat.set_shader_parameter("raw_unlit", false)
	_orb_mat.set_shader_parameter("pixel_grid", 36.0)
	_orb_mat.set_shader_parameter("nebula_intensity", 1.08)
	_orb_mat.set_shader_parameter("star_intensity", 1.65)
	_orb_mat.set_shader_parameter("rim_intensity", 0.58)
	_mat_map["Mat_Celestial_Orb"]    = _orb_mat

	# Illuminated Parchment, Melted Wax Candles & Glowing Incense Embers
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
	ember_m.emission = Color(1.0, 0.42, 0.10)
	ember_m.emission_energy_multiplier = 2.2
	_mat_map["Mat_Censer_Ember"] = _register_std_mat(ember_m, true, 2.2)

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
	_spawn_glb(MOD_V6, "v6_apse_and_arches.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "ApseAndArchesV6"
	_spawn_glb(MOD_V6, "v6_ribbed_vault.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "RibbedVaultV6"
	_spawn_glb(MOD_V6, "v6_distant_spires.glb", Vector3.ZERO, 0.0, Vector3.ONE, false).name = "DistantSpiresV6"
	_spawn_glb(MOD_V6, "v6_floor_and_dais.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "FloorAndDaisV6"

	# 14 High-Craft Gothic Compound Limestone Piers (ZERO metallic pipe look, stone-body acanthus capitals!)
	var piers_root := Node3D.new()
	piers_root.name = "CompoundPiersV6"
	add_child(piers_root)
	for sx in [-1.0, 1.0]:
		for bz in BAY_ZS:
			var p := _spawn_glb(MOD_V6, "v6_clustered_pier.glb", Vector3(sx * NAVE_PIER_X, 0.0, bz), 0.0, Vector3.ONE, true)
			p.reparent(piers_root)

	# Dedicated Hero Gothic Altar + Split Counter-Rotating Astral Armillary Sphere!
	_spawn_glb(MOD_V6, "v6_hero_altar.glb", Vector3(0.0, 1.00, -2.20), 0.0, Vector3.ONE, true).name = "HeroAltarV6"
	var arm := _spawn_glb(MOD_V6, "v6_armillary_animated.glb", Vector3(0.0, 2.97, -2.20), 0.0, Vector3.ONE, true)
	arm.name = "HeroArmillaryV6"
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
		sm.albedo_color = Color(0.62, 0.70, 0.86)  # Deep solemn twilight slate-blue sky (not bright lilac!)
		mi.material_override = sm
		add_child(mi)


func _spawn_moss_patch(moss_id: String, pos: Vector3, sz: Vector2, rot_deg: Vector3,
					   flip_x: bool = false, gain: float = 0.98) -> void:
	var mi := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = sz
	mi.mesh = qm
	mi.position = pos
	mi.rotation_degrees = rot_deg
	var mat := _make_v6_moss_mat(moss_id, gain)
	mat.set_shader_parameter("flip_x", flip_x)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _build_independent_moss_overlays() -> void:
	# Multi-scale hand-painted Moss Colonies anchored FLUSH onto architectural moisture sources!
	# Uses shader flip_x (NEVER negative scale -> ZERO inverted normals/black patches!) & ZERO floating shrub cards!
	var moss_root := Node3D.new()
	moss_root.name = "IndependentMossColoniesV6"
	add_child(moss_root)

	# 1. Vertical 2-3m moisture-trail moss bands draped FLUSH in front of window sills & blind-arcade cornices (Z = -13.92)!
	_spawn_moss_patch("moss_07_vertical_sill",   Vector3(-11.80, 2.55, -13.92), Vector2(1.95, 3.15), Vector3(0, 0, 0), false, 1.00)
	_spawn_moss_patch("moss_08_vertical_corner", Vector3(  8.95, 2.65, -13.92), Vector2(1.65, 3.05), Vector3(0, 0, 0), true,  0.98)
	_spawn_moss_patch("moss_07_vertical_sill",   Vector3( -3.55, 2.35, -13.92), Vector2(1.80, 2.90), Vector3(0, 0, 0), false, 0.98)
	_spawn_moss_patch("moss_05_seam_horiz",      Vector3(  3.35, 3.52, -13.90), Vector2(2.15, 0.72), Vector3(0, 0, 0), true,  0.98)
	_spawn_moss_patch("moss_05_seam_horiz",      Vector3( -8.10, 3.55, -13.90), Vector2(2.35, 0.78), Vector3(0, 0, 0), false, 0.98)
	# Apse wall-base damp mounds hugging floor-wall seam (Z = -13.86)
	_spawn_moss_patch("moss_03_wall_base",       Vector3(-13.30, 0.85, -13.86), Vector2(3.20, 1.70), Vector3(0, 0, 0), false, 0.98)
	_spawn_moss_patch("moss_03_wall_base",       Vector3( 12.90, 0.85, -13.86), Vector2(2.95, 1.60), Vector3(0, 0, 0), true,  0.96)
	_spawn_moss_patch("moss_01_clump_large",     Vector3(-14.30, 2.15, -13.88), Vector2(2.25, 2.25), Vector3(0, 0, 0), false, 0.96)

	# 2. Foreground & Midground Pier Plinth Moss Cushions FLUSH on octagonal plinth faces (ZERO floating cards!)
	var pier_moss := [
		# Foreground piers (Z = 16.20, r_plinth ~ 1.28 m): flat flush against inner-front chamfered faces!
		["moss_04_pier_plinth",  Vector3(-14.22, 0.68, 17.05), Vector2(1.32, 1.24), Vector3(0,  45, 0), false, 1.00],
		["moss_03_wall_base",    Vector3(-13.92, 0.48, 16.20), Vector2(1.45, 0.88), Vector3(0,  90, 0), false, 1.00],
		["moss_05_seam_horiz",   Vector3(-14.32, 1.62, 17.02), Vector2(1.18, 0.42), Vector3(0,  45, 0), false, 0.98],
		["moss_04_pier_plinth",  Vector3( 14.22, 0.66, 17.05), Vector2(1.28, 1.20), Vector3(0, -45, 0), true,  1.00],
		["moss_05_seam_horiz",   Vector3( 13.92, 1.56, 16.20), Vector2(1.25, 0.44), Vector3(0, -90, 0), true,  0.98],
		# Midground piers (Z = 8.70 & Z = 1.20): flush plinth mounds & climbing damp corner moss!
		["moss_03_wall_base",    Vector3(-13.92, 0.56,  8.70), Vector2(1.65, 0.96), Vector3(0,  90, 0), false, 1.00],
		["moss_02_clump_medium", Vector3(-14.22, 1.02,  9.56), Vector2(1.24, 1.05), Vector3(0,  45, 0), false, 0.98],
		["moss_04_pier_plinth",  Vector3( 14.22, 0.68,  9.56), Vector2(1.36, 1.28), Vector3(0, -45, 0), true,  1.00],
		["moss_03_wall_base",    Vector3( 13.92, 0.54,  8.70), Vector2(1.55, 0.92), Vector3(0, -90, 0), true,  0.98],
		["moss_03_wall_base",    Vector3(-13.92, 0.54,  1.20), Vector2(1.65, 0.96), Vector3(0,  90, 0), true,  0.98],
		["moss_04_pier_plinth",  Vector3( 14.22, 0.66,  2.06), Vector2(1.32, 1.24), Vector3(0, -45, 0), false, 0.98],
		["moss_08_vertical_corner", Vector3(-14.32, 3.45, -6.30), Vector2(1.15, 2.75), Vector3(0, 90, 0), false, 0.96],
	]
	for pm in pier_moss:
		_spawn_moss_patch(pm[0], pm[1], pm[2], pm[3], pm[4], pm[5])

	# 3. Dais Step-Edge & Floor-Corner Creeping Moss Colonies (flush horizontal decals hugging seams & curbs!)
	var floor_moss := [
		["moss_05_seam_horiz",   Vector3( -9.40, 0.025,  1.96), Vector2(2.70, 0.92), Vector3(-90,   4, 0), false, 1.00],
		["moss_06_seam_corner",  Vector3(  8.95, 0.025,  2.12), Vector2(1.90, 1.70), Vector3(-90, -10, 0), true,  1.00],
		["moss_02_clump_medium", Vector3( -7.35, 0.425,  0.62), Vector2(1.60, 1.32), Vector3(-90,  16, 0), false, 0.98],
		["moss_05_seam_horiz",   Vector3(  6.70, 0.625, -0.04), Vector2(2.05, 0.72), Vector3(-90,  -6, 0), true,  0.98],
		# Foreground broken corner curb moss cushions (hug front & top of weathered corner blocks!)
		["moss_03_wall_base",    Vector3(-10.80, 0.46, 15.32), Vector2(2.60, 1.42), Vector3(  0,   4, 0), false, 1.02],
		["moss_02_clump_medium", Vector3( -8.25, 0.025, 15.20), Vector2(1.85, 1.52), Vector3(-90,  14, 0), false, 1.00],
		["moss_03_wall_base",    Vector3( 11.30, 0.46, 15.32), Vector2(2.50, 1.38), Vector3(  0,  -4, 0), true,  1.00],
		["moss_06_seam_corner",  Vector3(  8.65, 0.025, 15.10), Vector2(1.80, 1.60), Vector3(-90, -22, 0), false, 1.00],
		# Floor-margin moss patches spreading organically from damp pier bases!
		["moss_01_clump_large",  Vector3(-13.55, 0.025, 10.30), Vector2(2.30, 2.15), Vector3(-90,  22, 0), false, 1.00],
		["moss_02_clump_medium", Vector3( 13.45, 0.025,  7.25), Vector2(1.95, 1.65), Vector3(-90, -16, 0), true,  1.00],
	]
	for fm in floor_moss:
		_spawn_moss_patch(fm[0], fm[1], fm[2], fm[3], fm[4], fm[5])


func _spawn_flame_quad(pos: Vector3, sz: Vector2, idx: int, inten: float = 2.35) -> void:
	var glow_sh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader
	var fm := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = sz
	fm.mesh = qm
	fm.position = pos
	var fmat := ShaderMaterial.new()
	fmat.shader = glow_sh
	fmat.set_shader_parameter("mode", 0)
	fmat.set_shader_parameter("core_color", Color(1.0, 0.95, 0.76))
	fmat.set_shader_parameter("halo_color", Color(1.0, 0.54, 0.14))
	fmat.set_shader_parameter("intensity", inten)
	fmat.set_shader_parameter("phase", float(idx) * 1.43)
	fm.material_override = fmat
	fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(fm)
	_candle_flames.append(fm)
	_candle_flame_mats.append(fmat)
	_candle_base_y.append(pos.y)


func _build_ecclesiastical_props_and_banners() -> void:
	# 1. Four High-Craft 5-Branch Gothic Candelabras + Rich Warm Orange-Gold Candlelight Pools!
	var cand_specs := [
		[Vector3(-9.60, 0.00,  0.40), 1.46, 24.0, 15.5],
		[Vector3( 9.60, 0.00,  0.40), 1.46, 24.0, 15.5],
		[Vector3(-4.95, 1.00, -2.05), 1.04, 18.0, 12.5],
		[Vector3( 4.95, 1.00, -2.05), 1.04, 18.0, 12.5],
	]
	var flame_arm_x := [0.0, -0.36, 0.36, -0.68, 0.68]
	var flame_arm_y := [3.14, 2.91, 2.89, 2.72, 2.70]
	var f_idx := 0
	for cs in cand_specs:
		var pos: Vector3 = cs[0]
		var sc: float = cs[1]
		_spawn_glb(MOD_V6, "v6_prop_candelabra.glb", pos, 0.0, Vector3.ONE * sc, true).name = "CandelabraV6"
		for k in range(5):
			var fpos := pos + Vector3(flame_arm_x[k] * sc, flame_arm_y[k] * sc, 0.0)
			_spawn_flame_quad(fpos, Vector2(0.52 * sc, 0.64 * sc), f_idx, 2.25)
			f_idx += 1
		var ol := OmniLight3D.new()
		ol.position = pos + Vector3(0.0, 3.05 * sc, 0.72)
		ol.light_color = Color(1.0, 0.64, 0.24)
		ol.light_energy = cs[2]
		ol.omni_range = cs[3]
		ol.omni_attenuation = 1.85
		ol.light_volumetric_fog_energy = 0.55
		ol.shadow_enabled = false
		add_child(ol)
		_candle_lights.append(ol)
		_candle_base_e.append(cs[2])

	# 2. Pierced Brass Incense Censers (香炉) flanking the sanctuary dais steps!
	for cx in [-6.80, 6.80]:
		var cpos := Vector3(cx, 1.00, -0.95)
		_spawn_glb(MOD_V6, "v6_prop_censer.glb", cpos, 15.0 if cx < 0 else -15.0, Vector3.ONE * 1.15, true).name = "IncenseCenserV6"
		var cl := OmniLight3D.new()
		cl.position = cpos + Vector3(0.0, 1.45, 0.25)
		cl.light_color = Color(1.0, 0.50, 0.16)
		cl.light_energy = 7.8
		cl.omni_range = 7.2
		cl.omni_attenuation = 1.85
		cl.light_volumetric_fog_energy = 0.35
		add_child(cl)
		_candle_lights.append(cl)
		_candle_base_e.append(7.8)

	# 3. Carved Oak Scripture Lectern & Abandoned Illuminated Tomes (经架与废弃经书)
	_spawn_glb(MOD_V6, "v6_prop_lectern_tomes.glb", Vector3(-11.80, 0.0, 3.60), 28.0, Vector3.ONE * 1.18, true).name = "ScriptureLecternV6"

	# 4. Weathered Oak & Stone Prie-Dieu Prayer Kneelers (祈祷台) oriented toward Altar in side-aisle margin!
	_spawn_glb(MOD_V6, "v6_prop_prie_dieu.glb", Vector3(-13.20, 0.0, 11.20), -118.0, Vector3.ONE * 1.12, true).name = "PrieDieuLeftV6"
	_spawn_glb(MOD_V6, "v6_prop_prie_dieu.glb", Vector3( 13.20, 0.0, 11.20),  118.0, Vector3.ONE * 1.12, true).name = "PrieDieuRightV6"

	# 5. Asymmetric Melted & Extinguished Wax Candle Clusters (熄灭与微燃蜡烛簇) on dais steps, altar ledges & plinths!
	var c_clusters := [
		[Vector3(-3.35, 1.00, -1.25),  12.0, 1.20, true],
		[Vector3( 3.55, 1.00, -1.15), -24.0, 1.15, true],
		[Vector3(-7.95, 0.20,  1.35),  38.0, 1.10, false],  # extinguished melted cluster!
		[Vector3( 8.20, 0.00,  2.05), -42.0, 1.15, true],
		[Vector3(-12.90, 0.00, 15.20), 18.0, 1.25, false],  # extinguished cluster by foreground pier!
	]
	for cc in c_clusters:
		_spawn_glb(MOD_V6, "v6_prop_candle_cluster.glb", cc[0], cc[1], Vector3.ONE * cc[2], true).name = "CandleClusterV6"
		if cc[3]:
			_spawn_flame_quad(cc[0] + Vector3(0.0, 0.50 * cc[2], 0.0), Vector2(0.26, 0.34), f_idx, 1.95)
			f_idx += 1
			_spawn_flame_quad(cc[0] + Vector3(0.16 * cc[2], 0.40 * cc[2], 0.05), Vector2(0.22, 0.28), f_idx, 1.75)
			f_idx += 1

	# 6. Weathered Chipped Sun-Eye Stone Relief Stele & Fallen Finial Fragment (破损宗教浮雕) by damp right pier!
	_spawn_glb(MOD_V6, "v6_prop_broken_relief.glb", Vector3(12.25, 0.0, 4.10), -34.0, Vector3.ONE * 1.18, true).name = "BrokenReliefV6"

	# 7. Four 3D Gravity-Draped Gold-Embroidered Deep-Purple Sanctuary Banners (subtle sway!)
	var ban_specs := [
		[Vector3(-5.90, 15.80, -12.95),   0.0, 1.05, 0.2],
		[Vector3( 5.90, 15.80, -12.95),   0.0, 1.05, 1.9],
		[Vector3(-13.85, 16.50,  1.20),  20.0, 1.18, 3.1],
		[Vector3( 13.85, 16.50,  1.20), -20.0, 1.18, 4.6],
	]
	for bs in ban_specs:
		var bm := _make_v6_fabric("sacred_banner", 0.048, float(bs[3]))
		_spawn_glb(MOD_V4, "v4_sacred_banner.glb", bs[0], float(bs[1]), Vector3.ONE * float(bs[2]), true, {"Mat_Banner_Cloth": bm}).name = "SacredBannerV6"


func _make_curved_drape_mesh(w: float, h: float, bow_z: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nu := 4
	var nv := 7
	for iv in range(nv):
		for iu in range(nu):
			for q in [[iu, iv], [iu + 1, iv], [iu + 1, iv + 1], [iu, iv], [iu + 1, iv + 1], [iu, iv + 1]]:
				var u := float(q[0]) / float(nu)
				var v := float(q[1]) / float(nv)
				var x := (u - 0.5) * w
				var y := (0.5 - v) * h
				var z := sin(u * PI) * bow_z + sin(v * PI * 1.5) * bow_z * 0.35
				st.set_uv(Vector2(u, v))
				st.add_vertex(Vector3(x, y, z))
	st.generate_normals()
	return st.commit()


func _build_hanging_vines() -> void:
	# Asymmetrical, naturally varied upper hanging cathedral vines anchored STRICTLY under stone capitals & nave arches!
	# (ZERO rectangular vine squares floating mid-wall!)
	var ivy_specs := [
		[Vector3(-14.20, 16.0,  8.35), Vector2(3.0, 7.4), "ivy_px_a.png",  16.0, 0.3],
		[Vector3(-13.95, 17.3,  0.85), Vector2(3.4, 8.8), "ivy_px_b.png",  12.0, 1.7],
		[Vector3(-14.45, 18.2, -6.55), Vector2(2.6, 6.4), "ivy_px_a.png",   9.0, 2.5],
		[Vector3( 14.15, 16.6,  8.15), Vector2(2.8, 6.8), "ivy_px_b.png", -19.0, 2.8],
		[Vector3( 13.90, 16.4,  0.60), Vector2(3.5, 8.9), "ivy_px_a.png", -14.0, 4.1],
		[Vector3( 14.35, 17.8, -6.70), Vector2(2.7, 7.0), "ivy_px_b.png", -11.0, 5.2],
	]
	var sh := load("res://shaders/hd2d_v6_foliage.gdshader") as Shader
	for iv in ivy_specs:
		var sz: Vector2 = iv[1]
		var mat := ShaderMaterial.new()
		mat.shader = sh
		mat.set_shader_parameter("albedo_tex", _load_tex(TEX_V4 + str(iv[2])))
		mat.set_shader_parameter("tint", Color(0.84, 0.90, 0.80))
		mat.set_shader_parameter("sway_amp", 0.062)
		mat.set_shader_parameter("sway_speed", 0.82)
		mat.set_shader_parameter("sway_phase", float(iv[4]))
		mat.set_shader_parameter("enable_aerial_fog", true)
		_foliage_mats.append(mat)
		for layer in [[0.0, 0.0, 1.0], [32.0, -0.32, 0.80]]:
			var mi := MeshInstance3D.new()
			mi.mesh = _make_curved_drape_mesh(sz.x * float(layer[2]), sz.y * float(layer[2]), 0.34)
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


func _build_motivated_beams_and_dust() -> void:
	# 1. Motivated warm golden-daylight clerestory Tyndall sunbeam entering from upper-right vault break!
	_spawn_atmo_sheet(Vector3(7.2, 15.8, -3.2), Vector2(11.5, 34.0), Vector3(8.0, -6.0, -33.0), Color(1.00, 0.88, 0.70), 0.145, 0.44, false, 8.5)
	_spawn_atmo_sheet(Vector3(6.8, 16.0, -3.6), Vector2( 6.4, 30.0), Vector3(8.0, -6.0, -33.0), Color(1.00, 0.93, 0.78), 0.085, 0.50, false, 8.5)

	# 2. Motivated delicate stained-glass upper light shafts (ZERO milky floor blanket!)
	_spawn_atmo_sheet(Vector3(  0.0, 14.5, -10.4), Vector2(11.5, 16.0), Vector3(-16.0, 0.0, -3.5), Color(0.96, 0.82, 0.60), 0.042, 0.24, true, 8.5)
	_spawn_atmo_sheet(Vector3(-10.5, 10.2, -10.8), Vector2( 7.6, 12.0), Vector3(-14.0, 0.0, -3.5), Color(0.58, 0.68, 0.96), 0.032, 0.18, true, 8.0)
	_spawn_atmo_sheet(Vector3( 10.5, 10.2, -10.8), Vector2( 7.6, 12.0), Vector3(-14.0, 0.0, -3.5), Color(0.68, 0.62, 0.92), 0.032, 0.18, true, 8.0)

	# 3. Subtle cool slate-blue depth haze ONLY in outer deep side aisles (ZERO purple veil over nave/altar!)
	_spawn_atmo_sheet(Vector3(-23.0, 6.8, -10.0), Vector2(24.0, 17.0), Vector3(0,  12, 0), Color(0.28, 0.34, 0.48), 0.085, 0.10, true, 10.0)
	_spawn_atmo_sheet(Vector3( 23.0, 6.8, -10.0), Vector2(24.0, 17.0), Vector3(0, -12, 0), Color(0.28, 0.34, 0.48), 0.085, 0.10, true, 10.0)

	# 4. Restrained slow-drifting golden sunlit air dust motes (52 subtle motes, non-distracting!)
	var rng := RandomNumberGenerator.new()
	rng.seed = 6006
	var gsh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader
	var d_quad := QuadMesh.new()
	d_quad.size = Vector2(0.18, 0.18)
	for i in range(52):
		var dm := ShaderMaterial.new()
		dm.shader = gsh
		dm.set_shader_parameter("mode", 1)
		dm.set_shader_parameter("core_color", Color(1.0, 0.94, 0.78))
		dm.set_shader_parameter("halo_color", Color(0.95, 0.82, 0.60))
		dm.set_shader_parameter("intensity", rng.randf_range(0.32, 0.68))
		dm.set_shader_parameter("phase", rng.randf_range(0.0, TAU))
		_dust_mats.append(dm)
		var mi := MeshInstance3D.new()
		mi.mesh = d_quad
		mi.material_override = dm
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var bp := Vector3(rng.randf_range(-13.5, 13.5), rng.randf_range(1.6, 20.0), rng.randf_range(-11.0, 14.5))
		mi.position = bp
		mi.scale = Vector3.ONE * rng.randf_range(0.50, 1.25)
		add_child(mi)
		_dust_motes.append({
			"node": mi, "base": bp,
			"phase": rng.randf_range(0.0, TAU),
			"spd": rng.randf_range(0.22, 0.56),
			"amp": Vector3(rng.randf_range(0.18, 0.45), rng.randf_range(0.12, 0.34), rng.randf_range(0.08, 0.22)),
		})


func _build_motivated_lighting() -> void:
	# LAYER 1: Cool Neutral Blue-Grey Architectural Sky Fill (carves crisp Gothic shadows without purple wash!)
	_cool_fill_dir = DirectionalLight3D.new()
	_cool_fill_dir.name = "CoolArchitecturalSkyFill"
	_cool_fill_dir.light_color = Color(0.72, 0.82, 0.96)
	_cool_fill_dir.light_energy = 0.20
	_cool_fill_dir.light_volumetric_fog_energy = 0.05
	_cool_fill_dir.shadow_enabled = false
	_cool_fill_dir.look_at_from_position(Vector3(6.0, 28.0, 20.0), Vector3(-2.0, 5.0, -10.0), Vector3.UP)
	add_child(_cool_fill_dir)

	# LAYER 2: Focused Clerestory Golden Sunbeam Key (carves dramatic warm-vs-cool chiaroscuro across midground!)
	_clerestory_sun = SpotLight3D.new()
	_clerestory_sun.name = "ClerestorySunKey"
	_clerestory_sun.light_color = Color(1.00, 0.85, 0.62)
	_clerestory_sun.light_energy = 58.0
	_clerestory_sun.spot_range = 64.0
	_clerestory_sun.spot_angle = 36.0
	_clerestory_sun.spot_attenuation = 0.92
	_clerestory_sun.light_volumetric_fog_energy = 1.15
	_clerestory_sun.shadow_enabled = true
	_clerestory_sun.shadow_bias = 0.07
	_clerestory_sun.shadow_blur = 2.6
	_clerestory_sun.look_at_from_position(Vector3(10.8, 23.2, 10.5), Vector3(-8.5, 3.2, 3.5), Vector3.UP)
	add_child(_clerestory_sun)

	# LAYER 3: High Stained-Glass Triptych Primary Religious Light (casts crisp jewel illumination across combat plaza!)
	_triptych_spot = SpotLight3D.new()
	_triptych_spot.name = "StainedGlassPrimaryLight"
	_triptych_spot.light_color = Color(0.98, 0.90, 0.84)
	_triptych_spot.light_energy = 44.0
	_triptych_spot.spot_range = 58.0
	_triptych_spot.spot_angle = 56.0
	_triptych_spot.spot_attenuation = 0.92
	_triptych_spot.light_volumetric_fog_energy = 0.85
	_triptych_spot.light_projector = _load_tex(TEX_V2 + "glass_triptych_cookie.png")
	_triptych_spot.shadow_enabled = true
	_triptych_spot.shadow_bias = 0.07
	_triptych_spot.shadow_blur = 3.0
	_triptych_spot.look_at_from_position(Vector3(0.0, 14.5, -12.6), Vector3(0.0, 0.0, 9.2), Vector3.UP)
	add_child(_triptych_spot)

	# LAYER 4: Deep Cool Slate-Blue Side-Aisle Rim Lights (separates foreground/midground piers from deep side aisles!)
	_aisle_rim_l = SpotLight3D.new()
	_aisle_rim_l.name = "LeftAisleCoolRim"
	_aisle_rim_l.light_color = Color(0.50, 0.66, 0.94)
	_aisle_rim_l.light_energy = 18.0
	_aisle_rim_l.spot_range = 46.0
	_aisle_rim_l.spot_angle = 48.0
	_aisle_rim_l.spot_attenuation = 1.18
	_aisle_rim_l.light_volumetric_fog_energy = 0.32
	_aisle_rim_l.look_at_from_position(Vector3(-30.0, 15.0, 8.0), Vector3(-14.8, 6.0, 4.0), Vector3.UP)
	add_child(_aisle_rim_l)

	_aisle_rim_r = SpotLight3D.new()
	_aisle_rim_r.name = "RightAisleCoolRim"
	_aisle_rim_r.light_color = Color(0.54, 0.70, 0.94)
	_aisle_rim_r.light_energy = 20.0
	_aisle_rim_r.spot_range = 48.0
	_aisle_rim_r.spot_angle = 48.0
	_aisle_rim_r.spot_attenuation = 1.15
	_aisle_rim_r.light_volumetric_fog_energy = 0.28
	_aisle_rim_r.look_at_from_position(Vector3(30.0, 15.0, 10.0), Vector3(14.8, 6.5, 5.0), Vector3.UP)
	add_child(_aisle_rim_r)

	# LAYER 5: Restrained Supernatural Purple Local Glow STRICTLY ON THE ARMILLARY SPHERE (NEVER room-wide!)
	_armillary_purple_glow = OmniLight3D.new()
	_armillary_purple_glow.name = "ArmillaryArcaneLocalGlow"
	_armillary_purple_glow.position = Vector3(0.0, 5.75, -1.85)
	_armillary_purple_glow.light_color = Color(0.68, 0.34, 1.00)
	_armillary_purple_glow.light_energy = 15.5
	_armillary_purple_glow.omni_range = 7.2
	_armillary_purple_glow.omni_attenuation = 1.90
	_armillary_purple_glow.light_volumetric_fog_energy = 0.55
	add_child(_armillary_purple_glow)

	# LAYER 6: Focused Gameplay Combat Arena Fill (brightens combat space cleanly while foreground stays dramatic!)
	_combat_clarity_fill = OmniLight3D.new()
	_combat_clarity_fill.name = "CombatArenaReadabilityFill"
	_combat_clarity_fill.position = Vector3(0.0, 11.5, 8.8)
	_combat_clarity_fill.light_color = Color(0.92, 0.90, 0.88)
	_combat_clarity_fill.light_energy = 14.5
	_combat_clarity_fill.omni_range = 24.0
	_combat_clarity_fill.omni_attenuation = 1.45
	_combat_clarity_fill.light_volumetric_fog_energy = 0.03
	add_child(_combat_clarity_fill)

	_hero_bounce_light = OmniLight3D.new()
	_hero_bounce_light.name = "HeroFloorProjectionBounce"
	_hero_bounce_light.omni_range = 3.4
	_hero_bounce_light.omni_attenuation = 1.80
	_hero_bounce_light.light_energy = 1.15
	_hero_bounce_light.light_volumetric_fog_energy = 0.0
	add_child(_hero_bounce_light)


func _build_hero_and_boss() -> void:
	var spr_sh := load("res://shaders/hd2d_v6_sprite_lit.gdshader") as Shader

	# 1. Player Hero Warrior (2.22 m HD-2D sprite w/ normal & ORM maps)
	for i in range(4):
		_hero_frames_alb.append(_load_tex(HERO_DIR + "hero_h96_mid_idle_%d.png" % i))
		_hero_frames_nrm.append(_load_tex(HERO_DIR + "hero_h96_mid_idle_%d_nrm.png" % i))
		_hero_frames_orm.append(_load_tex(HERO_DIR + "hero_h96_mid_idle_%d_orm.png" % i))

	_hero_root = Node3D.new()
	_hero_root.name = "HeroWarrior2D"
	_hero_root.position = _hero_pos
	add_child(_hero_root)

	_hero_mat = ShaderMaterial.new()
	_hero_mat.shader = spr_sh
	_hero_mat.set_shader_parameter("albedo_tex", _hero_frames_alb[0])
	_hero_mat.set_shader_parameter("normal_tex", _hero_frames_nrm[0])
	_hero_mat.set_shader_parameter("orm_tex", _hero_frames_orm[0])
	_hero_mat.set_shader_parameter("grid_size", Vector2(1.0, 1.0))
	_hero_mat.set_shader_parameter("frame_coord", Vector2(0.0, 0.0))
	_hero_mat.set_shader_parameter("normal_strength", 1.30)
	_sprite_mats.append(_hero_mat)

	var t0 := _hero_frames_alb[0]
	var aspect := float(t0.get_width()) / maxf(1.0, float(t0.get_height()))
	var h_m := 2.24
	var qm := QuadMesh.new()
	qm.size = Vector2(h_m * aspect, h_m)
	_hero_quad = MeshInstance3D.new()
	_hero_quad.mesh = qm
	_hero_quad.position = Vector3(0.0, h_m * 0.485, 0.0)
	_hero_quad.material_override = _hero_mat
	_hero_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_hero_root.add_child(_hero_quad)

	# 2. Sanctuary Boss Hierarch (3.45 m monumental ecclesiastical boss sprite sheet: 12x10 grid!)
	_boss_root = Node3D.new()
	_boss_root.name = "BossHierarch2D"
	_boss_root.position = _boss_pos
	add_child(_boss_root)

	_boss_mat = ShaderMaterial.new()
	_boss_mat.shader = spr_sh
	_boss_mat.set_shader_parameter("albedo_tex", _load_tex(BOSS_DIR + "boss_albedo.png"))
	_boss_mat.set_shader_parameter("normal_tex", _load_tex(BOSS_DIR + "boss_normal.png"))
	_boss_mat.set_shader_parameter("orm_tex", _load_tex(BOSS_DIR + "boss_material.png"))
	_boss_mat.set_shader_parameter("grid_size", Vector2(12.0, 10.0))
	_boss_mat.set_shader_parameter("frame_coord", Vector2(0.0, 0.0))
	_boss_mat.set_shader_parameter("flip_h", true)  # Face left toward Hero!
	_boss_mat.set_shader_parameter("normal_strength", 1.25)
	_boss_mat.set_shader_parameter("rim_color", Color(0.82, 0.66, 0.98))
	_sprite_mats.append(_boss_mat)

	var b_h := 3.55
	var b_w := b_h * (192.0 / 160.0)
	var bq := QuadMesh.new()
	bq.size = Vector2(b_w, b_h)
	_boss_quad = MeshInstance3D.new()
	_boss_quad.mesh = bq
	_boss_quad.position = Vector3(0.0, b_h * 0.455, 0.0)
	_boss_quad.material_override = _boss_mat
	_boss_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_boss_root.add_child(_boss_quad)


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
	if _audit_mode >= 2:
		pc = Color(0.14, 0.14, 0.14)
	var pl := 0.299 * pc.r + 0.587 * pc.g + 0.114 * pc.b
	_hero_mat.set_shader_parameter("stain_bounce", Color(pc.r * 0.55, pc.g * 0.50, pc.b * 0.55))
	if _hero_bounce_light != null:
		_hero_bounce_light.visible = _hero_root.visible and (_audit_mode <= 1)
		_hero_bounce_light.position = _hero_pos + Vector3(0.0, 0.90, 1.10)
		_hero_bounce_light.light_color = Color(clampf(0.45 + pc.r * 0.50, 0.25, 1.0), clampf(0.44 + pc.g * 0.45, 0.25, 0.95), clampf(0.48 + pc.b * 0.50, 0.28, 1.0))
		_hero_bounce_light.light_energy = 0.72 + clampf(pl, 0.0, 0.80) * 0.95


func _build_camera() -> void:
	_cam = Camera3D.new()
	_cam.name = "FixedCombatCamera"
	_cam.near = 0.25
	_cam.far = 220.0
	_cam.current = true
	add_child(_cam)


func _set_cam(pos: Vector3, tgt: Vector3, fov_deg: float, dof_on: bool = true) -> void:
	_cam.fov = fov_deg
	_cam.look_at_from_position(pos, tgt, Vector3.UP)
	if _cam_attr != null:
		_cam_attr.dof_blur_far_enabled = dof_on and (_audit_mode == 0)


func _apply_camera_main() -> void:
	# EXACT same fixed camera as V4 for 1:1 Old-vs-New comparison!
	_set_cam(Vector3(0.0, 5.10, 35.6), Vector3(0.0, 9.25, -6.0), 41.0, true)


func _set_post_effects(dof_on: bool, fog_on: bool, bloom_on: bool) -> void:
	_cam_attr.dof_blur_far_enabled = dof_on
	_env.volumetric_fog_enabled = fog_on
	_env.glow_enabled = bloom_on
	for bn in _beam_nodes:
		bn.visible = fog_on
	for m in _stone_mats:
		m.set_shader_parameter("enable_aerial_fog", fog_on)
	for mm in _metal_mats:
		mm.set_shader_parameter("enable_aerial_fog", fog_on)
	for fm in _fabric_mats:
		fm.set_shader_parameter("enable_aerial_fog", fog_on)
	for ms in _moss_mats:
		ms.set_shader_parameter("enable_aerial_fog", fog_on)
	for fl in _foliage_mats:
		fl.set_shader_parameter("enable_aerial_fog", fog_on)


func _set_audit_mode(mode: int) -> void:
	# 0=Full Artistic Lighting, 1=Artistic w/ ALL Post OFF (DOF/Fog/Bloom OFF),
	# 2=No-Post Neutral White Daylight, 3=True Pure Albedo (Unlit!)
	_audit_mode = mode
	var is_pure := (mode == 3)
	var is_neutral := (mode == 2)

	for arr in [_stone_mats, _metal_mats, _fabric_mats, _moss_mats, _foliage_mats, _sprite_mats]:
		for mat in arr:
			(mat as ShaderMaterial).set_shader_parameter("pure_albedo_mode", is_pure)
	for gm in _glass_mats:
		gm.set_shader_parameter("raw_unlit", is_pure)
	if _orb_mat != null:
		_orb_mat.set_shader_parameter("raw_unlit", is_pure)
	for sd in _std_mats_audit:
		var sm: StandardMaterial3D = sd["mat"]
		if is_pure:
			sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			sm.emission_enabled = false
		else:
			sm.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
			sm.emission_enabled = sd["emis"]
			sm.emission_energy_multiplier = 0.0 if is_neutral else sd["emis_e"]

	if is_pure:
		_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		_env.tonemap_exposure = 1.0
		_env.ssao_enabled = false
		_env.ssil_enabled = false
		_env.adjustment_contrast = 1.0
		_set_post_effects(false, false, false)
		for f in _candle_flames:
			f.visible = false
		for d in _dust_motes:
			(d["node"] as Node3D).visible = false
	elif is_neutral:
		_env.tonemap_mode = Environment.TONE_MAPPER_ACES
		_env.tonemap_exposure = 1.02
		_env.ssao_enabled = true
		_env.ssil_enabled = false
		_env.adjustment_contrast = 1.0
		_env.ambient_light_color = Color(0.88, 0.89, 0.91)
		_env.ambient_light_energy = 0.86
		_set_post_effects(false, false, false)
		_cool_fill_dir.light_color = Color(1.0, 0.99, 0.98)
		_cool_fill_dir.light_energy = 1.10
		_clerestory_sun.light_energy = 0.0
		_triptych_spot.light_energy = 0.0
		_aisle_rim_l.light_energy = 0.0
		_aisle_rim_r.light_energy = 0.0
		_armillary_purple_glow.light_energy = 0.0
		_combat_clarity_fill.light_color = Color.WHITE
		_combat_clarity_fill.light_energy = 26.0
		for ol in _candle_lights:
			ol.light_energy = 0.0
		for f in _candle_flames:
			f.visible = false
		for d in _dust_motes:
			(d["node"] as Node3D).visible = false
		for m in _stone_mats:
			m.set_shader_parameter("proj_strength", 0.0)
			m.set_shader_parameter("apse_backlight_dim", 0.0)
	else:
		_env.tonemap_mode = Environment.TONE_MAPPER_ACES
		_env.tonemap_exposure = 1.04
		_env.ssao_enabled = true
		_env.ssil_enabled = (mode == 0)
		_env.adjustment_contrast = 1.03 if mode == 0 else 1.0
		_env.ambient_light_color = Color(0.36, 0.44, 0.58)
		_env.ambient_light_energy = 0.22
		_set_post_effects(mode == 0, mode == 0, mode == 0)
		_cool_fill_dir.light_color = Color(0.72, 0.82, 0.96)
		_cool_fill_dir.light_energy = 0.20
		_clerestory_sun.light_energy = 58.0
		_triptych_spot.light_energy = 44.0
		_aisle_rim_l.light_energy = 18.0
		_aisle_rim_r.light_energy = 20.0
		_armillary_purple_glow.light_energy = 15.5
		_combat_clarity_fill.light_color = Color(0.92, 0.90, 0.88)
		_combat_clarity_fill.light_energy = 14.5
		for i in range(_candle_lights.size()):
			_candle_lights[i].light_energy = _candle_base_e[i]
		for f in _candle_flames:
			f.visible = true
		for d in _dust_motes:
			(d["node"] as Node3D).visible = (mode == 0)
		(_mat_map["Mat_Wall_Main"] as ShaderMaterial).set_shader_parameter("apse_backlight_dim", 0.14)
		(_mat_map["Mat_Wall_Weathered"] as ShaderMaterial).set_shader_parameter("apse_backlight_dim", 0.12)
		(_mat_map["Mat_Column_Stone"] as ShaderMaterial).set_shader_parameter("apse_backlight_dim", 0.10)
		(_mat_map["Mat_Column_Stone"] as ShaderMaterial).set_shader_parameter("proj_strength", 0.55)
		(_mat_map["Mat_Carved_Stone"] as ShaderMaterial).set_shader_parameter("proj_strength", 2.60)
		(_mat_map["Mat_Floor_Ceremonial"] as ShaderMaterial).set_shader_parameter("proj_strength", 4.60)
		(_mat_map["Mat_Floor_Slate"] as ShaderMaterial).set_shader_parameter("proj_strength", 3.00)
		(_mat_map["Mat_Floor_Combat"] as ShaderMaterial).set_shader_parameter("proj_strength", 4.80)
		(_mat_map["Mat_Floor_Medallion"] as ShaderMaterial).set_shader_parameter("proj_strength", 4.40)
		(_mat_map["Mat_Step_Tread"] as ShaderMaterial).set_shader_parameter("proj_strength", 4.00)
	_sync_character_lighting()


func _advance_living_scene(t: float, walk_bob: float = 0.0) -> void:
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

	# Slow, majestic celestial counter-rotation of the Armillary Sphere rings (Section 8!)
	if _arm_outer_ring != null:
		_arm_outer_ring.rotation = Vector3(sin(t * 0.22) * 0.08, t * 0.24, cos(t * 0.18) * 0.05)
	if _arm_inner_ring != null:
		_arm_inner_ring.rotation = Vector3(t * 0.34, -t * 0.42, sin(t * 0.28) * 0.18)
	if _arm_star_orb != null:
		_arm_star_orb.rotation = Vector3(0.0, t * 0.18, 0.0)

	# Restrained organic candle flicker (NEVER strobing!)
	if _audit_mode <= 1:
		for i in range(_candle_lights.size()):
			var fl := 1.0 + 0.065 * sin(t * 6.4 + i * 2.1) + 0.035 * cos(t * 11.2 + i * 3.7)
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

	# Animate Hero & Boss 2D sprites cleanly
	if _hero_mat != null:
		var fi := int(floor(t * 5.2)) % 4
		_hero_mat.set_shader_parameter("albedo_tex", _hero_frames_alb[fi])
		_hero_mat.set_shader_parameter("normal_tex", _hero_frames_nrm[fi])
		_hero_mat.set_shader_parameter("orm_tex", _hero_frames_orm[fi])
		var h_m := (_hero_quad.mesh as QuadMesh).size.y
		_hero_quad.position.y = h_m * 0.485 + absf(walk_bob) * 0.08
	if _boss_mat != null:
		var bfi: int = int(floor(t * 7.5)) % maxi(1, _boss_anim_frames)
		_boss_mat.set_shader_parameter("frame_coord", Vector2(float(bfi), float(_boss_anim_row)))


func _process(delta: float) -> void:
	if _batch_running:
		return
	_time_s += delta
	var mv := Vector3.ZERO
	if Input.is_key_pressed(KEY_A): mv.x -= 1.0
	if Input.is_key_pressed(KEY_D): mv.x += 1.0
	if Input.is_key_pressed(KEY_W): mv.z -= 1.0
	if Input.is_key_pressed(KEY_S): mv.z += 1.0
	var bob := 0.0
	if mv.length_squared() > 0.01:
		mv = mv.normalized()
		_hero_pos += mv * delta * 5.2
		_hero_pos.x = clampf(_hero_pos.x, -12.4, 12.4)
		_hero_pos.z = clampf(_hero_pos.z, 2.4, 14.4)
		_hero_mat.set_shader_parameter("flip_h", mv.x < -0.05)
		bob = sin(_time_s * 12.0)
		_sync_character_lighting()
	_advance_living_scene(_time_s, bob)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_F1:
				var vis := not _hero_root.visible
				_hero_root.visible = vis
				_boss_root.visible = vis
				_sync_character_lighting()
			KEY_F2:
				_set_audit_mode((_audit_mode + 1) % 4)
			KEY_1: _apply_camera_main()
			KEY_2: _set_cam(Vector3(-4.2, 7.6, 22.8), Vector3(-15.0, 9.5, 16.0), 36.0, false)
			KEY_3: _set_cam(Vector3(0.9, 4.4, 7.8), Vector3(0.0, 3.8, -2.2), 34.0, false)
			KEY_4: _set_cam(Vector3(-3.0, 10.6, 7.5), Vector3(-1.5, 9.8, -14.8), 38.0, false)


func _wait_frames(n: int = 5) -> void:
	for _i in range(n):
		await get_tree().process_frame
		await RenderingServer.frame_post_draw


func _save_shot(path: String) -> void:
	get_viewport().get_texture().get_image().save_png(path)


func _run_v6_acceptance_suite(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var win := get_window()
	win.size = Vector2i(1600, 900)
	_advance_living_scene(1.6, 0.0)
	await _wait_frames(8)

	# 1. Fixed Combat Camera — Scene Only (Full Artistic Lighting, same camera as V4!)
	_hero_root.visible = false
	_boss_root.visible = false
	_set_audit_mode(0)
	_apply_camera_main()
	await _wait_frames(6)
	_save_shot(out_dir.path_join("01_v6_beauty_scene_only.png"))

	# 2. Fixed Combat Camera — Real-Scale Player Warrior + Boss Hierarch Combat Stage (Item #4 & #7!)
	_hero_root.visible = true
	_boss_root.visible = true
	_hero_pos = Vector3(-5.80, 0.0, 9.20)
	_boss_pos = Vector3( 5.20, 0.0, 7.60)
	_hero_mat.set_shader_parameter("flip_h", false)
	_boss_mat.set_shader_parameter("flip_h", true)
	_boss_anim_row = 0; _boss_anim_frames = 8
	_sync_character_lighting()
	_apply_camera_main()
	await _wait_frames(6)
	_save_shot(out_dir.path_join("02_v6_beauty_hero_boss.png"))

	# Record engineering & proportion telemetry
	var h_bot := _cam.unproject_position(_hero_pos)
	var h_top := _cam.unproject_position(_hero_pos + Vector3(0.0, 2.24, 0.0))
	var b_bot := _cam.unproject_position(_boss_pos)
	var b_top := _cam.unproject_position(_boss_pos + Vector3(0.0, 3.55, 0.0))
	var perf := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"renderer": "Forward+",
		"resolution": [1600, 900],
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		"objects": Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
		"video_mem_mb": snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / (1024.0 * 1024.0), 0.1),
		"hero_height_px_900p": snappedf(absf(h_bot.y - h_top.y), 0.1),
		"hero_height_pct": snappedf(absf(h_bot.y - h_top.y) / 900.0 * 100.0, 0.1),
		"boss_height_px_900p": snappedf(absf(b_bot.y - b_top.y), 0.1),
		"boss_height_pct": snappedf(absf(b_bot.y - b_top.y) / 900.0 * 100.0, 0.1),
	}
	var jf := FileAccess.open(out_dir.path_join("v6_perf_stats.json"), FileAccess.WRITE)
	jf.store_string(JSON.stringify(perf, "\t"))
	jf.close()
	print("[cathedral_v6] perf: ", JSON.stringify(perf))

	# 3. Item #2: TRUE PURE ALBEDO SCENE (Same fixed camera, unlit raw Albedo!)
	_hero_root.visible = false
	_boss_root.visible = false
	_set_audit_mode(3)
	_apply_camera_main()
	await _wait_frames(5)
	_save_shot(out_dir.path_join("03_v6_pure_albedo.png"))

	# 4. Item #3: NO-POST NEUTRAL WHITE LIGHT SCENE (Same fixed camera, white daylight, zero fog/bloom/DOF!)
	_set_audit_mode(2)
	_apply_camera_main()
	await _wait_frames(5)
	_save_shot(out_dir.path_join("04_v6_neutral_white_no_post.png"))

	# 5. Item #10: POST-PROCESSING ON vs OFF CONTRAST (Same fixed camera, Full Artistic Lighting!)
	#    10A: ALL OFF (DOF=OFF, VolumetricFog=OFF, AerialFog=OFF, Bloom=OFF!)
	_hero_root.visible = true
	_boss_root.visible = true
	_set_audit_mode(1)
	_apply_camera_main()
	await _wait_frames(6)
	_save_shot(out_dir.path_join("10a_v6_post_all_off.png"))
	#    10B: Fog=ON, Bloom=OFF, DOF=OFF
	_set_audit_mode(0)
	_set_post_effects(false, true, false)
	_apply_camera_main()
	await _wait_frames(5)
	_save_shot(out_dir.path_join("10b_v6_fog_only.png"))
	#    10C: ALL ON (Final Artistic Scene)
	_set_post_effects(true, true, true)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("10c_v6_post_all_on.png"))

	# 6. Item #5: ARCHITECTURAL GEOMETRY & HERO ASSET CLOSE-UPS (5 high-craft closeups!)
	_hero_root.visible = false
	_boss_root.visible = false
	_set_audit_mode(0)
	#   5A: Compound Pier Plinth (carved trefoil niche + moss cushion) & Keeled Limestone Shafts
	_set_cam(Vector3(-8.2, 2.8, 22.8), Vector3(-15.0, 2.2, 16.0), 34.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("05a_macro_pier_plinth_moss.png"))
	#   5B: Stone-Body Gothic Acanthus Capital w/ Restrained Localized Gilding & 3-Order Pointed Arches
	_set_cam(Vector3(-4.2, 13.8, 16.8), Vector3(-14.6, 17.5, 1.4), 32.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("05b_macro_capital_arches.png"))
	#   5C: Deep 2.5m Recessed Stained-Glass Embrasure + Blind-Arcade Dado + Sill Moisture Moss!
	_set_cam(Vector3(-2.6, 8.2, 4.8), Vector3(-1.4, 7.6, -14.5), 40.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("05c_macro_window_dado.png"))
	#   5D: Dedicated Hero Gothic Altar + Rotating Astral Armillary Sphere + Censers & Candle Clusters!
	_set_cam(Vector3(1.1, 4.3, 7.6), Vector3(0.0, 3.8, -2.2), 34.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("05d_macro_hero_altar_armillary.png"))
	#   5E: Zoned Floor (Sun-Eye Medallion + Floor B v2 + Floor C v2) + Bevelled Steps + Ecclesiastical Props!
	_set_cam(Vector3(-5.8, 4.6, 18.2), Vector3(-6.2, 0.8, 4.5), 40.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("05e_macro_props_floor_steps.png"))

	# 7. Item #8: UNOBSTRUCTED MULTI-POSITION PLAYER VISIBILITY TEST (4 extreme arena positions!)
	_hero_root.visible = true
	_boss_root.visible = true
	_boss_pos = Vector3(2.8, 0.0, 5.8)
	_apply_camera_main()
	var test_positions := [
		["08a_pos_far_left.png",   Vector3(-11.4, 0.0, 12.2), false],
		["08b_pos_far_right.png",  Vector3( 11.4, 0.0, 12.2), true],
		["08c_pos_front_mid.png",  Vector3( -1.8, 0.0, 14.0), false],
		["08d_pos_dais_foot.png",  Vector3( -3.4, 0.0,  2.8), false],
	]
	for tp in test_positions:
		_hero_pos = tp[1]
		_hero_mat.set_shader_parameter("flip_h", tp[2])
		_sync_character_lighting()
		await _wait_frames(5)
		_save_shot(out_dir.path_join(tp[0]))

	# 8. Item #9: CONTINUOUS REAL-TIME FIXED-CAMERA COMBAT MOTION CAPTURE (90 frames @ 1280x720 = 3.0s @ 30fps!)
	if OS.get_environment("CD_V6_CAPTURE_VIDEO") == "1":
		var fdir := out_dir.path_join("frames")
		DirAccess.make_dir_recursive_absolute(fdir)
		win.size = Vector2i(1280, 720)
		_set_audit_mode(0)
		_apply_camera_main()
		await _wait_frames(5)
		var total_f := 90
		for fi in range(total_f):
			var u := float(fi) / float(total_f - 1)
			var t := float(fi) / 30.0
			# Hero weaves across the Sun-Eye combat medallion & approaches Boss; Boss performs idle -> attack_sweep -> cast_rift!
			var hx := lerpf(-8.6, 2.2, smoothstep(0.0, 0.65, u)) - smoothstep(0.65, 1.0, u) * 3.4
			var hz := 10.6 - sin(u * PI) * 2.8
			_hero_pos = Vector3(hx, 0.0, hz)
			_hero_mat.set_shader_parameter("flip_h", u > 0.68)
			_boss_pos = Vector3(5.6 - sin(u * PI) * 1.4, 0.0, 7.2 + cos(u * PI) * 0.8)
			if u < 0.30:
				_boss_anim_row = 0; _boss_anim_frames = 8   # idle
			elif u < 0.65:
				_boss_anim_row = 2; _boss_anim_frames = 11  # attack_sweep telegraph + arc!
			else:
				_boss_anim_row = 5; _boss_anim_frames = 11  # cast_rift!
			_sync_character_lighting()
			_advance_living_scene(t, sin(t * 11.5))
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			_save_shot(fdir.path_join("f_%04d.png" % fi))
		print("[cathedral_v6] captured %d continuous fixed-camera combat GPU frames!" % total_f)

	print("[cathedral_v6] ALL V6 ACCEPTANCE CAPTURES COMPLETE -> ", out_dir)
	get_tree().quit(0)
