extends Node3D
## Cathedral HD-2D v4 (FINAL LOCKED SPEC — Heretical Sanctuary / 异神圣堂)
## Octopath Traveler II Tier Hand-Crafted Native Pixel-Art Gothic Cathedral + Soft Interior Mist
##   * Monumental 92m x 76m x 36m open Gothic architecture w/ double open traceried side aisles.
##   * Locked Benchmark v4 native indexed pixel-art material suite (80 global RGBs, lossless + mipmaps,
##     sharp_bilinear_aniso filtering, independent oxidation_mask & embroidery_mask).
##   * Remodeled hero craft GLBs: v4_armillary_sphere (96 px/m), v4_gilded_capital (64 px/m, 14 piers),
##     v4_sacred_banner (64 px/m, 3D gravity pleats + brass grommets), animated abyssal starfield orb.
##   * Soft, poetic multi-plane interior cathedral mist (Forward+ VolumetricFog + 5-plane aerial
##     perspective + depth-feathered choir & nave incense billows + Tyndall sunbeam + bokeh dust).
##
## Interactive keys:
##   A/D/W/S : Walk 2D pixel warrior smoothly across all 3 stained-glass projections
##   F1      : Toggle pure scene-only view (hide/show Hero)
##   F2      : Toggle neutral white daylight audit mode
##   1 / 2 / 3 / 4 : Main Hero / 100% Overscan Vault / Side-Aisle Depth / Upward Vault camera

const TEX_V4 := "res://assets/textures/benchmark_v4/"
const TEX_V2 := "res://assets/textures/cathedral_v2/"
const MOD_V3 := "res://assets/models/cathedral_v3/"
const MOD_V4 := "res://assets/models/benchmark_v4/"
const HERO_DIR := "res://assets/sprites/hd2d_hero/"

const BAY_ZS := [-13.80, -6.30, 1.20, 8.70, 16.20, 23.70, 31.20]
const NAVE_PIER_X := 15.20
const SUN_DIR := Vector3(-0.070, -0.520, 0.851)
const GLASS_PLANE_Z := -16.08

var _world_env: WorldEnvironment
var _env: Environment
var _cam_attr: CameraAttributesPractical
var _cam: Camera3D

var _sky_whisper: DirectionalLight3D
var _clerestory_sun: SpotLight3D
var _aisle_sky_l: SpotLight3D
var _aisle_sky_r: SpotLight3D
var _triptych_spot: SpotLight3D
var _floor_indirect: OmniLight3D
var _candle_lights: Array[OmniLight3D] = []
var _candle_base_e: Array[float] = []
var _candle_flames: Array[MeshInstance3D] = []
var _candle_flame_mats: Array[ShaderMaterial] = []
var _candle_base_y: Array[float] = []
var _hero_bounce_light: OmniLight3D

var _stone_mats: Array[ShaderMaterial] = []
var _metal_mats: Array[ShaderMaterial] = []
var _fabric_mats: Array[ShaderMaterial] = []
var _glass_mats: Array[ShaderMaterial] = []
var _sway_mats: Array[ShaderMaterial] = []
var _beam_mats: Array[ShaderMaterial] = []
var _dust_mats: Array[ShaderMaterial] = []
var _beam_nodes: Array[Node3D] = []
var _sky_panel_mats: Array[StandardMaterial3D] = []
var _orb_mat: ShaderMaterial
var _mat_map := {}

var _hero_root: Node3D
var _hero_quad: MeshInstance3D
var _hero_mat: ShaderMaterial
var _hero_frames_alb: Array[Texture2D] = []
var _hero_frames_nrm: Array[Texture2D] = []
var _hero_frames_orm: Array[Texture2D] = []
var _hero_pos := Vector3(-7.60, 0.0, 8.80)

var _dust_motes: Array[Dictionary] = []
var _proj_img_l: Image
var _proj_img_c: Image
var _proj_img_r: Image

var _time_s := 0.0
var _neutral_mode := false
var _batch_running := false


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.11, 0.10, 0.16))
	_build_environment()
	_load_projection_images()
	_build_materials()
	_assemble_cathedral()
	_build_exterior_twilight_world()
	_build_candelabras_and_banners()
	_build_organic_ivy_and_flora()
	_build_atmospheric_beams_mist_and_dust()
	_build_lighting()
	_build_hero_warrior()
	_build_camera()
	_apply_camera_main()
	_update_hero_projection_tint()

	var batch_dir := OS.get_environment("CD_BATCH_DIR")
	if not batch_dir.is_empty():
		_batch_running = true
		call_deferred("_run_automated_qa", batch_dir)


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
	sky_mat.sky_top_color = Color(0.17, 0.20, 0.33)
	sky_mat.sky_horizon_color = Color(0.56, 0.50, 0.60)
	sky_mat.sky_curve = 0.28
	sky_mat.ground_bottom_color = Color(0.20, 0.19, 0.28)
	sky_mat.ground_horizon_color = Color(0.45, 0.40, 0.52)
	sky_mat.ground_curve = 0.22
	var sky := Sky.new()
	sky.sky_material = sky_mat
	_env.background_mode = Environment.BG_SKY
	_env.sky = sky

	# Velvet twilight-lavender shadow floor (removes harsh black hardness while keeping solemn depth!)
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color(0.33, 0.28, 0.44)
	_env.ambient_light_energy = 0.48
	_env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED

	_env.tonemap_mode = Environment.TONE_MAPPER_ACES
	_env.tonemap_exposure = 1.05
	_env.tonemap_white = 5.4

	# Gentle grounding SSAO (softened from 2.15 -> 1.48 so pier bases & stones never read harsh/inked!)
	_env.ssao_enabled = true
	_env.ssao_radius = 2.60
	_env.ssao_intensity = 1.48
	_env.ssao_power = 1.28
	_env.ssao_detail = 0.65

	# Soft screen-space indirect color bounce
	_env.ssil_enabled = true
	_env.ssil_radius = 7.0
	_env.ssil_intensity = 0.72
	_env.ssil_sharpness = 0.88
	_env.ssil_normal_rejection = 0.82

	# Dreamy Octopath Traveler II softlight halation on candles, stained glass & sun-grazed gold
	_env.glow_enabled = true
	_env.glow_normalized = true
	_env.glow_intensity = 0.40
	_env.glow_strength = 0.68
	_env.glow_bloom = 0.10
	_env.glow_hdr_threshold = 0.96
	_env.glow_hdr_scale = 1.48
	_env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT

	# Tangible Forward+ Interior Cathedral Incense & Sunlit Dust Volumetric Fog (luminous without bleaching glass!)
	_env.volumetric_fog_enabled = true
	_env.volumetric_fog_density = 0.0044
	_env.volumetric_fog_albedo = Color(0.58, 0.50, 0.74)
	_env.volumetric_fog_emission = Color(0.085, 0.068, 0.135)
	_env.volumetric_fog_emission_energy = 0.20
	_env.volumetric_fog_anisotropy = 0.66
	_env.volumetric_fog_length = 84.0
	_env.volumetric_fog_sky_affect = 0.16

	# Balanced painterly film contrast (soft atmospheric air while preserving jewel-tone stained glass!)
	_env.adjustment_enabled = true
	_env.adjustment_brightness = 1.01
	_env.adjustment_contrast = 1.03
	_env.adjustment_saturation = 1.01

	# Delicate optical diorama Depth of Field (keeps combat plaza & altar sharp, softly breathes far apse!)
	_cam_attr = CameraAttributesPractical.new()
	_cam_attr.dof_blur_far_enabled = true
	_cam_attr.dof_blur_far_distance = 45.0
	_cam_attr.dof_blur_far_transition = 32.0
	_cam_attr.dof_blur_near_enabled = true
	_cam_attr.dof_blur_near_distance = 17.5
	_cam_attr.dof_blur_near_transition = 8.0
	_cam_attr.dof_blur_amount = 0.028

	_world_env.environment = _env
	_world_env.camera_attributes = _cam_attr
	add_child(_world_env)


func _make_v4_stone(prefix: String, sz: float, n_depth: float, gain: float, tint: Color,
					recv_proj: bool, proj_str: float = 0.0, vault_dark: float = 0.32, apse_dim: float = 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_bench_stone.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex(TEX_V4 + prefix + "_albedo.png"))
	m.set_shader_parameter("normal_tex", _load_tex(TEX_V4 + prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex(TEX_V4 + prefix + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _load_tex(TEX_V4 + prefix + "_ao.png"))
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("pixel_sharpness", 0.84)
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("normal_depth", n_depth)
	m.set_shader_parameter("rough_min", 0.75)
	m.set_shader_parameter("rough_max", 0.95)
	m.set_shader_parameter("ao_strength", 0.48)
	m.set_shader_parameter("macro_weather_amp", 0.068)
	m.set_shader_parameter("vault_darken_start", 19.5)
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

	m.set_shader_parameter("enable_aerial_fog", true)
	m.set_shader_parameter("aerial_color_far", Color(0.24, 0.20, 0.36))
	m.set_shader_parameter("aerial_color_mist", Color(0.46, 0.37, 0.58))
	m.set_shader_parameter("aerial_color_aisle", Color(0.32, 0.28, 0.46))
	m.set_shader_parameter("aerial_color_ground", Color(0.42, 0.34, 0.52))
	m.set_shader_parameter("aerial_start_dist", 20.0)
	m.set_shader_parameter("aerial_end_dist", 76.0)
	m.set_shader_parameter("aerial_max", 0.42)
	m.set_shader_parameter("aisle_mist_strength", 0.48)
	m.set_shader_parameter("choir_mist_strength", 0.44)
	m.set_shader_parameter("ground_mist_strength", 0.28)
	m.set_shader_parameter("depth_soften_strength", 0.38)
	_stone_mats.append(m)
	return m


func _make_v4_metal(prefix: String, sz: float, uv_s: float = 1.0, tint: Color = Color(1.0, 0.98, 0.94),
					gain: float = 1.16, env_fill: float = 0.26) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_bench_metal.gdshader") as Shader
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
	m.set_shader_parameter("normal_depth", 0.34)
	m.set_shader_parameter("antique_env_fill", env_fill)
	m.set_shader_parameter("enable_aerial_fog", true)
	m.set_shader_parameter("aerial_start_dist", 18.0)
	m.set_shader_parameter("aerial_end_dist", 70.0)
	_metal_mats.append(m)
	return m


func _make_v4_fabric(prefix: String, sway_amp: float = 0.0, sway_phase: float = 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_bench_fabric.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex(TEX_V4 + prefix + "_albedo.png"))
	var base_p := prefix if ResourceLoader.exists(TEX_V4 + prefix + "_normal.png") else "sacred_fabric"
	m.set_shader_parameter("normal_tex", _load_tex(TEX_V4 + base_p + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _load_tex(TEX_V4 + base_p + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _load_tex(TEX_V4 + base_p + "_ao.png"))
	m.set_shader_parameter("embroidery_mask_tex", _load_tex(TEX_V4 + prefix + "_embroidery_mask.png"))
	m.set_shader_parameter("use_embroidery_mask", true)
	m.set_shader_parameter("use_alpha_scissor", true)
	m.set_shader_parameter("normal_depth", 0.24)
	m.set_shader_parameter("self_illum", 0.08)
	m.set_shader_parameter("sway_amp", sway_amp)
	m.set_shader_parameter("sway_phase", sway_phase)
	m.set_shader_parameter("enable_aerial_fog", true)
	m.set_shader_parameter("aerial_color", Color(0.40, 0.33, 0.52))
	m.set_shader_parameter("aerial_start_dist", 18.0)
	m.set_shader_parameter("aerial_end_dist", 70.0)
	_fabric_mats.append(m)
	return m


func _make_glass_mat(tag: String, intensity: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_lab_glass.gdshader") as Shader
	m.set_shader_parameter("glass_albedo", _load_tex(TEX_V4 + "glass_" + tag + "_albedo.png"))
	m.set_shader_parameter("glass_mosaic", _load_tex(TEX_V4 + "glass_" + tag + "_mosaic.png"))
	m.set_shader_parameter("raw_unlit", false)
	m.set_shader_parameter("daylight_intensity", intensity)
	m.set_shader_parameter("sun_warmth", 0.22)
	m.set_shader_parameter("lead_darkness", 0.88)
	m.set_shader_parameter("saturation", 0.96)
	m.set_shader_parameter("jamb_vignette", 0.26)
	m.set_shader_parameter("sky_tint", Color(1.04, 0.96, 0.99))
	_glass_mats.append(m)
	return m


func _make_sway_mat(tex_name: String, t_sz: Vector2, sway_amp: float, sway_spd: float, phase: float,
					anchor_bot: bool, self_illum: float = 0.05, tint: Color = Color.WHITE) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/hd2d_foliage_cloth.gdshader") as Shader
	m.set_shader_parameter("albedo_tex", _load_tex(TEX_V4 + tex_name))
	m.set_shader_parameter("tex_size", t_sz)
	m.set_shader_parameter("tint", tint)
	m.set_shader_parameter("sway_amp", sway_amp)
	m.set_shader_parameter("sway_speed", sway_spd)
	m.set_shader_parameter("sway_phase", phase)
	m.set_shader_parameter("anchor_bottom", anchor_bot)
	m.set_shader_parameter("self_illum", self_illum)
	m.set_shader_parameter("enable_aerial_fog", true)
	m.set_shader_parameter("aerial_color", Color(0.40, 0.34, 0.54))
	m.set_shader_parameter("aerial_start_dist", 18.0)
	m.set_shader_parameter("aerial_end_dist", 70.0)
	_sway_mats.append(m)
	return m


func _build_materials() -> void:
	# Locked Benchmark v4 Native Indexed Pixel-Art Material Suite (80 unique non-glass RGBs!)
	_mat_map["Mat_Wall_Ashlar"]  = _make_v4_stone("stone_wall",   192.0, 0.38, 1.00, Color(0.96, 0.94, 1.00), false, 0.0,  0.34, 0.14)
	_mat_map["Mat_Carved_Stone"] = _make_v4_stone("stone_wall",   192.0, 0.40, 1.06, Color(0.98, 0.96, 1.00), true,  4.40, 0.26, 0.10)
	_mat_map["Mat_Stone_Trim"]   = _make_v4_stone("stone_trim",   256.0, 0.42, 1.06, Color(0.98, 0.96, 1.00), false, 0.0,  0.24, 0.08)
	_mat_map["Mat_Pier_Stone"]   = _make_v4_stone("column_shaft", 192.0, 0.34, 1.02, Color(0.98, 0.96, 1.00), true,  0.75, 0.22, 0.10)
	_mat_map["Mat_Column_Shaft"] = _mat_map["Mat_Pier_Stone"]
	_mat_map["Mat_Floor_Stone"]  = _make_v4_stone("stone_floor",  192.0, 0.40, 0.98, Color(0.96, 0.94, 1.00), true,  6.00, 0.0,  0.0)

	# Tarnished antique brass & wrought pewter-iron w/ independent oxidation_mask
	_mat_map["Mat_Antique_Gold"]    = _make_v4_metal("antique_brass",   256.0, 1.0,  Color(1.00, 0.97, 0.92), 1.16, 0.28)
	_mat_map["Mat_Antique_Brass"]   = _mat_map["Mat_Antique_Gold"]
	_mat_map["Mat_Wrought_Iron"]    = _make_v4_metal("antique_brass",   256.0, 0.25, Color(0.56, 0.58, 0.68), 0.92, 0.18)
	_mat_map["Mat_Armillary_Atlas"] = _make_v4_metal("armillary_atlas", 512.0, 1.0,  Color(1.00, 0.97, 0.92), 1.18, 0.30)

	# 40-color indexed medieval leaded stained-glass lancets (64 px/m!)
	_mat_map["Mat_Glass_Center"] = _make_glass_mat("center", 1.56)
	_mat_map["Mat_Glass_Left"]   = _make_glass_mat("left",   1.38)
	_mat_map["Mat_Glass_Right"]  = _make_glass_mat("right",  1.38)

	# Gold-embroidered purple brocade damask liturgical cloth w/ independent embroidery_mask!
	_mat_map["Mat_Banner_Cloth"] = _make_v4_fabric("sacred_banner", 0.055, 0.0)
	_mat_map["Mat_Altar_Cloth"]  = _make_v4_fabric("altar_cloth",   0.008, 0.7)

	# Restored Abyssal Purple Pixel-Art Starfield Crystal Orb (animated live via time_sec!)
	_orb_mat = ShaderMaterial.new()
	_orb_mat.shader = load("res://shaders/hd2d_lab_celestial_orb.gdshader") as Shader
	_orb_mat.set_shader_parameter("raw_unlit", false)
	_orb_mat.set_shader_parameter("pixel_grid", 34.0)
	_orb_mat.set_shader_parameter("nebula_intensity", 0.98)
	_orb_mat.set_shader_parameter("star_intensity", 1.58)
	_orb_mat.set_shader_parameter("rim_intensity", 0.54)
	_mat_map["Mat_Celestial_Orb"] = _orb_mat

	var wax_m := StandardMaterial3D.new()
	wax_m.albedo_color = Color(0.92, 0.84, 0.70)
	wax_m.roughness = 0.74
	wax_m.emission_enabled = true
	wax_m.emission = Color(1.0, 0.72, 0.36)
	wax_m.emission_energy_multiplier = 0.34
	_mat_map["Mat_Wax_Candle"] = wax_m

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


func _assemble_cathedral() -> void:
	_spawn_glb(MOD_V3, "v3_apse_and_aisles.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "ApseAndAisles"
	_spawn_glb(MOD_V3, "v3_ribbed_vault.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "RibbedVault"
	_spawn_glb(MOD_V3, "v3_distant_spires.glb", Vector3.ZERO, 0.0, Vector3.ONE, false).name = "DistantSpires"
	_spawn_glb(MOD_V3, "v3_floor_dais_altar.glb", Vector3.ZERO, 0.0, Vector3.ONE, true).name = "FloorDaisAltar"

	# 14 towering slender 23.2m clustered Gothic piers crowned w/ remodeled 16-leaf sculpted acanthus capitals!
	var piers_root := Node3D.new()
	piers_root.name = "NavePiers"
	add_child(piers_root)
	for sx in [-1.0, 1.0]:
		for bz in BAY_ZS:
			var p := _spawn_glb(MOD_V3, "v3_pier_slender.glb", Vector3(sx * NAVE_PIER_X, 0.0, bz), 0.0, Vector3.ONE, true)
			p.reparent(piers_root)
			var cap := _spawn_glb(MOD_V4, "v4_gilded_capital.glb", Vector3(sx * NAVE_PIER_X, 16.72, bz), 0.0, Vector3.ONE * 1.12, true)
			cap.reparent(piers_root)

	# Remodeled High-Craft Hero Astral Armillary Sphere (96 px/m engraved brass + purple starfield orb!)
	_spawn_glb(MOD_V4, "v4_armillary_sphere.glb", Vector3(0.0, 2.95, -2.20), 0.0, Vector3.ONE, true).name = "AstralArmillary"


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
		sm.albedo_color = Color(1.30, 1.22, 1.38)
		mi.material_override = sm
		_sky_panel_mats.append(sm)
		add_child(mi)


func _build_candelabras_and_banners() -> void:
	var cand_brass := _make_v4_metal("antique_brass", 256.0, 0.25, Color(1.00, 0.96, 0.90), 1.16, 0.28)
	var cand_specs := [
		[Vector3(-9.60, 0.00,  0.40), 1.48, 12.5, 13.5],
		[Vector3( 9.60, 0.00,  0.40), 1.48, 12.5, 13.5],
		[Vector3(-4.95, 1.00, -2.05), 1.02, 10.5, 10.5],
		[Vector3( 4.95, 1.00, -2.05), 1.02, 10.5, 10.5],
	]
	var flame_arm_x := [0.0, -0.34, 0.34, -0.66, 0.66]
	var flame_arm_y := [3.10, 2.88, 2.88, 2.69, 2.69]
	var glow_sh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader

	var f_idx := 0
	for cs in cand_specs:
		var pos: Vector3 = cs[0]
		var sc: float = cs[1]
		_spawn_glb(MOD_V3, "v3_prop_candelabra.glb", pos, 0.0, Vector3.ONE * sc, true, {"Mat_Antique_Gold": cand_brass}).name = "Candelabra"
		for k in range(5):
			var fm := MeshInstance3D.new()
			var qm := QuadMesh.new()
			qm.size = Vector2(0.56 * sc, 0.68 * sc)
			fm.mesh = qm
			var fpos := pos + Vector3(flame_arm_x[k] * sc, flame_arm_y[k] * sc, 0.0)
			fm.position = fpos
			var fmat := ShaderMaterial.new()
			fmat.shader = glow_sh
			fmat.set_shader_parameter("mode", 0)
			fmat.set_shader_parameter("core_color", Color(1.0, 0.95, 0.78))
			fmat.set_shader_parameter("halo_color", Color(1.0, 0.56, 0.16))
			fmat.set_shader_parameter("intensity", 2.45)
			fmat.set_shader_parameter("phase", float(f_idx) * 1.37)
			fm.material_override = fmat
			fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(fm)
			_candle_flames.append(fm)
			_candle_flame_mats.append(fmat)
			_candle_base_y.append(fpos.y)
			f_idx += 1

		var ol := OmniLight3D.new()
		ol.position = pos + Vector3(0.0, 3.05 * sc, 0.65)
		ol.light_color = Color(1.0, 0.65, 0.28)
		ol.light_energy = cs[2]
		ol.omni_range = cs[3]
		ol.omni_attenuation = 1.85
		ol.light_volumetric_fog_energy = 0.45
		ol.shadow_enabled = false
		add_child(ol)
		_candle_lights.append(ol)
		_candle_base_e.append(cs[2])

	# 4 Remodeled 3D Gravity-Draped Gold-Embroidered Sanctuary Banners (v4_sacred_banner.glb!)
	var ban_specs := [
		[Vector3(-5.90, 15.80, -12.95),   0.0, 1.05, 0.2],
		[Vector3( 5.90, 15.80, -12.95),   0.0, 1.05, 1.9],
		[Vector3(-13.85, 16.50,  1.20),  20.0, 1.18, 3.1],
		[Vector3( 13.85, 16.50,  1.20), -20.0, 1.18, 4.6],
	]
	for bs in ban_specs:
		var bm := _make_v4_fabric("sacred_banner", 0.055, float(bs[3]))
		_spawn_glb(MOD_V4, "v4_sacred_banner.glb", bs[0], float(bs[1]), Vector3.ONE * float(bs[2]), true, {"Mat_Banner_Cloth": bm}).name = "SacredBannerV4"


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


func _build_organic_ivy_and_flora() -> void:
	# Lush 48 px/m native indexed pixel-art ivy curtains (0.0% dark halo!)
	var ivy_specs := [
		[Vector3(-14.15, 15.6,  8.10), Vector2(3.1, 7.6), "ivy_px_a.png",  18.0, 0.3],
		[Vector3(-14.00, 16.8,  0.65), Vector2(3.3, 8.2), "ivy_px_b.png",  14.0, 1.7],
		[Vector3(-14.40, 17.6, -6.65), Vector2(3.0, 7.4), "ivy_px_a.png",  10.0, 2.5],
		[Vector3( 14.15, 15.8,  8.10), Vector2(3.2, 7.8), "ivy_px_b.png", -18.0, 2.8],
		[Vector3( 14.00, 16.6,  0.65), Vector2(3.4, 8.4), "ivy_px_a.png", -14.0, 4.1],
		[Vector3( 14.40, 17.4, -6.65), Vector2(3.0, 7.2), "ivy_px_b.png", -10.0, 5.2],
		[Vector3( -9.20, 21.2, -13.65), Vector2(2.8, 6.2), "ivy_px_b.png",  0.0, 2.2],
		[Vector3(  9.40, 20.9, -13.65), Vector2(2.8, 6.4), "ivy_px_a.png",  0.0, 5.0],
	]
	for iv in ivy_specs:
		var sz: Vector2 = iv[1]
		var mat := _make_sway_mat(str(iv[2]), Vector2(115, 278), 0.075, 0.88, float(iv[4]), false, 0.04, Color(0.90, 0.92, 0.86))
		for layer in [[0.0, 0.0, 1.0], [34.0, -0.35, 0.84]]:
			var mi := MeshInstance3D.new()
			mi.mesh = _make_curved_drape_mesh(sz.x * float(layer[2]), sz.y * float(layer[2]), 0.36)
			mi.position = iv[0] + Vector3(0.0, 0.0, float(layer[1]))
			mi.rotation_degrees.y = float(iv[3]) + float(layer[0])
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)

	var flora_specs := [
		[Vector3(-11.4, 0.44, 15.6), Vector2(1.45, 1.18), "flora_px_iris.png",  0.2],
		[Vector3( -9.4, 0.36, 15.5), Vector2(1.22, 0.98), "flora_px_grass.png", 1.1],
		[Vector3( -7.4, 0.30, 15.5), Vector2(1.08, 0.86), "flora_px_iris.png",  2.4],
		[Vector3(  7.6, 0.30, 15.5), Vector2(1.16, 0.94), "flora_px_grass.png", 3.2],
		[Vector3(  9.8, 0.38, 15.6), Vector2(1.42, 1.16), "flora_px_iris.png",  4.0],
		[Vector3( 12.0, 0.44, 15.6), Vector2(1.28, 1.04), "flora_px_grass.png", 5.1],
		[Vector3( -8.6, 0.56,  1.52), Vector2(1.12, 0.90), "flora_px_grass.png", 0.8],
		[Vector3( -6.2, 0.78,  0.88), Vector2(1.05, 0.84), "flora_px_iris.png",  1.9],
		[Vector3(  6.4, 0.78,  0.88), Vector2(1.08, 0.86), "flora_px_iris.png",  2.7],
		[Vector3(  8.8, 0.56,  1.54), Vector2(1.18, 0.94), "flora_px_grass.png", 3.9],
		[Vector3(-13.8, 0.40,  8.55), Vector2(1.24, 0.98), "flora_px_grass.png", 1.5],
		[Vector3( 13.8, 0.40,  8.55), Vector2(1.24, 0.98), "flora_px_iris.png",  4.4],
	]
	for fl in flora_specs:
		var sz: Vector2 = fl[1]
		var mat := _make_sway_mat(str(fl[2]), Vector2(60, 48), 0.04, 1.35, float(fl[3]), true, 0.08, Color(0.95, 0.93, 0.86))
		for ang_y in [-16.0, 22.0]:
			var mi := MeshInstance3D.new()
			mi.mesh = _make_curved_drape_mesh(sz.x, sz.y, 0.14)
			mi.position = fl[0]
			mi.rotation_degrees.y = ang_y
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


func _build_atmospheric_beams_mist_and_dust() -> void:
	# 1. Poetic warm rose-champagne diagonal Tyndall sunbeam entering from upper-right clerestory break (REF 03/01!)
	_spawn_atmo_sheet(Vector3(7.4, 15.8, -3.2), Vector2(13.0, 36.0), Vector3(8.0, -6.0, -33.0), Color(0.96, 0.78, 0.76), 0.155, 0.40, false, 8.5)
	_spawn_atmo_sheet(Vector3(6.8, 16.0, -3.6), Vector2( 7.2, 32.0), Vector3(8.0, -6.0, -33.0), Color(1.00, 0.87, 0.76), 0.085, 0.48, false, 8.5)

	# 2. Delicate volumetric stained-glass air bloom (keeps jewel glass crisp, never milky!)
	_spawn_atmo_sheet(Vector3(  0.0, 12.6, -10.0), Vector2(15.5, 22.0), Vector3(-16.0, 0.0, -3.5), Color(0.68, 0.46, 0.82), 0.032, 0.22, true, 8.5)
	_spawn_atmo_sheet(Vector3(  0.0, 16.2, -10.5), Vector2( 9.5, 10.5), Vector3(  0.0, 0.0,  0.0), Color(0.96, 0.74, 0.50), 0.036, 0.14, true, 8.5)
	_spawn_atmo_sheet(Vector3(-10.5,  9.5, -10.6), Vector2( 9.0, 14.5), Vector3(-14.0, 0.0, -3.5), Color(0.54, 0.46, 0.84), 0.034, 0.18, true, 8.0)
	_spawn_atmo_sheet(Vector3( 10.5,  9.5, -10.6), Vector2( 9.0, 14.5), Vector3(-14.0, 0.0, -3.5), Color(0.70, 0.48, 0.82), 0.034, 0.18, true, 8.0)

	# 3. Layered LOW-ALTITUDE & SIDE-AISLE sanctuary incense mist (matching REF 03/01: pools near floor/altar/aisles, leaves upper glass jewel-clear!)
	#    - Low choir incense pillow pooling behind the altar & candelabra (Y = 0..7.5m, stays BELOW the stained glass!)
	_spawn_atmo_sheet(Vector3(  0.0, 3.2,  -8.6), Vector2(48.0,  8.4), Vector3.ZERO, Color(0.46, 0.36, 0.60), 0.135, 0.14, true, 10.5)
	#    - Mid-nave low drifting incense veil hugging dais steps & flanking candelabra pools
	_spawn_atmo_sheet(Vector3(  0.0, 2.4,   1.8), Vector2(46.0,  7.4), Vector3.ZERO, Color(0.44, 0.35, 0.58), 0.088, 0.14, true, 10.0)
	#    - Gentle foreground air haze softening the transition between foreground piers & plaza
	_spawn_atmo_sheet(Vector3(  0.0, 2.4,  11.2), Vector2(44.0,  7.2), Vector3.ZERO, Color(0.38, 0.31, 0.50), 0.048, 0.12, true,  9.5)
	#    - Deep open side-aisle atmospheric mist curtains & high vault twilight haze
	_spawn_atmo_sheet(Vector3(-22.0, 6.6, -10.0), Vector2(26.0, 18.0), Vector3(0, 12, 0), Color(0.40, 0.35, 0.58), 0.130, 0.10, true, 10.0)
	_spawn_atmo_sheet(Vector3( 22.0, 6.6, -10.0), Vector2(26.0, 18.0), Vector3(0,-12, 0), Color(0.40, 0.35, 0.58), 0.130, 0.10, true, 10.0)
	_spawn_atmo_sheet(Vector3(  0.0, 28.0, -8.5), Vector2(42.0, 18.0), Vector3.ZERO, Color(0.34, 0.28, 0.48), 0.105, 0.10, true, 11.0)

	# 4. Delicate slow-drifting circular bokeh golden dust motes floating through the misty sanctuary!
	var rng := RandomNumberGenerator.new()
	rng.seed = 2026
	var gsh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader
	var d_quad := QuadMesh.new()
	d_quad.size = Vector2(0.22, 0.22)
	for i in range(85):
		var dm := ShaderMaterial.new()
		dm.shader = gsh
		dm.set_shader_parameter("mode", 1)
		dm.set_shader_parameter("core_color", Color(1.0, 0.93, 0.76))
		dm.set_shader_parameter("halo_color", Color(0.90, 0.72, 0.62))
		dm.set_shader_parameter("intensity", rng.randf_range(0.36, 0.82))
		dm.set_shader_parameter("phase", rng.randf_range(0.0, TAU))
		_dust_mats.append(dm)
		var mi := MeshInstance3D.new()
		mi.mesh = d_quad
		mi.material_override = dm
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var bp := Vector3(rng.randf_range(-14.5, 14.5), rng.randf_range(1.2, 22.0), rng.randf_range(-11.5, 16.5))
		mi.position = bp
		mi.scale = Vector3.ONE * rng.randf_range(0.55, 1.45)
		add_child(mi)
		_dust_motes.append({
			"node": mi, "base": bp,
			"phase": rng.randf_range(0.0, TAU),
			"spd": rng.randf_range(0.26, 0.68),
			"amp": Vector3(rng.randf_range(0.22, 0.55), rng.randf_range(0.15, 0.42), rng.randf_range(0.10, 0.28)),
		})


func _build_lighting() -> void:
	_sky_whisper = DirectionalLight3D.new()
	_sky_whisper.name = "TwilightSkyWhisper"
	_sky_whisper.light_color = Color(0.80, 0.78, 0.95)
	_sky_whisper.light_energy = 0.25
	_sky_whisper.light_volumetric_fog_energy = 0.08
	_sky_whisper.shadow_enabled = false
	_sky_whisper.look_at_from_position(Vector3(4.0, 26.0, 18.0), Vector3(-2.0, 6.0, -10.0), Vector3.UP)
	add_child(_sky_whisper)

	# SOURCE 1A — Warm dawn-champagne clerestory sunlight cutting diagonally through volumetric mist!
	_clerestory_sun = SpotLight3D.new()
	_clerestory_sun.name = "ClerestoryBreakSunlight"
	_clerestory_sun.light_color = Color(1.0, 0.80, 0.58)
	_clerestory_sun.light_energy = 56.0
	_clerestory_sun.spot_range = 62.0
	_clerestory_sun.spot_angle = 46.0
	_clerestory_sun.spot_attenuation = 0.90
	_clerestory_sun.light_volumetric_fog_energy = 0.85
	_clerestory_sun.shadow_enabled = true
	_clerestory_sun.shadow_bias = 0.08
	_clerestory_sun.shadow_blur = 3.5
	_clerestory_sun.look_at_from_position(Vector3(10.5, 22.8, 12.5), Vector3(-15.2, 7.6, 5.2), Vector3.UP)
	add_child(_clerestory_sun)

	# SOURCE 1B/1C — Soft twilight skylight from open double side aisles (balanced right pier color!)
	_aisle_sky_l = SpotLight3D.new()
	_aisle_sky_l.name = "LeftAisleTwilightRim"
	_aisle_sky_l.light_color = Color(0.68, 0.71, 0.94)
	_aisle_sky_l.light_energy = 15.0
	_aisle_sky_l.spot_range = 42.0
	_aisle_sky_l.spot_angle = 54.0
	_aisle_sky_l.spot_attenuation = 1.22
	_aisle_sky_l.light_volumetric_fog_energy = 0.32
	_aisle_sky_l.look_at_from_position(Vector3(-31.0, 14.5, 6.0), Vector3(-15.0, 6.0, 2.0), Vector3.UP)
	add_child(_aisle_sky_l)

	_aisle_sky_r = SpotLight3D.new()
	_aisle_sky_r.name = "RightAisleTwilightRim"
	_aisle_sky_r.light_color = Color(0.76, 0.75, 0.94)
	_aisle_sky_r.light_energy = 32.0
	_aisle_sky_r.spot_range = 56.0
	_aisle_sky_r.spot_angle = 54.0
	_aisle_sky_r.spot_attenuation = 1.05
	_aisle_sky_r.light_volumetric_fog_energy = 0.28
	_aisle_sky_r.look_at_from_position(Vector3(5.5, 16.5, 22.0), Vector3(15.2, 10.5, 3.5), Vector3.UP)
	add_child(_aisle_sky_r)

	# SOURCE 2 — Transmitted colored stained-glass forward bounce illuminating the misty nave!
	_triptych_spot = SpotLight3D.new()
	_triptych_spot.name = "TriptychGlassTransmission"
	_triptych_spot.light_color = Color(0.95, 0.80, 0.94)
	_triptych_spot.light_energy = 34.0
	_triptych_spot.spot_range = 54.0
	_triptych_spot.spot_angle = 58.0
	_triptych_spot.spot_attenuation = 1.00
	_triptych_spot.light_volumetric_fog_energy = 0.78
	_triptych_spot.light_projector = _load_tex(TEX_V2 + "glass_triptych_cookie.png")
	_triptych_spot.shadow_enabled = true
	_triptych_spot.shadow_bias = 0.08
	_triptych_spot.shadow_blur = 3.8
	_triptych_spot.look_at_from_position(Vector3(0.0, 14.2, -12.6), Vector3(-1.2, 0.0, 9.5), Vector3.UP)
	add_child(_triptych_spot)

	_floor_indirect = OmniLight3D.new()
	_floor_indirect.name = "NaveFloorIndirectBounce"
	_floor_indirect.position = Vector3(0.0, 19.5, 2.5)
	_floor_indirect.light_color = Color(0.72, 0.65, 0.86)
	_floor_indirect.light_energy = 24.0
	_floor_indirect.omni_range = 52.0
	_floor_indirect.omni_attenuation = 1.25
	_floor_indirect.light_volumetric_fog_energy = 0.18
	add_child(_floor_indirect)

	_hero_bounce_light = OmniLight3D.new()
	_hero_bounce_light.name = "HeroFloorProjectionBounce"
	_hero_bounce_light.omni_range = 3.4
	_hero_bounce_light.omni_attenuation = 1.80
	_hero_bounce_light.light_energy = 1.25
	_hero_bounce_light.light_volumetric_fog_energy = 0.0
	add_child(_hero_bounce_light)


func _build_hero_warrior() -> void:
	for i in range(4):
		_hero_frames_alb.append(_load_tex(HERO_DIR + "hero_h96_mid_idle_%d.png" % i))
		_hero_frames_nrm.append(_load_tex(HERO_DIR + "hero_h96_mid_idle_%d_nrm.png" % i))
		_hero_frames_orm.append(_load_tex(HERO_DIR + "hero_h96_mid_idle_%d_orm.png" % i))

	_hero_root = Node3D.new()
	_hero_root.name = "HeroWarrior2D"
	_hero_root.position = _hero_pos
	add_child(_hero_root)

	_hero_mat = ShaderMaterial.new()
	_hero_mat.shader = load("res://shaders/hd2d_sprite_lit.gdshader") as Shader
	_hero_mat.set_shader_parameter("albedo_tex", _hero_frames_alb[0])
	_hero_mat.set_shader_parameter("normal_tex", _hero_frames_nrm[0])
	_hero_mat.set_shader_parameter("orm_tex", _hero_frames_orm[0])
	_hero_mat.set_shader_parameter("normal_strength", 1.35)
	_hero_mat.set_shader_parameter("cel_steps", 4.0)
	_hero_mat.set_shader_parameter("cel_blend", 0.50)
	_hero_mat.set_shader_parameter("shadow_lift", 0.24)
	_hero_mat.set_shader_parameter("shadow_tint", Color(0.28, 0.24, 0.38))
	_hero_mat.set_shader_parameter("rim_strength", 0.82)

	var t0 := _hero_frames_alb[0]
	var aspect := float(t0.get_width()) / maxf(1.0, float(t0.get_height()))
	var h_m := 2.22
	var qm := QuadMesh.new()
	qm.size = Vector2(h_m * aspect, h_m)
	_hero_quad = MeshInstance3D.new()
	_hero_quad.mesh = qm
	_hero_quad.position = Vector3(0.0, h_m * 0.485, 0.0)
	_hero_quad.material_override = _hero_mat
	_hero_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_hero_root.add_child(_hero_quad)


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


func _update_hero_projection_tint() -> void:
	if _hero_root == null:
		return
	_hero_root.position = _hero_pos
	for m in _stone_mats:
		m.set_shader_parameter("hero_world_pos", _hero_pos)
		m.set_shader_parameter("hero_shadow_active", 1.0 if _hero_root.visible else 0.0)
	var pc := _sample_glass_proj_at_world(_hero_pos + Vector3(0.0, 0.20, 0.0))
	if _neutral_mode:
		pc = Color(0.16, 0.16, 0.16)
	var pl := 0.299 * pc.r + 0.587 * pc.g + 0.114 * pc.b
	var psat := Color(
		clampf(pl + (pc.r - pl) * 1.48, 0.0, 1.0),
		clampf(pl + (pc.g - pl) * 1.48, 0.0, 1.0),
		clampf(pl + (pc.b - pl) * 1.48, 0.0, 1.0)
	)
	_hero_mat.set_shader_parameter("stain_bounce", Color(psat.r * 0.78, psat.g * 0.66, psat.b * 0.78))
	_hero_mat.set_shader_parameter("rim_color", Color(clampf(0.48 + psat.r * 0.72, 0, 1.2), clampf(0.42 + psat.g * 0.60, 0, 1.1), clampf(0.56 + psat.b * 0.76, 0, 1.2)))
	if _hero_bounce_light != null:
		_hero_bounce_light.visible = _hero_root.visible and (not _neutral_mode)
		_hero_bounce_light.position = _hero_pos + Vector3(0.0, 0.88, 1.15)
		_hero_bounce_light.light_color = Color(clampf(0.38 + psat.r * 0.62, 0.20, 1.0), clampf(0.32 + psat.g * 0.54, 0.18, 0.90), clampf(0.42 + psat.b * 0.64, 0.20, 1.0))
		_hero_bounce_light.light_energy = 0.85 + clampf(pl, 0.0, 0.85) * 1.15


func _build_camera() -> void:
	_cam = Camera3D.new()
	_cam.name = "MainCamera"
	_cam.near = 0.25
	_cam.far = 220.0
	_cam.current = true
	add_child(_cam)


func _set_cam(pos: Vector3, tgt: Vector3, fov_deg: float, dof_on: bool = true) -> void:
	_cam.fov = fov_deg
	_cam.look_at_from_position(pos, tgt, Vector3.UP)
	if _cam_attr != null:
		_cam_attr.dof_blur_far_enabled = dof_on
		_cam_attr.dof_blur_near_enabled = dof_on


func _apply_camera_main() -> void:
	_set_cam(Vector3(0.0, 5.10, 35.6), Vector3(0.0, 9.25, -6.0), 41.0, true)


func _set_neutral_audit(enabled: bool) -> void:
	_neutral_mode = enabled
	if enabled:
		_env.ambient_light_color = Color(0.84, 0.85, 0.88)
		_env.ambient_light_energy = 0.92
		_env.volumetric_fog_enabled = false
		_env.glow_enabled = false
		_env.ssil_enabled = false
		_env.adjustment_contrast = 1.0
		_sky_whisper.light_color = Color(1.0, 0.99, 0.98)
		_sky_whisper.light_energy = 1.15
		_clerestory_sun.light_energy = 0.0
		_aisle_sky_l.light_energy = 0.0
		_aisle_sky_r.light_energy = 0.0
		_triptych_spot.light_energy = 0.0
		_floor_indirect.light_color = Color.WHITE
		_floor_indirect.light_energy = 22.0
		for ol in _candle_lights:
			ol.light_energy = 0.0
		for bn in _beam_nodes:
			bn.visible = false
		for m in _stone_mats:
			m.set_shader_parameter("enable_aerial_fog", false)
			m.set_shader_parameter("proj_strength", 0.0)
			m.set_shader_parameter("apse_backlight_dim", 0.0)
		for mm in _metal_mats:
			mm.set_shader_parameter("enable_aerial_fog", false)
		for fm in _fabric_mats:
			fm.set_shader_parameter("enable_aerial_fog", false)
		for sm in _sway_mats:
			sm.set_shader_parameter("enable_aerial_fog", false)
	else:
		_env.ambient_light_color = Color(0.33, 0.28, 0.44)
		_env.ambient_light_energy = 0.48
		_env.volumetric_fog_enabled = true
		_env.glow_enabled = true
		_env.ssil_enabled = true
		_env.adjustment_contrast = 1.03
		_sky_whisper.light_color = Color(0.80, 0.78, 0.95)
		_sky_whisper.light_energy = 0.25
		_clerestory_sun.light_energy = 56.0
		_aisle_sky_l.light_energy = 15.0
		_aisle_sky_r.light_energy = 32.0
		_triptych_spot.light_energy = 34.0
		_floor_indirect.light_color = Color(0.72, 0.65, 0.86)
		_floor_indirect.light_energy = 24.0
		for i in range(_candle_lights.size()):
			_candle_lights[i].light_energy = _candle_base_e[i]
		for bn in _beam_nodes:
			bn.visible = true
		for m in _stone_mats:
			m.set_shader_parameter("enable_aerial_fog", true)
		for mm in _metal_mats:
			mm.set_shader_parameter("enable_aerial_fog", true)
		for fm in _fabric_mats:
			fm.set_shader_parameter("enable_aerial_fog", true)
		(_mat_map["Mat_Wall_Ashlar"] as ShaderMaterial).set_shader_parameter("apse_backlight_dim", 0.14)
		(_mat_map["Mat_Carved_Stone"] as ShaderMaterial).set_shader_parameter("apse_backlight_dim", 0.10)
		(_mat_map["Mat_Pier_Stone"] as ShaderMaterial).set_shader_parameter("apse_backlight_dim", 0.10)
		(_mat_map["Mat_Floor_Stone"] as ShaderMaterial).set_shader_parameter("proj_strength", 6.00)
		(_mat_map["Mat_Carved_Stone"] as ShaderMaterial).set_shader_parameter("proj_strength", 4.40)
		(_mat_map["Mat_Pier_Stone"] as ShaderMaterial).set_shader_parameter("proj_strength", 0.75)
		for sm in _sway_mats:
			sm.set_shader_parameter("enable_aerial_fog", true)
	_update_hero_projection_tint()


func _advance_living_scene(t: float, walk_bob: float = 0.0) -> void:
	for gm in _glass_mats:
		gm.set_shader_parameter("time_sec", t)
	for sm in _sway_mats:
		sm.set_shader_parameter("time_sec", t)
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

	if not _neutral_mode:
		for i in range(_candle_lights.size()):
			var fl := 1.0 + 0.09 * sin(t * 7.2 + i * 2.1) + 0.05 * cos(t * 13.7 + i * 4.3)
			_candle_lights[i].light_energy = _candle_base_e[i] * fl
	for k in range(_candle_flames.size()):
		var f := _candle_flames[k]
		var sy := 1.0 + 0.13 * sin(t * 9.5 + k * 1.7)
		f.scale = Vector3(1.0 + 0.05 * cos(t * 11.3 + k), sy, 1.0)
		f.position.y = _candle_base_y[k] + (sy - 1.0) * 0.09

	for d in _dust_motes:
		var nd: MeshInstance3D = d["node"]
		var bp: Vector3 = d["base"]
		var ph: float = d["phase"]
		var sp: float = d["spd"]
		var ap: Vector3 = d["amp"]
		nd.position = bp + Vector3(sin(t * sp + ph) * ap.x, cos(t * sp * 0.72 + ph) * ap.y, sin(t * sp * 0.55 - ph) * ap.z)

	var fi := int(floor(t * 5.2)) % 4
	_hero_mat.set_shader_parameter("albedo_tex", _hero_frames_alb[fi])
	_hero_mat.set_shader_parameter("normal_tex", _hero_frames_nrm[fi])
	_hero_mat.set_shader_parameter("orm_tex", _hero_frames_orm[fi])
	var h_m := (_hero_quad.mesh as QuadMesh).size.y
	_hero_quad.position.y = h_m * 0.485 + absf(walk_bob) * 0.085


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
		_hero_pos.x = clampf(_hero_pos.x, -13.2, 13.2)
		_hero_pos.z = clampf(_hero_pos.z, 2.4, 14.4)
		_hero_mat.set_shader_parameter("flip_h", mv.x < -0.05)
		bob = sin(_time_s * 12.0)
		_update_hero_projection_tint()
	_advance_living_scene(_time_s, bob)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_F1:
				_hero_root.visible = not _hero_root.visible
				_update_hero_projection_tint()
			KEY_F2:
				_set_neutral_audit(not _neutral_mode)
			KEY_1: _apply_camera_main()
			KEY_2: _set_cam(Vector3(0.0, 8.8, 39.2), Vector3(0.0, 13.8, -8.0), 56.0, false)
			KEY_3: _set_cam(Vector3(-5.8, 6.2, 22.8), Vector3(-25.0, 9.2, -13.0), 47.0, true)
			KEY_4: _set_cam(Vector3(0.0, 4.2, 23.5), Vector3(0.0, 27.5, -4.0), 58.0, false)


func _wait_frames(n: int = 5) -> void:
	for _i in range(n):
		await get_tree().process_frame
		await RenderingServer.frame_post_draw


func _save_shot(path: String) -> void:
	get_viewport().get_texture().get_image().save_png(path)


func _run_automated_qa(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var win := get_window()
	win.size = Vector2i(1600, 900)
	_advance_living_scene(1.4, 0.0)
	await _wait_frames(8)

	# 1. Pure standalone SCENE-ONLY hero shot
	_hero_root.visible = false
	_update_hero_projection_tint()
	_apply_camera_main()
	await _wait_frames(6)
	_save_shot(out_dir.path_join("01_scene_only_hero.png"))

	# 2. Full Hero Beauty shot + performance telemetry
	_hero_root.visible = true
	_hero_pos = Vector3(-7.60, 0.0, 8.80)
	_hero_mat.set_shader_parameter("flip_h", false)
	_update_hero_projection_tint()
	_apply_camera_main()
	await _wait_frames(6)
	_save_shot(out_dir.path_join("02_hero_beauty.png"))

	var p_bot := _cam.unproject_position(_hero_pos)
	var p_top := _cam.unproject_position(_hero_pos + Vector3(0.0, 2.20, 0.0))
	var hero_px := absf(p_bot.y - p_top.y)
	var perf := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"renderer": "Forward+",
		"resolution": [1600, 900],
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		"objects": Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
		"video_mem_mb": snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / (1024.0 * 1024.0), 0.1),
		"hero_height_px_900p": snappedf(hero_px, 0.1),
		"hero_height_pct": snappedf(hero_px / 900.0 * 100.0, 0.1),
		"built_space_m": [92.0, 76.0, 36.0],
	}
	var jf := FileAccess.open(out_dir.path_join("perf_stats.json"), FileAccess.WRITE)
	jf.store_string(JSON.stringify(perf, "\t"))
	jf.close()
	print("[cathedral_v4] perf: ", JSON.stringify(perf))

	# 3. 100% Built Space Overscan + Soaring 35.6m Ribbed Vault
	_set_cam(Vector3(0.0, 8.8, 39.2), Vector3(0.0, 14.0, -8.0), 56.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("03_overscan_100pct_vault.png"))

	# 4. Neutral White Daylight Audit
	_apply_camera_main()
	_set_neutral_audit(true)
	_cam_attr.dof_blur_far_enabled = false
	_cam_attr.dof_blur_near_enabled = false
	await _wait_frames(5)
	_save_shot(out_dir.path_join("04_neutral_white_audit.png"))
	_set_neutral_audit(false)

	# 5. Deep Double Open Side-Aisle Depth View
	_set_cam(Vector3(-5.8, 6.2, 22.8), Vector3(-25.0, 9.2, -13.0), 47.0, true)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("05_side_aisle_depth.png"))

	# 6. Macro 1: 40-Color Indexed Leaded Stained Glass & Engaged Banner
	_set_cam(Vector3(-2.6, 13.6, 6.5), Vector3(-2.0, 13.8, -15.8), 33.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("06_macro_stained_glass.png"))

	# 7. Macro 2: Fluted Pier, Sculpted 16-Leaf Acanthus Capital, Draped Embroidered Banner & Lush Ivy
	_set_cam(Vector3(-3.8, 13.4, 16.5), Vector3(-14.2, 16.2, 1.2), 30.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("07_macro_stone_capital.png"))

	# 8. Macro 3: Blind-Tracery Altar, Embroidered Runners, Hero Armillary v4 & Starfield Orb
	_set_cam(Vector3(0.8, 4.4, 7.6), Vector3(0.0, 3.8, -2.2), 33.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("08_macro_altar_armillary.png"))

	# 9. Macro 4: Optical Stained-Glass Floor Projection on Calmed Flagstones + Iris Flora
	_hero_root.visible = false
	_update_hero_projection_tint()
	_set_cam(Vector3(-4.2, 4.6, 19.8), Vector3(-1.5, 0.3, 8.2), 38.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("09_macro_floor_proj_flora.png"))

	# 10. Hero Dynamic Tint Proof A: Warm AMBER center projection
	_hero_root.visible = true
	_hero_pos = Vector3(-1.1, 0.0, 10.6)
	_hero_mat.set_shader_parameter("flip_h", false)
	_update_hero_projection_tint()
	_set_cam(Vector3(-1.1, 2.35, 16.6), Vector3(-1.1, 1.25, 10.6), 31.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("10_hero_amber_beam.png"))

	# 11. Hero Dynamic Tint Proof B: Cool INDIGO-AMETHYST left projection
	_hero_pos = Vector3(-9.6, 0.0, 4.8)
	_hero_mat.set_shader_parameter("flip_h", false)
	_update_hero_projection_tint()
	_set_cam(Vector3(-9.6, 2.35, 10.8), Vector3(-9.6, 1.25, 4.8), 31.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("11_hero_violet_beam.png"))

	# 12. Dramatic Upward View into 35.6m Misty Ribbed Vault
	_set_cam(Vector3(0.0, 4.2, 23.5), Vector3(0.0, 27.5, -4.0), 58.0, false)
	await _wait_frames(5)
	_save_shot(out_dir.path_join("12_vault_upward.png"))

	# 13. Continuous Real-Time Motion Video Capture (120 frames @ 1280x720 = 4.00s @ 30fps!)
	if OS.get_environment("CD_CAPTURE_VIDEO") == "1":
		var fdir := out_dir.path_join("frames")
		DirAccess.make_dir_recursive_absolute(fdir)
		win.size = Vector2i(1280, 720)
		await _wait_frames(5)
		var total_f := 120
		for fi in range(total_f):
			var u := float(fi) / float(total_f - 1)
			var t := float(fi) / 30.0
			var cam_x := sin(u * TAU) * 2.40
			var cam_y := 5.10 + sin(u * PI) * 0.55
			var cam_z := 35.6 - sin(u * PI) * 3.40
			_set_cam(Vector3(cam_x, cam_y, cam_z), Vector3(cam_x * 0.25, 9.25, -6.0), 41.0, true)
			var hx := lerpf(-10.8, 10.2, u)
			var hz := 8.8 + sin(u * PI * 2.0) * 1.6
			_hero_pos = Vector3(hx, 0.0, hz)
			_hero_mat.set_shader_parameter("flip_h", false)
			_update_hero_projection_tint()
			_advance_living_scene(t, sin(t * 11.5))
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			_save_shot(fdir.path_join("f_%04d.png" % fi))
		print("[cathedral_v4] captured %d continuous GPU video frames!" % total_f)

	print("[cathedral_v4] ALL QA CAPTURES COMPLETE -> ", out_dir)
	get_tree().quit(0)
