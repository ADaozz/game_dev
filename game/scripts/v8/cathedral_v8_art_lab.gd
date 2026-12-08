extends Node3D
## Cathedral HD-2D V8 Gate E1.1 — Isolated Environment Art & Pixel Rendering Laboratory
##
## Strictly isolated from formal V7.1 scenes and global project.godot settings!
## Reuses exact V7.1 architectural GLBs, physical dimensions (4.0m metric box UVs),
## and exact CAM_B_V7_1_FINAL framing at 1600x900 Forward+ (Vulkan).
##
## Zero characters, zero Boss, zero combat VFX, zero volumetric fog, zero bloom,
## zero SSAO/SSIL, zero DOF, zero color grading, zero fullscreen pixelation or
## camera downscaling shortcuts. Pure Albedo unshaded rendering for honest evaluation.
##
## Interactive Controls (when launched without CD_V8_ART_LAB_OUT_DIR):
##   1 / 2 / 3 / 4 : V7.1 Original | V8 E1 Prior | V8 E1.1 Cand A | V8 E1.1 Cand B
##   5             : V8 E1.1 Depth-Matched Experimental Pairing (Wall/Floor 24, Col/Altar 32)
##   Q/W/E/R/T/Y/N : Density 16 / 24 / 32 / 48 / 64 / 96 px/m / Native Recovered
##   F1 / F2 / F3  : Sampler NEAREST | NEAREST_MIPMAP | NEAREST_MIPMAP_ANISO
##   C             : Cycle Camera (CAM B / Wall / Floor / Column / Altar)
##   H             : Toggle Minimal HUD

const MOD_V7_1 := "res://assets/models/cathedral_v7_1/"
const MOD_V7 := "res://assets/models/cathedral_v7/"
const MOD_V6 := "res://assets/models/cathedral_v6/"
const TEX_V7 := "res://assets/textures/cathedral_v7/"
const TEX_V6 := "res://assets/textures/cathedral_v6/"
const TEX_V4 := "res://assets/textures/benchmark_v4/"

const BAY_ZS := [-13.80, -6.30, 1.20, 8.70, 16.20, 23.70, 31.20]
const NAVE_PIER_X := 15.20

# Exact V7.1 locked CAM B camera contract
const CAM_PRESETS := {
	"cam_b":  {"pos": Vector3(0.0, 4.35, 30.2),  "tgt": Vector3(0.0, 5.65, -3.5),   "fov": 40.0},
	"wall":   {"pos": Vector3(-5.5, 5.4, -5.2),  "tgt": Vector3(-5.5, 5.4, -14.0),  "fov": 34.0},
	"floor":  {"pos": Vector3(0.0, 3.0, 17.2),   "tgt": Vector3(0.0, 0.0, 8.4),     "fov": 38.0},
	"column": {"pos": Vector3(-8.8, 5.2, 14.0),  "tgt": Vector3(-15.2, 5.2, 8.7),   "fov": 34.0},
	"altar":  {"pos": Vector3(1.5, 3.2, 4.6),    "tgt": Vector3(0.0, 2.15, -2.2),   "fov": 32.0},
}
const CAM_ORDER := ["cam_b", "wall", "floor", "column", "altar"]

const SAMPLER_SHADERS := {
	"nearest": "res://shaders/cathedral_v8/v8_lab_albedo_nearest.gdshader",
	"nearest_mipmap": "res://shaders/cathedral_v8/v8_lab_albedo_nearest_mipmap.gdshader",
	"nearest_mipmap_aniso": "res://shaders/cathedral_v8/v8_lab_albedo_nearest_mipmap_aniso.gdshader",
}

var _repo_root: String = ""
var _cam: Camera3D
var _world_env: WorldEnvironment
var _hud_layer: CanvasLayer
var _status_lbl: Label

var _arch_nodes: Array[Node3D] = []
var _shaders: Dictionary = {}
var _tex_cache: Dictionary = {}  # key: "abs_path|mipmaps_bool" -> ImageTexture
var _slot_mats: Dictionary = {}  # material_slot_name -> ShaderMaterial

var _cur_pack: String = "v8_e1_1_cand_a"
var _cur_density: String = "32"  # "16", "24", "32", "48", "64", "96", "native"
var _cur_sampler: String = "nearest_mipmap_aniso"
var _cur_cam_idx: int = 0
var _hud_visible: bool = true
var _batch_running: bool = false


func _ready() -> void:
	# Resolve repository root cleanly from res:// (game/ -> parent is repo root)
	var game_dir := ProjectSettings.globalize_path("res://").rstrip("/\\")
	_repo_root = game_dir.get_base_dir()

	RenderingServer.set_default_clear_color(Color(0.05, 0.06, 0.08))
	_load_shaders()
	_build_pure_albedo_environment()
	_build_camera()
	_assemble_v7_1_architecture()
	_build_hud()

	_apply_configuration(_cur_pack, _cur_density, _cur_sampler)
	_apply_camera(CAM_ORDER[_cur_cam_idx])

	var batch_dir := OS.get_environment("CD_V8_ART_LAB_OUT_DIR")
	if not batch_dir.is_empty():
		_batch_running = true
		_hud_visible = false
		_status_lbl.visible = false
		call_deferred("_run_automated_capture_suite", batch_dir)


func _load_shaders() -> void:
	for k in SAMPLER_SHADERS.keys():
		_shaders[k] = load(str(SAMPLER_SHADERS[k])) as Shader


func _build_pure_albedo_environment() -> void:
	_world_env = WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.05, 0.06, 0.08)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	# Linear tonemapper + ALL post effects OFF = 100% pure unpolluted Albedo!
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_exposure = 1.0
	env.ssao_enabled = false
	env.ssil_enabled = false
	env.glow_enabled = false
	env.volumetric_fog_enabled = false
	env.adjustment_enabled = false
	_world_env.environment = env
	add_child(_world_env)


func _build_camera() -> void:
	_cam = Camera3D.new()
	_cam.name = "ArtLabCamera"
	_cam.near = 0.25
	_cam.far = 220.0
	_cam.current = true
	add_child(_cam)


func _apply_camera(preset_key: String, offset: Vector3 = Vector3.ZERO) -> void:
	var p: Dictionary = CAM_PRESETS[preset_key]
	_cam.fov = float(p["fov"])
	_cam.look_at_from_position(p["pos"] + offset, p["tgt"] + offset, Vector3.UP)


func _spawn_glb(dir_p: String, glb_name: String, pos: Vector3 = Vector3.ZERO) -> Node3D:
	var ps := load(dir_p + glb_name) as PackedScene
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	add_child(inst)
	_arch_nodes.append(inst)
	return inst


func _assemble_v7_1_architecture() -> void:
	# Exact V7.1 geometry & physical dimensions (zero characters, zero Boss, zero VFX/beams/dust!)
	_spawn_glb(MOD_V6, "v6_apse_and_arches.glb").name = "ApseAndArches"
	_spawn_glb(MOD_V6, "v6_ribbed_vault.glb").name = "RibbedVault"
	_spawn_glb(MOD_V6, "v6_floor_and_dais.glb").name = "FloorAndDais"

	for sx in [-1.0, 1.0]:
		for bz in BAY_ZS:
			_spawn_glb(MOD_V7_1, "v7_1_clustered_pier.glb", Vector3(sx * NAVE_PIER_X, 0.0, bz))

	_spawn_glb(MOD_V7, "v7_hero_altar.glb", Vector3(0.0, 1.00, -2.20)).name = "HeroAltar"
	_spawn_glb(MOD_V6, "v6_armillary_animated.glb", Vector3(0.0, 2.97, -2.20)).name = "HeroArmillary"


func _load_runtime_texture(abs_or_res_path: String, use_mipmaps: bool) -> Texture2D:
	var abs_p := ProjectSettings.globalize_path(abs_or_res_path) if abs_or_res_path.begins_with("res://") else abs_or_res_path
	var key := "%s|%s" % [abs_p, "mip" if use_mipmaps else "nomip"]
	if _tex_cache.has(key):
		return _tex_cache[key] as Texture2D

	var img := Image.new()
	var err := ERR_FILE_NOT_FOUND
	if FileAccess.file_exists(abs_p):
		err = img.load(abs_p)
	if err != OK:
		push_warning("[v8_art_lab] Missing texture: " + abs_p)
		img = Image.create(16, 16, false, Image.FORMAT_RGBA8)
		img.fill(Color(0.55, 0.20, 0.55))
	else:
		if img.is_compressed():
			img.decompress()
		if use_mipmaps:
			img.generate_mipmaps()
		else:
			img.clear_mipmaps()

	var tex := ImageTexture.create_from_image(img)
	_tex_cache[key] = tex
	return tex


func _make_lab_mat(tex_path: String, sampler_key: String, uv_s: float = 1.0,
				   v_min: float = 0.0, v_max: float = 1.0,
				   tint: Color = Color.WHITE, gain: float = 1.0) -> ShaderMaterial:
	var use_mips := (sampler_key != "nearest")
	var m := ShaderMaterial.new()
	m.shader = _shaders[sampler_key] as Shader
	m.set_shader_parameter("albedo_tex", _load_runtime_texture(tex_path, use_mips))
	m.set_shader_parameter("uv_scale", uv_s)
	m.set_shader_parameter("v_min", v_min)
	m.set_shader_parameter("v_max", v_max)
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	return m


func _e1_1_tex(asset_id: String, density: String) -> String:
	var base_dir := _repo_root.path_join("assets/environment/cathedral_v8/native_pixel_sources/e1_1")
	if density == "native":
		var p_rec := base_dir.path_join("%s_recovered_native.png" % asset_id)
		if FileAccess.file_exists(p_rec):
			return p_rec
		return base_dir.path_join("%s_dens_32pxm_128.png" % asset_id)
	var px_by_d := {"16": 64, "24": 96, "32": 128, "48": 192, "64": 256, "96": 384}
	var px: int = px_by_d.get(density, 128)
	return base_dir.path_join("%s_dens_%spxm_%d.png" % [asset_id, density, px])


func _e1_prior_tex(asset_id: String) -> String:
	# Prior V8 E1 64 px/m (256px) mechanical candidate outputs
	return _repo_root.path_join("assets/environment/cathedral_v8/native_pixel_sources/%s_native_256.png" % asset_id)


func _build_material_map(pack: String, density: String, sampler_key: String) -> Dictionary:
	var mp := {}

	# Secondary non-stone cathedral surfaces kept consistent Pure Albedo across all packs
	mp["Mat_Glass_Center"]    = _make_lab_mat(TEX_V4 + "glass_center_albedo.png", sampler_key, 1.0, 0.0, 1.0, Color(0.75, 0.75, 0.78), 1.0)
	mp["Mat_Glass_Left"]      = _make_lab_mat(TEX_V4 + "glass_left_albedo.png",   sampler_key, 1.0, 0.0, 1.0, Color(0.75, 0.75, 0.78), 1.0)
	mp["Mat_Glass_Right"]     = _make_lab_mat(TEX_V4 + "glass_right_albedo.png",  sampler_key, 1.0, 0.0, 1.0, Color(0.75, 0.75, 0.78), 1.0)
	mp["Mat_Antique_Gold"]    = _make_lab_mat(TEX_V7 + "v7_antique_brass_albedo.png", sampler_key, 1.0, 0.0, 1.0, Color(0.90, 0.90, 0.85), 1.0)
	mp["Mat_Armillary_Atlas"] = _make_lab_mat(TEX_V7 + "v7_armillary_atlas_albedo.png", sampler_key, 1.0, 0.0, 1.0, Color(0.92, 0.92, 0.88), 1.0)
	mp["Mat_Altar_Cloth"]     = _make_lab_mat(TEX_V4 + "altar_cloth_albedo.png", sampler_key, 1.0, 0.0, 1.0, Color(0.95, 0.95, 0.95), 1.0)
	var orb_m := StandardMaterial3D.new()
	orb_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	orb_m.albedo_color = Color(0.24, 0.18, 0.42)
	mp["Mat_Celestial_Orb"] = orb_m

	if pack == "v7_1_original":
		mp["Mat_Wall_Main"]        = _make_lab_mat(TEX_V6 + "v6_wall_main_albedo.png",         sampler_key)
		mp["Mat_Wall_Weathered"]   = _make_lab_mat(TEX_V6 + "v6_wall_weathered_albedo.png",    sampler_key)
		mp["Mat_Column_Stone"]     = _make_lab_mat(TEX_V7 + "v7_column_limestone_albedo.png",  sampler_key)
		mp["Mat_Carved_Stone"]     = _make_lab_mat(TEX_V7 + "v7_carved_limestone_albedo.png",  sampler_key)
		mp["Mat_Hero_Altar_Stone"] = _make_lab_mat(TEX_V7 + "v7_hero_altar_stone_albedo.png",  sampler_key)
		mp["Mat_Floor_Combat"]     = _make_lab_mat(TEX_V6 + "v6_floor_combat_calm_albedo.png", sampler_key)
		mp["Mat_Floor_Ceremonial"] = _make_lab_mat(TEX_V6 + "v6_floor_ceremonial_albedo.png",  sampler_key)
		mp["Mat_Floor_Slate"]      = _make_lab_mat(TEX_V6 + "v6_floor_slate_albedo.png",       sampler_key)
		mp["Mat_Floor_Medallion"]  = _make_lab_mat(TEX_V6 + "v6_floor_medallion_albedo.png",   sampler_key, 1.0)
		mp["Mat_Step_Tread"]       = _make_lab_mat(TEX_V7 + "v7_worn_stair_stone_albedo.png",  sampler_key)
		mp["Mat_Step_Riser"]       = _make_lab_mat(TEX_V7 + "v7_worn_stair_stone_albedo.png",  sampler_key, 1.0, 0.0, 1.0, Color(0.88, 0.90, 0.92), 1.0)
	elif pack == "v8_e1_prior":
		var w_p := _e1_prior_tex("e1_wall_cand_b_quiet_dressed")
		var f_p := _e1_prior_tex("e1_floor_cand_a_combat_flagstones")
		var fb_p := _e1_prior_tex("e1_floor_cand_b_ceremonial_border")
		var c_p := _e1_prior_tex("e1_column_cand_a_chiseled_monolith")
		var a_p := _e1_prior_tex("e1_altar_cand_a_honed_calcite")
		var ab_p := _e1_prior_tex("e1_altar_cand_b_aged_carved_patina")
		mp["Mat_Wall_Main"]        = _make_lab_mat(w_p,  sampler_key)
		mp["Mat_Wall_Weathered"]   = _make_lab_mat(w_p,  sampler_key, 1.0, 0.0, 1.0, Color(0.95, 0.96, 0.98), 1.0)
		mp["Mat_Column_Stone"]     = _make_lab_mat(c_p,  sampler_key)
		mp["Mat_Carved_Stone"]     = _make_lab_mat(ab_p, sampler_key)
		mp["Mat_Hero_Altar_Stone"] = _make_lab_mat(a_p,  sampler_key)
		mp["Mat_Floor_Combat"]     = _make_lab_mat(f_p,  sampler_key)
		mp["Mat_Floor_Ceremonial"] = _make_lab_mat(fb_p, sampler_key)
		mp["Mat_Floor_Slate"]      = _make_lab_mat(f_p,  sampler_key, 1.0, 0.0, 1.0, Color(0.86, 0.89, 0.94), 1.0)
		mp["Mat_Floor_Medallion"]  = _make_lab_mat(f_p,  sampler_key, 2.2)  # Preserve exact 4.0m physical tile scale!
		mp["Mat_Step_Tread"]       = _make_lab_mat(fb_p, sampler_key)
		mp["Mat_Step_Riser"]       = _make_lab_mat(ab_p, sampler_key, 1.0, 0.0, 1.0, Color(0.88, 0.90, 0.92), 1.0)
	else:
		# Gate E1.1 Character-Driven Pixel Art Packs!
		var is_b := (pack == "v8_e1_1_cand_b")
		var is_mixed := (pack == "v8_e1_1_mixed_depth")
		var d_wall := "24" if is_mixed else density
		var d_floor := "24" if is_mixed else density
		var d_col := "32" if is_mixed else density
		var d_altar := "32" if is_mixed else density

		var sfx := "cand_b_refined_craft" if is_b else "cand_a_bold_clusters"
		var w_p  := _e1_1_tex("e1_1_wall_" + sfx, d_wall)
		var f_p  := _e1_1_tex("e1_1_floor_" + sfx, d_floor)
		var ft_p := _e1_1_tex("e1_1_floor_trim_" + sfx, d_floor)
		var c_p  := _e1_1_tex("e1_1_column_" + sfx, d_col)
		var ah_p := _e1_1_tex("e1_1_altar_honed_" + sfx, d_altar)
		var ac_p := _e1_1_tex("e1_1_altar_carved_" + sfx, d_altar)

		mp["Mat_Wall_Main"]        = _make_lab_mat(w_p,  sampler_key)
		mp["Mat_Wall_Weathered"]   = _make_lab_mat(w_p,  sampler_key, 1.0, 0.0, 1.0, Color(0.94, 0.96, 0.99), 1.0)
		mp["Mat_Column_Stone"]     = _make_lab_mat(c_p,  sampler_key)
		# Architectural ribs/plinths/capitals use quiet dressed limestone; HeroAltar gets dedicated Carved Dado below!
		mp["Mat_Carved_Stone"]     = _make_lab_mat(c_p,  sampler_key, 1.0, 0.0, 1.0, Color(1.03, 1.02, 1.00), 1.04)
		mp["Mat_Altar_Carved_Dado"] = _make_lab_mat(ac_p, sampler_key)
		mp["Mat_Hero_Altar_Stone"] = _make_lab_mat(ah_p, sampler_key)
		mp["Mat_Floor_Combat"]     = _make_lab_mat(f_p,  sampler_key)
		# Ceremonial floor border slices Band 1 (0.00..0.25) from the independent pixel-art Trim Sheet!
		mp["Mat_Floor_Ceremonial"] = _make_lab_mat(ft_p, sampler_key, 1.0, 0.00, 0.25)
		mp["Mat_Floor_Slate"]      = _make_lab_mat(f_p,  sampler_key, 1.0, 0.0, 1.0, Color(0.84, 0.88, 0.94), 1.0)
		# Exact 4.0m physical tile scale across the 8.8m central plaza quad (8.8 / 4.0 = 2.2)
		mp["Mat_Floor_Medallion"]  = _make_lab_mat(f_p,  sampler_key, 2.2)
		# Dais steps slice Band 2 (0.25..0.50) from the Trim Sheet!
		mp["Mat_Step_Tread"]       = _make_lab_mat(ft_p, sampler_key, 1.0, 0.25, 0.50)
		mp["Mat_Step_Riser"]       = _make_lab_mat(ac_p, sampler_key, 1.0, 0.0, 1.0, Color(0.92, 0.93, 0.96), 1.0)

	return mp


func _apply_overrides_recursive(node: Node, mp: Dictionary, is_altar: bool = false) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mesh := mi.mesh
		if mesh != null:
			for si in range(mesh.get_surface_count()):
				var sm := mesh.surface_get_material(si)
				if sm != null:
					var nm := sm.resource_name
					if is_altar and nm == "Mat_Carved_Stone" and mp.has("Mat_Altar_Carved_Dado"):
						mi.set_surface_override_material(si, mp["Mat_Altar_Carved_Dado"] as Material)
					elif mp.has(nm):
						mi.set_surface_override_material(si, mp[nm] as Material)
	for ch in node.get_children():
		_apply_overrides_recursive(ch, mp, is_altar)


func _apply_configuration(pack: String, density: String, sampler_key: String) -> void:
	_cur_pack = pack
	_cur_density = density
	_cur_sampler = sampler_key
	_slot_mats = _build_material_map(pack, density, sampler_key)
	for n in _arch_nodes:
		_apply_overrides_recursive(n, _slot_mats, n.name == "HeroAltar")
	_update_hud()


func _build_hud() -> void:
	_hud_layer = CanvasLayer.new()
	add_child(_hud_layer)
	_status_lbl = Label.new()
	_status_lbl.position = Vector2(18, 14)
	_status_lbl.add_theme_font_size_override("font_size", 15)
	_status_lbl.add_theme_color_override("font_color", Color(0.95, 0.92, 0.80))
	_status_lbl.add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.92))
	_status_lbl.add_theme_constant_override("shadow_offset_x", 1)
	_status_lbl.add_theme_constant_override("shadow_offset_y", 1)
	_hud_layer.add_child(_status_lbl)


func _update_hud() -> void:
	if _status_lbl == null:
		return
	_status_lbl.text = "V8 ART LAB (PURE ALBEDO) | Pack: %s | Density: %s px/m | Sampler: %s | Cam: %s\n[1-5] Pack  [Q/W/E/R/T/Y/N] 16/24/32/48/64/96/Native  [F1/F2/F3] Nearest/Mip/Aniso  [C] Cam  [H] HUD" % [
		_cur_pack, _cur_density, _cur_sampler, CAM_ORDER[_cur_cam_idx]
	]


func _unhandled_input(event: InputEvent) -> void:
	if _batch_running:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1: _apply_configuration("v7_1_original", _cur_density, _cur_sampler)
			KEY_2: _apply_configuration("v8_e1_prior", _cur_density, _cur_sampler)
			KEY_3: _apply_configuration("v8_e1_1_cand_a", _cur_density, _cur_sampler)
			KEY_4: _apply_configuration("v8_e1_1_cand_b", _cur_density, _cur_sampler)
			KEY_5: _apply_configuration("v8_e1_1_mixed_depth", _cur_density, _cur_sampler)
			KEY_Q: _apply_configuration(_cur_pack, "16", _cur_sampler)
			KEY_W: _apply_configuration(_cur_pack, "24", _cur_sampler)
			KEY_E: _apply_configuration(_cur_pack, "32", _cur_sampler)
			KEY_R: _apply_configuration(_cur_pack, "48", _cur_sampler)
			KEY_T: _apply_configuration(_cur_pack, "64", _cur_sampler)
			KEY_Y: _apply_configuration(_cur_pack, "96", _cur_sampler)
			KEY_N: _apply_configuration(_cur_pack, "native", _cur_sampler)
			KEY_F1: _apply_configuration(_cur_pack, _cur_density, "nearest")
			KEY_F2: _apply_configuration(_cur_pack, _cur_density, "nearest_mipmap")
			KEY_F3: _apply_configuration(_cur_pack, _cur_density, "nearest_mipmap_aniso")
			KEY_C:
				_cur_cam_idx = (_cur_cam_idx + 1) % CAM_ORDER.size()
				_apply_camera(CAM_ORDER[_cur_cam_idx])
				_update_hud()
			KEY_H:
				_hud_visible = not _hud_visible
				_status_lbl.visible = _hud_visible
			KEY_ESCAPE:
				get_tree().quit(0)


func _wait_frames(n: int = 4) -> void:
	for _i in range(n):
		await get_tree().process_frame
		await RenderingServer.frame_post_draw


func _save_shot(path: String) -> void:
	get_viewport().get_texture().get_image().save_png(path)


func _measure_live_cam_b_projections() -> Dictionary:
	_apply_camera("cam_b")
	await _wait_frames(2)
	var probes := [
		["fore_floor_z15",   Vector3(0.0, 0.0, 15.0),  Vector3(1.0, 0.0, 0.0), Vector3(0.0, 0.0, -1.0)],
		["combat_floor_z84", Vector3(0.0, 0.0,  8.4),  Vector3(1.0, 0.0, 0.0), Vector3(0.0, 0.0, -1.0)],
		["knight_plane_z84", Vector3(0.0, 1.1,  8.4),  Vector3(1.0, 0.0, 0.0), Vector3(0.0, 1.0,  0.0)],
		["mid_pier_z87",     Vector3(-14.2, 4.0, 8.7), Vector3(0.0, 0.0, -1.0), Vector3(0.0, 1.0, 0.0)],
		["hero_altar_z_22",  Vector3(0.0, 1.8, -2.2),  Vector3(1.0, 0.0, 0.0), Vector3(0.0, 1.0,  0.0)],
		["rear_apse_z_140",  Vector3(0.0, 6.0, -14.0), Vector3(1.0, 0.0, 0.0), Vector3(0.0, 1.0,  0.0)],
	]
	var out := {}
	for pr in probes:
		var p0: Vector3 = pr[1]
		var du: Vector3 = pr[2]
		var dv: Vector3 = pr[3]
		var s0 := _cam.unproject_position(p0)
		var su := _cam.unproject_position(p0 + du * 0.5)
		var sv := _cam.unproject_position(p0 + dv * 0.5)
		out[pr[0]] = {
			"screen_pos": [snappedf(s0.x, 0.1), snappedf(s0.y, 0.1)],
			"screen_px_per_m_u": snappedf(s0.distance_to(su) * 2.0, 0.2),
			"screen_px_per_m_v": snappedf(s0.distance_to(sv) * 2.0, 0.2),
		}
	# Knight exact 2.24m height at combat plane Z=8.4m
	var kb := _cam.unproject_position(Vector3(0.0, 0.0, 8.4))
	var kt := _cam.unproject_position(Vector3(0.0, 2.24, 8.4))
	out["knight_2_24m_reference"] = {
		"foot_screen_xy": [snappedf(kb.x, 0.1), snappedf(kb.y, 0.1)],
		"screen_height_px": snappedf(absf(kb.y - kt.y), 0.1),
		"screen_px_per_128px_art_pixel": snappedf(absf(kb.y - kt.y) / 128.0, 0.001),
	}
	return out


func _run_automated_capture_suite(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var shimmer_dir := out_dir.path_join("shimmer_frames")
	DirAccess.make_dir_recursive_absolute(shimmer_dir)

	var win := get_window()
	win.size = Vector2i(1600, 900)
	await _wait_frames(6)

	var proj_metrics := await _measure_live_cam_b_projections()

	# 1. Board A Core CAM B Pure Albedo Comparison (identical CAM B, identical scale, Pure Albedo!)
	_apply_camera("cam_b")
	_apply_configuration("v7_1_original", "96", "nearest_mipmap_aniso")
	await _wait_frames(4)
	_save_shot(out_dir.path_join("01_cam_b_v7_1_original_pure_albedo.png"))

	_apply_configuration("v8_e1_prior", "64", "nearest_mipmap_aniso")
	await _wait_frames(4)
	_save_shot(out_dir.path_join("02_cam_b_v8_e1_prior_pure_albedo.png"))

	# 2. Expanded Texel Density Experiment (16 / 24 / 32 / 48 / 64 / 96 px/m + Native Recovered)
	for dens in ["16", "24", "32", "48", "64", "96", "native"]:
		_apply_configuration("v8_e1_1_cand_a", dens, "nearest_mipmap_aniso")
		await _wait_frames(3)
		_save_shot(out_dir.path_join("dens_cand_a_%s_cam_b.png" % dens))

	for dens in ["24", "32", "48", "native"]:
		_apply_configuration("v8_e1_1_cand_b", dens, "nearest_mipmap_aniso")
		await _wait_frames(3)
		_save_shot(out_dir.path_join("dens_cand_b_%s_cam_b.png" % dens))

	# Depth-matched non-uniform density experimental config (Wall/Floor 24 px/m, Column/Altar 32 px/m)
	_apply_configuration("v8_e1_1_mixed_depth", "24", "nearest_mipmap_aniso")
	await _wait_frames(3)
	_save_shot(out_dir.path_join("03_cam_b_v8_e1_1_mixed_depth_nma.png"))

	# 3. Texture Sampling & Real GPU Perspective Shimmer Evaluation (priority densities 24, 32, 48 px/m)
	for dens in ["24", "32", "48"]:
		for samp in ["nearest", "nearest_mipmap", "nearest_mipmap_aniso"]:
			_apply_configuration("v8_e1_1_cand_a", dens, samp)
			_apply_camera("cam_b", Vector3.ZERO)
			await _wait_frames(3)
			_save_shot(shimmer_dir.path_join("samp_%s_%s_t0.png" % [dens, samp]))

			_apply_camera("cam_b", Vector3(0.035, 0.0, 0.0))
			await _wait_frames(2)
			_save_shot(shimmer_dir.path_join("samp_%s_%s_t1.png" % [dens, samp]))

			_apply_camera("cam_b", Vector3(0.0, 0.025, -0.035))
			await _wait_frames(2)
			_save_shot(shimmer_dir.path_join("samp_%s_%s_t2.png" % [dens, samp]))

	# 4. Close-Up Material Inspection Shots (Pure Albedo: Wall, Floor+Trim, Column 3D Fluting, Altar Honed vs Carved)
	for pack_tag in [["v8_e1_1_cand_a", "cand_a"], ["v8_e1_1_cand_b", "cand_b"]]:
		_apply_configuration(pack_tag[0], "32", "nearest_mipmap_aniso")
		for cam_k in ["wall", "floor", "column", "altar"]:
			_apply_camera(cam_k)
			await _wait_frames(3)
			_save_shot(out_dir.path_join("close_%s_%s_32pxm.png" % [cam_k, pack_tag[1]]))

	var meta := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"renderer": "Forward+ (Vulkan)",
		"godot_version": Engine.get_version_info().get("string", "unknown"),
		"viewport": [win.size.x, win.size.y],
		"pure_albedo_only": true,
		"post_processing": "ALL_OFF (Linear tonemap, zero fog/bloom/SSAO/SSIL/DOF/grading)",
		"cam_b_live_projections": proj_metrics,
	}
	var jf := FileAccess.open(out_dir.path_join("v8_art_lab_gpu_metrics.json"), FileAccess.WRITE)
	jf.store_string(JSON.stringify(meta, "\t"))
	jf.close()
	print("[v8_art_lab] GPU capture suite complete -> ", out_dir)
	get_tree().quit(0)
