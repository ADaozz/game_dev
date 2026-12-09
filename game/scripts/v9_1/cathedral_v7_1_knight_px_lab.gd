extends Node3D
## Isolated Experiment Lab: Frozen Cathedral V7.1 + Knight Gate A2 Pixel-Stylized Textures
##
## STRICT BASELINE PROTECTION:
##   - Instantiates the UNMODIFIED `CathedralV71Sanctuary` (exact V7.1 geometry, CAM_B_V7_1_FINAL,
##     Mode C chiaroscuro lighting, apse_backlight_dim, violet_bounce, floor border, hanging vines & candles!).
##   - Dynamically swaps EVERY scene texture + stone/metal crisp nearest-mipmap shader across 3 modes:
##       [1] original_v7_1       — Exact frozen V7.1 baseline (384-1024px linear+sharp_uv)
##       [2] tier1_knight_match  — All V7.1 textures processed via Knight Gate A2 pipeline (160px stone, ~40-48px/m)
##       [3] tier2_bold_px       — All V7.1 textures processed via Knight Gate A2 pipeline (112px stone, ~28-32px/m)
##   - Places immutable 128px Knight sprite (`knight_body_128px_1x.png`, H=2.24m, NEAREST) at Z=8.40m.
##   - Hotkeys: 1/2/3 switch tier | P toggle Pure Albedo | K toggle Knight | C cycle cameras.

const PX_ROOT := "res://assets/textures/cathedral_v7_1_px/"
const KNIGHT_IDLE_PATH := "res://assets/combat_benchmark_01/gate_a2/characters/knight_body_128px_1x.png"
const SH_STONE_PX := "res://shaders/cathedral_v9_1/hd2d_v7_1_stone_px.gdshader"
const SH_METAL_PX := "res://shaders/cathedral_v9_1/hd2d_v7_metal_px.gdshader"

const CAM_PRESETS := {
	"camb": {
		"pos": Vector3(0.0, 4.35, 30.2),
		"tgt": Vector3(0.0, 5.65, -3.5),
		"fov": 40.0,
	},
	"close_knight_floor": {
		"pos": Vector3(-1.4, 2.35, 16.8),
		"tgt": Vector3(-1.4, 1.20, 8.4),
		"fov": 34.0,
	},
	"close_pier_wall": {
		"pos": Vector3(-7.6, 5.8, 15.6),
		"tgt": Vector3(-15.2, 6.0, 8.7),
		"fov": 36.0,
	},
	"close_altar_glass": {
		"pos": Vector3(0.0, 4.6, 8.8),
		"tgt": Vector3(0.0, 6.4, -14.0),
		"fov": 38.0,
	},
}

var _sanctuary: CathedralV71Sanctuary = null
var _cam: Camera3D = null
var _knight_node: Sprite3D = null
var _m3_moss_holder: Node3D = null
var _moss_adapter: MossV91Adapter = null
var _sh_stone_px: Shader = null
var _sh_metal_px: Shader = null
var _tex_cache: Dictionary = {}

# Original bindings snapshot for instant lossless restoration to original_v7_1!
var _orig_shader_mats: Array[Dictionary] = []
var _orig_std_mats: Array[Dictionary] = []
var _orig_lights: Array[Dictionary] = []
var _orig_env_state: Dictionary = {}

var _cur_tier: String = "tier1_knight_match"
var _cur_cam: String = "camb"
var _pure_albedo: bool = false


func _ready() -> void:
	_sh_stone_px = load(SH_STONE_PX) as Shader
	_sh_metal_px = load(SH_METAL_PX) as Shader

	_sanctuary = CathedralV71Sanctuary.new()
	_sanctuary.name = "FrozenCathedralV71Base"
	add_child(_sanctuary)
	_sanctuary.build_sanctuary()

	# Build Gate M1/M3 velvety non-leafy pixel moss replacement holder
	_m3_moss_holder = Node3D.new()
	_m3_moss_holder.name = "GateM3VelvetyMossHolder"
	add_child(_m3_moss_holder)
	_moss_adapter = MossV91Adapter.new()
	_moss_adapter.build_v9_1_moss(_m3_moss_holder, true)

	_cam = Camera3D.new()
	_cam.current = true
	_cam.far = 220.0
	add_child(_cam)
	_apply_camera("camb")

	_build_knight_reference()
	_snapshot_all_materials()
	_snapshot_lights_and_env()

	# Align V7.1 shader hero shadow right under our 128px Knight!
	_update_hero_shadow_uniforms(true)

	# Default interactive view: Tier 1 Knight-Match
	_apply_tier("tier1_knight_match")

	var batch_dir := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--batch-v7-1-px="):
			batch_dir = arg.substr("--batch-v7-1-px=".length())
	if not batch_dir.is_empty():
		call_deferred("_run_gpu_comparison_suite", batch_dir)


func _load_tex_abs(res_path: String, gen_mips: bool = true) -> Texture2D:
	var key := res_path + ("|m" if gen_mips else "|n")
	if _tex_cache.has(key):
		return _tex_cache[key] as Texture2D
	var abs_p := ProjectSettings.globalize_path(res_path)
	if not FileAccess.file_exists(abs_p):
		return null
	var img := Image.load_from_file(abs_p)
	if img == null or img.is_empty():
		return null
	if gen_mips:
		img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_tex_cache[key] = tex
	return tex


func _build_knight_reference() -> void:
	var tex := _load_tex_abs(KNIGHT_IDLE_PATH, false)
	if tex == null:
		return
	_knight_node = Sprite3D.new()
	_knight_node.name = "ImmutableKnight128px"
	_knight_node.texture = tex
	_knight_node.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_knight_node.pixel_size = 2.24 / 128.0
	_knight_node.centered = false
	_knight_node.offset = Vector2(-64.0, 0.0)
	_knight_node.position = Vector3(-1.4, 0.0, 8.40)
	_knight_node.shaded = false
	_knight_node.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	add_child(_knight_node)


func _collect_unique_materials(node: Node, seen_sm: Dictionary, seen_std: Dictionary) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		var mats: Array[Material] = []
		if mi.material_override != null:
			mats.append(mi.material_override)
		if mi.mesh != null:
			for s in range(mi.mesh.get_surface_count()):
				var sm := mi.get_surface_override_material(s)
				if sm == null:
					sm = mi.mesh.surface_get_material(s)
				if sm != null:
					mats.append(sm)
		for m in mats:
			var iid := m.get_instance_id()
			if m is ShaderMaterial and not seen_sm.has(iid):
				seen_sm[iid] = m
			elif m is StandardMaterial3D and not seen_std.has(iid):
				seen_std[iid] = m
	for ch in node.get_children():
		_collect_unique_materials(ch, seen_sm, seen_std)


func _snapshot_all_materials() -> void:
	var seen_sm := {}
	var seen_std := {}
	_collect_unique_materials(_sanctuary, seen_sm, seen_std)

	var tex_param_names := [
		"albedo_tex", "normal_tex", "roughness_tex", "ao_tex",
		"glass_albedo", "glass_mosaic",
		"embroidery_mask_tex", "moss_rgba",
	]
	for iid in seen_sm:
		var sm := seen_sm[iid] as ShaderMaterial
		var sh_path := sm.shader.resource_path if sm.shader != null else ""
		var saved_tex := {}
		var saved_paths := {}
		for pn in tex_param_names:
			var v: Variant = sm.get_shader_parameter(pn)
			if v is Texture2D:
				saved_tex[pn] = v
				saved_paths[pn] = (v as Texture2D).resource_path
		_orig_shader_mats.append({
			"mat": sm,
			"orig_shader": sm.shader,
			"shader_path": sh_path,
			"orig_tex": saved_tex,
			"orig_paths": saved_paths,
			"orig_tex_size": sm.get_shader_parameter("tex_size"),
		})

	for iid in seen_std:
		var std := seen_std[iid] as StandardMaterial3D
		if std.albedo_texture != null:
			_orig_std_mats.append({
				"mat": std,
				"orig_tex": std.albedo_texture,
				"orig_path": std.albedo_texture.resource_path,
				"orig_filter": std.texture_filter,
				"orig_color": std.albedo_color,
			})


func _collect_lights_recursive(node: Node) -> void:
	if node is Light3D:
		var l := node as Light3D
		_orig_lights.append({
			"light": l,
			"color": l.light_color,
			"energy": l.light_energy,
		})
	for ch in node.get_children():
		_collect_lights_recursive(ch)


func _snapshot_lights_and_env() -> void:
	_orig_lights.clear()
	_collect_lights_recursive(_sanctuary)
	if _sanctuary.env != null:
		var e := _sanctuary.env
		var sky_mat := e.sky.sky_material as ProceduralSkyMaterial if e.sky != null else null
		_orig_env_state = {
			"ambient_color": e.ambient_light_color,
			"ambient_energy": e.ambient_light_energy,
			"fog_albedo": e.volumetric_fog_albedo,
			"fog_emission": e.volumetric_fog_emission,
			"sky_top": sky_mat.sky_top_color if sky_mat != null else Color.BLACK,
			"sky_horizon": sky_mat.sky_horizon_color if sky_mat != null else Color.BLACK,
			"ground_horizon": sky_mat.ground_horizon_color if sky_mat != null else Color.BLACK,
		}


func _apply_unified_golden_sun_lighting(unified: bool) -> void:
	# Unify ALL background lights, beams, sky & stained-glass transmittance to the exact warm golden-amber
	# palette of the upper-right diagonal clerestory sun shaft (Color(1.00, 0.86, 0.60))!
	for lrec in _orig_lights:
		var l := lrec["light"] as Light3D
		var orig_c: Color = lrec["color"]
		var orig_e: float = float(lrec["energy"])
		if not unified:
			l.light_color = orig_c
			l.light_energy = orig_e
		else:
			# Preserve warm candelabra / brazier fire lights (already R > B + 0.25); unify cool blue/violet fills!
			if orig_c.b > orig_c.r - 0.12:
				if l is DirectionalLight3D:
					l.light_color = Color(1.00, 0.87, 0.64)
					l.light_energy = orig_e * 1.12
				elif l is SpotLight3D:
					l.light_color = Color(1.00, 0.86, 0.62)
					l.light_energy = orig_e * 0.96
				else:
					# Former violet_bounce / armillary_arcane / arena_fill -> warm sunlit golden bounce!
					l.light_color = Color(1.00, 0.85, 0.58)
					l.light_energy = orig_e * 0.82
			else:
				l.light_color = orig_c
				l.light_energy = orig_e

	# Unify atmospheric beams & side-aisle depth veils + stained-glass sky tint
	for rec in _orig_shader_mats:
		var sm := rec["mat"] as ShaderMaterial
		var sh_p := str(rec["shader_path"])
		if sh_p.ends_with("hd2d_sun_beam_v2.gdshader"):
			var bc: Variant = sm.get_shader_parameter("beam_color")
			if bc is Color:
				if not rec.has("orig_beam_color"):
					rec["orig_beam_color"] = bc
				var obc: Color = rec["orig_beam_color"]
				if not unified:
					sm.set_shader_parameter("beam_color", obc)
				elif obc.b > obc.r:
					# Shift cool blue/violet haze veils into warm sunlit golden-umber cathedral air!
					sm.set_shader_parameter("beam_color", Color(0.74, 0.58, 0.36))
		elif sh_p.ends_with("hd2d_lab_glass.gdshader"):
			if not unified:
				sm.set_shader_parameter("sun_warmth", 0.24)
				sm.set_shader_parameter("sky_tint", Color(1.02, 0.98, 1.02))
			else:
				# Match upper-right golden diagonal sunlight streaming through the unchanged V7.1 stained glass!
				sm.set_shader_parameter("sun_warmth", 0.44)
				sm.set_shader_parameter("sky_tint", Color(1.08, 0.96, 0.80))
		elif sh_p.ends_with("hd2d_v7_1_side_glass.gdshader"):
			if not unified:
				sm.set_shader_parameter("sky_tint", Color(0.55, 0.65, 0.85))
			else:
				sm.set_shader_parameter("sky_tint", Color(0.96, 0.82, 0.58))
		elif sh_p.ends_with("hd2d_v7_1_stone.gdshader"):
			if unified:
				sm.set_shader_parameter("aerial_color_far", Color(0.36, 0.29, 0.20))
				sm.set_shader_parameter("aerial_color_aisle", Color(0.32, 0.25, 0.17))
				sm.set_shader_parameter("unified_sun_color", Color(1.00, 0.86, 0.60))
				sm.set_shader_parameter("glass_reflection_strength", 0.78)
		elif sh_p.ends_with("hd2d_v7_metal.gdshader"):
			if unified:
				sm.set_shader_parameter("aerial_color_far", Color(0.36, 0.29, 0.20))

	if _sanctuary.env != null and not _orig_env_state.is_empty():
		var e := _sanctuary.env
		var sky_mat := e.sky.sky_material as ProceduralSkyMaterial if e.sky != null else null
		if not unified:
			e.ambient_light_color = _orig_env_state["ambient_color"]
			e.ambient_light_energy = float(_orig_env_state["ambient_energy"])
			e.volumetric_fog_albedo = _orig_env_state["fog_albedo"]
			e.volumetric_fog_emission = _orig_env_state["fog_emission"]
			if sky_mat != null:
				sky_mat.sky_top_color = _orig_env_state["sky_top"]
				sky_mat.sky_horizon_color = _orig_env_state["sky_horizon"]
				sky_mat.ground_horizon_color = _orig_env_state["ground_horizon"]
		else:
			e.ambient_light_color = Color(0.52, 0.43, 0.31)
			e.ambient_light_energy = 0.18
			e.volumetric_fog_albedo = Color(0.76, 0.64, 0.46)
			e.volumetric_fog_emission = Color(0.042, 0.032, 0.018)
			if sky_mat != null:
				sky_mat.sky_top_color = Color(0.16, 0.13, 0.09)
				sky_mat.sky_horizon_color = Color(0.42, 0.34, 0.22)
				sky_mat.ground_horizon_color = Color(0.32, 0.25, 0.16)


func _update_hero_shadow_uniforms(active: bool) -> void:
	for rec in _orig_shader_mats:
		var sm := rec["mat"] as ShaderMaterial
		if str(rec["shader_path"]).ends_with("hd2d_v7_1_stone.gdshader"):
			sm.set_shader_parameter("hero_world_pos", Vector3(-1.4, 0.0, 8.40))
			sm.set_shader_parameter("hero_shadow_active", 1.0 if active else 0.0)
			sm.set_shader_parameter("boss_shadow_active", 0.0)


func _apply_tier(tier_name: String) -> void:
	_cur_tier = tier_name
	var is_orig := (tier_name == "original_v7_1")
	var tier_dir := PX_ROOT + tier_name + "/"

	for rec in _orig_shader_mats:
		var sm := rec["mat"] as ShaderMaterial
		var sh_p := str(rec["shader_path"])
		var orig_tex: Dictionary = rec["orig_tex"]
		var orig_paths: Dictionary = rec["orig_paths"]

		if is_orig or sh_p.ends_with("hd2d_lab_glass.gdshader"):
			# Keep Stained Glass triptych 100% untouched original V7.1 (per user directive: "彩绘玻璃别变")!
			sm.shader = rec["orig_shader"] as Shader
			for pn in orig_tex:
				sm.set_shader_parameter(pn, orig_tex[pn])
			if rec["orig_tex_size"] != null:
				sm.set_shader_parameter("tex_size", rec["orig_tex_size"])
		else:
			if sh_p.ends_with("hd2d_v7_1_stone.gdshader") and _sh_stone_px != null:
				sm.shader = _sh_stone_px
			elif sh_p.ends_with("hd2d_v7_metal.gdshader") and _sh_metal_px != null:
				sm.shader = _sh_metal_px
			else:
				sm.shader = rec["orig_shader"] as Shader

			for pn in orig_paths:
				var op := str(orig_paths[pn])
				if op.is_empty():
					continue
				var fname := op.get_file()
				var cand := tier_dir + fname
				var new_t := _load_tex_abs(cand, true)
				if new_t != null:
					sm.set_shader_parameter(pn, new_t)
					if pn == "albedo_tex":
						sm.set_shader_parameter("tex_size", Vector2(new_t.get_width(), new_t.get_height()))
				else:
					sm.set_shader_parameter(pn, orig_tex[pn])

	for rec in _orig_std_mats:
		var std := rec["mat"] as StandardMaterial3D
		if is_orig:
			std.albedo_texture = rec["orig_tex"] as Texture2D
			std.texture_filter = int(rec["orig_filter"]) as BaseMaterial3D.TextureFilter
			std.albedo_color = rec["orig_color"] as Color
		else:
			var fname := str(rec["orig_path"]).get_file()
			var new_t := _load_tex_abs(tier_dir + fname, true)
			if new_t != null:
				std.albedo_texture = new_t
				std.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS_ANISOTROPIC
			if fname == "exterior_sky_px.png":
				# Unify exterior twilight sky color with upper-right golden diagonal sunlight!
				std.albedo_color = Color(0.58, 0.47, 0.34)

	# Swap V7.1 leafy v6_moss_* -> Gate M1/M3 velvety pixel moss on Tier 1 & Tier 2!
	var v71_moss := _sanctuary.get_node_or_null("Env_Moss_StoneColonies") as Node3D
	if v71_moss != null:
		v71_moss.visible = is_orig
	if _m3_moss_holder != null:
		_m3_moss_holder.visible = not is_orig

	_apply_unified_golden_sun_lighting(not is_orig)
	_update_hero_shadow_uniforms(_knight_node != null and _knight_node.visible)
	_apply_pure_albedo(_pure_albedo)


func _apply_pure_albedo(on: bool) -> void:
	_pure_albedo = on
	for rec in _orig_shader_mats:
		var sm := rec["mat"] as ShaderMaterial
		var sh_p := str(rec["shader_path"])
		if sh_p.ends_with("stone.gdshader") or sh_p.ends_with("metal.gdshader"):
			sm.set_shader_parameter("pure_albedo_mode", on)
		elif sh_p.ends_with("glass.gdshader") or sh_p.ends_with("orb.gdshader"):
			sm.set_shader_parameter("raw_unlit", on)
	if _moss_adapter != null:
		_moss_adapter.set_render_mode(0 if on else 3)
	if _sanctuary.env != null:
		_sanctuary.env.tonemap_mode = Environment.TONE_MAPPER_LINEAR if on else Environment.TONE_MAPPER_ACES
		_sanctuary.env.glow_enabled = not on
		_sanctuary.env.volumetric_fog_enabled = not on
		_sanctuary.env.ssao_enabled = not on
		_sanctuary.env.ssil_enabled = not on
		_sanctuary.env.adjustment_enabled = not on


func _apply_camera(preset_name: String) -> void:
	_cur_cam = preset_name
	var p: Dictionary = CAM_PRESETS[preset_name]
	_cam.fov = float(p["fov"])
	_cam.look_at_from_position(p["pos"], p["tgt"], Vector3.UP)


func _wait_frames(n: int = 8) -> void:
	for _i in range(n):
		await get_tree().process_frame


func _save_shot(out_dir: String, fname: String) -> void:
	await _wait_frames(8)
	var img := get_viewport().get_texture().get_image()
	if img != null:
		img.save_png(out_dir.path_join(fname))
		print("[v7_1_px] Saved " + fname)


func _run_gpu_comparison_suite(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)

	var tiers := [
		["original_v7_1",      "orig"],
		["tier1_knight_match", "t1"],
		["tier2_bold_px",      "t2"],
	]
	for tpair in tiers:
		var tname := str(tpair[0])
		var tag := str(tpair[1])
		_apply_tier(tname)
		_apply_pure_albedo(false)
		if _knight_node != null:
			_knight_node.visible = true
		_update_hero_shadow_uniforms(true)

		_apply_camera("camb")
		await _save_shot(out_dir, tag + "_01_camb_mode_C_knight.png")

		_apply_camera("close_knight_floor")
		await _save_shot(out_dir, tag + "_02_close_knight_floor.png")

		_apply_camera("close_pier_wall")
		await _save_shot(out_dir, tag + "_03_close_pier_wall.png")

		_apply_camera("close_altar_glass")
		await _save_shot(out_dir, tag + "_04_close_altar_glass.png")

		# Pure scene hero without Knight on CAM B
		if _knight_node != null:
			_knight_node.visible = false
		_update_hero_shadow_uniforms(false)
		_apply_camera("camb")
		await _save_shot(out_dir, tag + "_05_camb_scene_only.png")

		# Pure Albedo check on CAM B (with Knight)
		if _knight_node != null:
			_knight_node.visible = true
		_apply_pure_albedo(true)
		await _save_shot(out_dir, tag + "_06_camb_pure_albedo.png")
		_apply_pure_albedo(false)

	print("[v7_1_px] ALL 18 RTX 4060 Ti V7.1 x KNIGHT PIXELIZATION SHOTS COMPLETE!")
	get_tree().quit(0)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1: _apply_tier("original_v7_1")
			KEY_2: _apply_tier("tier1_knight_match")
			KEY_3: _apply_tier("tier2_bold_px")
			KEY_P: _apply_pure_albedo(not _pure_albedo)
			KEY_K:
				if _knight_node != null:
					_knight_node.visible = not _knight_node.visible
					_update_hero_shadow_uniforms(_knight_node.visible)
			KEY_C:
				var ks: Array = CAM_PRESETS.keys()
				_apply_camera(str(ks[(ks.find(_cur_cam) + 1) % ks.size()]))
