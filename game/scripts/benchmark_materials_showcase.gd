extends Node3D
## Cathedral HD-2D — Core Benchmark v4 Material & Relic Acceptance Showcase
##   * Completely isolated from production V3 files (RAM-only swap for In-Game check!).
##   * Captures all Section X required previews:
##     - Per-asset Unlit / Neutral / Cathedral 3D renders for all 8 benchmark materials
##     - Multi-angle turnarounds + tight craft macros + BEFORE V3 shots for:
##         (1) Hero Armillary Sphere (v4_armillary_sphere.glb @ 96 px/m)
##         (2) Sculpted 16-Leaf Gothic Acanthus Capital (v4_gilded_capital.glb @ 64 px/m)
##         (3) 3D Gravity-Draped Embroidered Banner (v4_sacred_banner.glb @ 64 px/m)
##     - Full 1600x900 In-Game 92x76x36m Cathedral (sharp_aniso, nearest_mipmap, Unlit, Neutral, Macros)
##     - 36-frame panning sequences (nearest_mipmap vs sharp_aniso) for Farneback temporal stability!

const B_TEX := "res://assets/textures/benchmark_v4/"
const B_MOD := "res://assets/models/benchmark_v4/"
const LAB_D := "res://assets/textures/material_lab/group_D/"
const V3_TEX := "res://assets/textures/cathedral_v2/"
const V3_MOD := "res://assets/models/cathedral_v3/"

var _sh_stone_sharp: Shader
var _sh_stone_nm: Shader
var _sh_metal: Shader
var _sh_fabric: Shader
var _sh_unlit: Shader
var _sh_orb: Shader
var _sh_glass: Shader
var _sh_cutout: Shader

var _tc := {}
var _world_env: WorldEnvironment
var _env_unlit: Environment
var _env_neutral: Environment
var _env_cath: Environment
var _env_ingame: Environment
var _cam_attr_ingame: CameraAttributesPractical
var _cam: Camera3D

var _studio_root: Node3D
var _lights_neutral: Node3D
var _lights_cath: Node3D
var _bg_mat: StandardMaterial3D
var _stage_holder: Node3D

var _cath_root: Node3D
var _cath_orig_lights: Array[Light3D] = []
var _cath_neutral_dir: DirectionalLight3D


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.075, 0.070, 0.105))
	_sh_stone_sharp = load("res://shaders/hd2d_bench_stone.gdshader") as Shader
	_sh_stone_nm = load("res://shaders/hd2d_lab_stone_nm.gdshader") as Shader
	_sh_metal = load("res://shaders/hd2d_bench_metal.gdshader") as Shader
	_sh_fabric = load("res://shaders/hd2d_bench_fabric.gdshader") as Shader
	_sh_unlit = load("res://shaders/hd2d_lab_unlit.gdshader") as Shader
	_sh_orb = load("res://shaders/hd2d_lab_celestial_orb.gdshader") as Shader
	_sh_glass = load("res://shaders/hd2d_lab_glass.gdshader") as Shader
	_sh_cutout = load("res://shaders/hd2d_lab_cutout.gdshader") as Shader

	_build_envs()
	_cam = Camera3D.new()
	_cam.current = true
	_cam.near = 0.08
	_cam.far = 260.0
	add_child(_cam)

	_build_studio()

	var out_dir := OS.get_environment("CD_BENCH_DIR")
	if not out_dir.is_empty():
		call_deferred("_run_all", out_dir)
	else:
		# Interactive preview: spawn hero armillary v4 in studio
		_show_armillary_v4("cath")
		_cam.fov = 30.0
		_cam.look_at_from_position(Vector3(0.0, 2.75, 9.2), Vector3(0.0, 2.55, 0.0), Vector3.UP)


func _tex(path: String) -> Texture2D:
	if _tc.has(path):
		return _tc[path] as Texture2D
	var t := load(path) as Texture2D
	_tc[path] = t
	return t


func _build_envs() -> void:
	_world_env = WorldEnvironment.new()
	add_child(_world_env)

	_env_unlit = Environment.new()
	_env_unlit.background_mode = Environment.BG_COLOR
	_env_unlit.background_color = Color(0.09, 0.085, 0.12)
	_env_unlit.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_env_unlit.tonemap_exposure = 1.0
	_env_unlit.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env_unlit.ambient_light_energy = 0.0
	_env_unlit.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED

	_env_neutral = Environment.new()
	_env_neutral.background_mode = Environment.BG_COLOR
	_env_neutral.background_color = Color(0.16, 0.16, 0.19)
	_env_neutral.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env_neutral.ambient_light_color = Color(0.96, 0.96, 1.0)
	_env_neutral.ambient_light_energy = 0.48
	_env_neutral.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_env_neutral.tonemap_mode = Environment.TONE_MAPPER_ACES
	_env_neutral.tonemap_exposure = 1.04
	_env_neutral.tonemap_white = 5.6
	_env_neutral.ssao_enabled = true
	_env_neutral.ssao_radius = 1.1
	_env_neutral.ssao_intensity = 1.25

	_env_cath = Environment.new()
	_env_cath.background_mode = Environment.BG_COLOR
	_env_cath.background_color = Color(0.075, 0.068, 0.115)
	_env_cath.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env_cath.ambient_light_color = Color(0.36, 0.31, 0.48)
	_env_cath.ambient_light_energy = 0.48
	_env_cath.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_env_cath.tonemap_mode = Environment.TONE_MAPPER_ACES
	_env_cath.tonemap_exposure = 1.06
	_env_cath.tonemap_white = 5.6
	_env_cath.ssao_enabled = true
	_env_cath.ssao_radius = 1.2
	_env_cath.ssao_intensity = 1.55
	_env_cath.glow_enabled = true
	_env_cath.glow_normalized = true
	_env_cath.glow_intensity = 0.24
	_env_cath.glow_strength = 0.48
	_env_cath.glow_bloom = 0.06
	_env_cath.glow_hdr_threshold = 1.05
	_env_cath.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT


func _build_studio() -> void:
	_studio_root = Node3D.new()
	add_child(_studio_root)

	_stage_holder = Node3D.new()
	_studio_root.add_child(_stage_holder)

	var bg := MeshInstance3D.new()
	var qm := QuadMesh.new(); qm.size = Vector2(50, 32)
	bg.mesh = qm; bg.position = Vector3(0, 4, -12)
	_bg_mat = StandardMaterial3D.new()
	_bg_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_bg_mat.albedo_color = Color(0.085, 0.080, 0.12)
	bg.material_override = _bg_mat
	bg.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_studio_root.add_child(bg)

	# Neutral pure white studio rig (zero artificial color hiding flaws!)
	_lights_neutral = Node3D.new(); _studio_root.add_child(_lights_neutral)
	var nk := DirectionalLight3D.new()
	nk.light_color = Color.WHITE; nk.light_energy = 1.55; nk.shadow_enabled = true; nk.shadow_blur = 1.8
	nk.look_at_from_position(Vector3(6, 9, 10), Vector3.ZERO, Vector3.UP)
	_lights_neutral.add_child(nk)
	var nf := DirectionalLight3D.new()
	nf.light_color = Color(0.95, 0.96, 1.0); nf.light_energy = 0.55
	nf.look_at_from_position(Vector3(-8, 4, 7), Vector3.ZERO, Vector3.UP)
	_lights_neutral.add_child(nf)
	var nr := DirectionalLight3D.new()
	nr.light_color = Color.WHITE; nr.light_energy = 0.40
	nr.look_at_from_position(Vector3(0, 7, -10), Vector3.ZERO, Vector3.UP)
	_lights_neutral.add_child(nr)

	# Motivated cathedral gallery lighting (warm dawn clerestory key + cool twilight rim + subtle amber candle!)
	_lights_cath = Node3D.new(); _studio_root.add_child(_lights_cath)
	var ck := DirectionalLight3D.new()
	ck.light_color = Color(1.0, 0.83, 0.62); ck.light_energy = 1.85; ck.shadow_enabled = true; ck.shadow_blur = 2.2
	ck.look_at_from_position(Vector3(8, 10, 9), Vector3(0, 1.5, 0), Vector3.UP)
	_lights_cath.add_child(ck)
	var cf := DirectionalLight3D.new()
	cf.light_color = Color(0.66, 0.72, 0.98); cf.light_energy = 0.65
	cf.look_at_from_position(Vector3(-9, 5, 6), Vector3(0, 1.5, 0), Vector3.UP)
	_lights_cath.add_child(cf)
	var cr := DirectionalLight3D.new()
	cr.light_color = Color(0.84, 0.68, 1.00); cr.light_energy = 0.72
	cr.look_at_from_position(Vector3(-2, 8, -9), Vector3(0, 1.8, 0), Vector3.UP)
	_lights_cath.add_child(cr)
	var co := OmniLight3D.new()
	co.position = Vector3(-3.2, 2.2, 3.8); co.light_color = Color(1.0, 0.68, 0.34)
	co.light_energy = 4.2; co.omni_range = 12.0; co.omni_attenuation = 1.6
	_lights_cath.add_child(co)


func _set_studio_light(mode: String) -> void:
	_studio_root.visible = true
	if _cath_root != null:
		_cath_root.visible = false
	_world_env.camera_attributes = null
	_lights_neutral.visible = (mode == "neutral")
	_lights_cath.visible = (mode == "cath")
	if mode == "unlit":
		_world_env.environment = _env_unlit
		_bg_mat.albedo_color = Color(0.095, 0.090, 0.125)
	elif mode == "neutral":
		_world_env.environment = _env_neutral
		_bg_mat.albedo_color = Color(0.16, 0.16, 0.19)
	else:
		_world_env.environment = _env_cath
		_bg_mat.albedo_color = Color(0.075, 0.068, 0.115)


func _clear_stage() -> void:
	for ch in _stage_holder.get_children():
		ch.queue_free()


func _make_box_cw(sz: Vector3, tile_m: float = 4.0) -> ArrayMesh:
	# Exact CLOCKWISE front-face winding for Godot SurfaceTool!
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hx := sz.x * 0.5; var hy := sz.y * 0.5; var hz := sz.z * 0.5
	var faces := [
		[Vector3(-hx,-hy, hz), Vector3( hx,-hy, hz), Vector3( hx, hy, hz), Vector3(-hx, hy, hz), sz.x, sz.y],
		[Vector3( hx,-hy,-hz), Vector3(-hx,-hy,-hz), Vector3(-hx, hy,-hz), Vector3( hx, hy,-hz), sz.x, sz.y],
		[Vector3( hx,-hy, hz), Vector3( hx,-hy,-hz), Vector3( hx, hy,-hz), Vector3( hx, hy, hz), sz.z, sz.y],
		[Vector3(-hx,-hy,-hz), Vector3(-hx,-hy, hz), Vector3(-hx, hy, hz), Vector3(-hx, hy,-hz), sz.z, sz.y],
		[Vector3(-hx, hy, hz), Vector3( hx, hy, hz), Vector3( hx, hy,-hz), Vector3(-hx, hy,-hz), sz.x, sz.z],
		[Vector3(-hx,-hy,-hz), Vector3( hx,-hy,-hz), Vector3( hx,-hy, hz), Vector3(-hx,-hy, hz), sz.x, sz.z],
	]
	for f in faces:
		var v0: Vector3 = f[0]; var v1: Vector3 = f[1]; var v2: Vector3 = f[2]; var v3: Vector3 = f[3]
		var uw: float = float(f[4]) / tile_m; var vh: float = float(f[5]) / tile_m
		var n := (v1 - v0).cross(v2 - v0).normalized()
		var pts := [v0, v2, v1, v0, v3, v2]
		var uvs := [Vector2(0, vh), Vector2(uw, 0), Vector2(uw, vh), Vector2(0, vh), Vector2(0, 0), Vector2(uw, 0)]
		for k in range(6):
			st.set_normal(n); st.set_uv(uvs[k]); st.add_vertex(pts[k])
	st.generate_tangents()
	return st.commit()


func _make_column_mesh(r: float, h: float, segs: int = 24) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(segs):
		var a0 := TAU * float(i) / segs
		var a1 := TAU * float(i + 1) / segs
		var r0 := r + 0.045 * absf(cos(a0 * 6.0))
		var r1 := r + 0.045 * absf(cos(a1 * 6.0))
		var p00 := Vector3(cos(a0) * r0, -h * 0.5, sin(a0) * r0)
		var p10 := Vector3(cos(a1) * r1, -h * 0.5, sin(a1) * r1)
		var p11 := Vector3(cos(a1) * r1,  h * 0.5, sin(a1) * r1)
		var p01 := Vector3(cos(a0) * r0,  h * 0.5, sin(a0) * r0)
		var u0 := float(i) / segs * (TAU * r / 4.0)
		var u1 := float(i + 1) / segs * (TAU * r / 4.0)
		var vh := h / 4.0
		# CW winding viewed from outside: +Z facing -> a decreasing goes +X? Check cross!
		var n := (p01 - p00).cross(p10 - p00).normalized()
		var pts := [p00, p01, p11, p00, p11, p10]
		var uvs := [Vector2(u0, vh), Vector2(u0, 0), Vector2(u1, 0), Vector2(u0, vh), Vector2(u1, 0), Vector2(u1, vh)]
		for k in range(6):
			st.set_normal(n); st.set_uv(uvs[k]); st.add_vertex(pts[k])
	st.generate_tangents()
	return st.commit()


func _make_draped_curtain(w: float, h: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nu := 28; var nv := 18
	for iv in range(nv):
		for iu in range(nu):
			for q in [[iu,iv],[iu+1,iv+1],[iu+1,iv],[iu,iv],[iu,iv+1],[iu+1,iv+1]]:
				var u := float(q[0]) / nu; var v := float(q[1]) / nv
				var z := sin(u * TAU * 3.0) * (0.06 + 0.14 * v) + cos(v * PI) * 0.04
				st.set_uv(Vector2(u, v))
				st.add_vertex(Vector3((u - 0.5) * w, (0.5 - v) * h, z))
	st.generate_normals()
	st.generate_tangents()
	return st.commit()


# --- Material Factories (strictly honoring new pixel_art_spec.yaml ranges!) ---
func _mat_unlit(tex_path: String, alpha_cut: bool = false, uv_s: float = 1.0) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = _sh_unlit
	m.set_shader_parameter("albedo_tex", _tex(tex_path))
	m.set_shader_parameter("use_alpha_scissor", alpha_cut)
	m.set_shader_parameter("uv_scale", uv_s)
	return m

func _mat_stone(prefix: String, sz: float, n_depth: float = 0.42, use_nm: bool = false, ingame: bool = false, recv_proj: bool = false, proj_str: float = 0.0, gain: float = 1.02, v_dark: float = 0.0, apse_dim: float = 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _sh_stone_nm if use_nm else _sh_stone_sharp
	m.set_shader_parameter("albedo_tex", _tex(B_TEX + prefix + "_albedo.png"))
	m.set_shader_parameter("normal_tex", _tex(B_TEX + prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _tex(B_TEX + prefix + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _tex(B_TEX + prefix + "_ao.png"))
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("normal_depth", n_depth)
	m.set_shader_parameter("rough_min", 0.75)
	m.set_shader_parameter("rough_max", 0.95)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("ao_strength", 0.58)
	if ingame:
		m.set_shader_parameter("macro_weather_amp", 0.065)
		m.set_shader_parameter("vault_darken_strength", v_dark)
		m.set_shader_parameter("base_damp_strength", 0.24)
		m.set_shader_parameter("apse_backlight_dim", apse_dim)
		m.set_shader_parameter("enable_aerial_fog", true)
		m.set_shader_parameter("receive_projection", recv_proj)
		m.set_shader_parameter("proj_strength", proj_str)
		if recv_proj:
			m.set_shader_parameter("proj_left_tex", _tex(V3_TEX + "glass_left_proj.png"))
			m.set_shader_parameter("proj_left_soft_tex", _tex(V3_TEX + "glass_left_proj_soft.png"))
			m.set_shader_parameter("proj_center_tex", _tex(V3_TEX + "glass_center_proj.png"))
			m.set_shader_parameter("proj_center_soft_tex", _tex(V3_TEX + "glass_center_proj_soft.png"))
			m.set_shader_parameter("proj_right_tex", _tex(V3_TEX + "glass_right_proj.png"))
			m.set_shader_parameter("proj_right_soft_tex", _tex(V3_TEX + "glass_right_proj_soft.png"))
	return m

func _mat_metal(prefix: String, sz: float, n_depth: float = 0.34, uv_s: float = 1.0, env_fill: float = 0.24, ingame: bool = false) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = _sh_metal
	m.set_shader_parameter("albedo_tex", _tex(B_TEX + prefix + "_albedo.png"))
	m.set_shader_parameter("normal_tex", _tex(B_TEX + prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _tex(B_TEX + prefix + "_roughness.png"))
	m.set_shader_parameter("metallic_tex", _tex(B_TEX + prefix + "_metallic.png"))
	m.set_shader_parameter("oxidation_mask_tex", _tex(B_TEX + prefix + "_oxidation_mask.png"))
	m.set_shader_parameter("ao_tex", _tex(B_TEX + prefix + "_ao.png"))
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("uv_scale", uv_s)
	m.set_shader_parameter("normal_depth", n_depth)
	m.set_shader_parameter("antique_env_fill", env_fill)
	m.set_shader_parameter("albedo_gain", 1.18)
	m.set_shader_parameter("enable_aerial_fog", ingame)
	return m

func _mat_fabric(prefix: String, is_banner: bool, ingame: bool = false) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = _sh_fabric
	m.set_shader_parameter("albedo_tex", _tex(B_TEX + prefix + "_albedo.png"))
	m.set_shader_parameter("normal_tex", _tex(B_TEX + (prefix if ResourceLoader.exists(B_TEX + prefix + "_normal.png") else "sacred_fabric") + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _tex(B_TEX + (prefix if ResourceLoader.exists(B_TEX + prefix + "_roughness.png") else "sacred_fabric") + "_roughness.png"))
	m.set_shader_parameter("ao_tex", _tex(B_TEX + (prefix if ResourceLoader.exists(B_TEX + prefix + "_ao.png") else "sacred_fabric") + "_ao.png"))
	if is_banner:
		m.set_shader_parameter("embroidery_mask_tex", _tex(B_TEX + prefix + "_embroidery_mask.png"))
		m.set_shader_parameter("use_embroidery_mask", true)
		m.set_shader_parameter("use_alpha_scissor", true)
	else:
		m.set_shader_parameter("use_embroidery_mask", false)
		m.set_shader_parameter("use_alpha_scissor", false)
	m.set_shader_parameter("normal_depth", 0.24)
	m.set_shader_parameter("self_illum", 0.08 if ingame else 0.06)
	m.set_shader_parameter("enable_aerial_fog", ingame)
	return m

func _mat_orb(unlit: bool = false, grid_px: float = 32.0) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = _sh_orb
	m.set_shader_parameter("raw_unlit", unlit)
	m.set_shader_parameter("pixel_grid", grid_px)
	m.set_shader_parameter("nebula_intensity", 0.96)
	m.set_shader_parameter("star_intensity", 1.55)
	m.set_shader_parameter("rim_intensity", 0.52)
	return m


func _apply_map(n: Node, mp: Dictionary) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var sm := mi.mesh.surface_get_material(si)
				if sm != null and mp.has(sm.resource_name):
					mi.set_surface_override_material(si, mp[sm.resource_name] as Material)
	for ch in n.get_children():
		_apply_map(ch, mp)


func _show_armillary_v4(mode: String) -> Node3D:
	_clear_stage(); _set_studio_light(mode)
	var inst := (load(B_MOD + "v4_armillary_sphere.glb") as PackedScene).instantiate() as Node3D
	_stage_holder.add_child(inst)
	var unlit := (mode == "unlit")
	_apply_map(inst, {
		"Mat_Armillary_Atlas": _mat_unlit(B_TEX + "armillary_atlas_albedo.png") if unlit else _mat_metal("armillary_atlas", 512.0, 0.34, 1.0, 0.24 if mode == "cath" else 0.16),
		"Mat_Celestial_Orb": _mat_orb(unlit, 36.0),
	})
	# Subtle carved stone pedestal slab below so armillary is grounded
	var pad := MeshInstance3D.new(); pad.mesh = _make_box_cw(Vector3(3.4, 0.5, 3.4), 4.0); pad.position = Vector3(0, -0.25, 0)
	pad.set_surface_override_material(0, _mat_unlit(B_TEX + "stone_floor_albedo.png") if unlit else _mat_stone("stone_floor", 192.0))
	_stage_holder.add_child(pad)
	return inst


func _show_capital_v4(mode: String) -> Node3D:
	_clear_stage(); _set_studio_light(mode)
	var inst := (load(B_MOD + "v4_gilded_capital.glb") as PackedScene).instantiate() as Node3D
	_stage_holder.add_child(inst)
	var unlit := (mode == "unlit")
	_apply_map(inst, {
		"Mat_Antique_Brass": _mat_unlit(B_TEX + "antique_brass_albedo.png") if unlit else _mat_metal("antique_brass", 256.0, 0.34, 1.0, 0.26 if mode == "cath" else 0.18),
		"Mat_Stone_Trim": _mat_unlit(B_TEX + "stone_trim_albedo.png") if unlit else _mat_stone("stone_trim", 256.0, 0.44),
		"Mat_Column_Shaft": _mat_unlit(B_TEX + "column_shaft_albedo.png") if unlit else _mat_stone("column_shaft", 192.0, 0.38),
	})
	return inst


func _show_banner_v4(mode: String) -> Node3D:
	_clear_stage(); _set_studio_light(mode)
	var inst := (load(B_MOD + "v4_sacred_banner.glb") as PackedScene).instantiate() as Node3D
	inst.position = Vector3(0, 2.55, 0)
	_stage_holder.add_child(inst)
	var unlit := (mode == "unlit")
	_apply_map(inst, {
		"Mat_Banner_Cloth": _mat_unlit(B_TEX + "sacred_banner_albedo.png", true) if unlit else _mat_fabric("sacred_banner", true),
		"Mat_Antique_Brass": _mat_unlit(B_TEX + "antique_brass_albedo.png") if unlit else _mat_metal("antique_brass", 256.0, 0.32, 1.0, 0.24),
	})
	return inst


func _wait(n: int = 3) -> void:
	for _i in range(n):
		await get_tree().process_frame
	await RenderingServer.frame_post_draw


func _shot(p: String, rw: int = 0, rh: int = 0) -> void:
	var img := get_viewport().get_texture().get_image()
	if rw > 0 and rh > 0:
		img.resize(rw, rh, Image.INTERPOLATE_BILINEAR)
	img.save_png(p)


func _build_ingame_v4(use_nm: bool, mode: String) -> void:
	if _cath_root != null:
		_cath_root.queue_free()
		await get_tree().process_frame
	_studio_root.visible = false
	_cath_root = (load("res://scenes/cathedral_hd2d_v2.tscn") as PackedScene).instantiate() as Node3D
	add_child(_cath_root)
	_cath_root.set_process(false)
	_cath_root.set_physics_process(false)
	_cath_orig_lights.clear()
	for ch in _cath_root.get_children():
		if ch is WorldEnvironment:
			var we := ch as WorldEnvironment
			_env_ingame = we.environment.duplicate() as Environment
			_cam_attr_ingame = we.camera_attributes.duplicate() as CameraAttributesPractical
			we.environment = null; we.camera_attributes = null
		elif ch is Camera3D:
			(ch as Camera3D).current = false
		elif ch is Light3D:
			_cath_orig_lights.append(ch as Light3D)
			# Slightly calm overly blue right aisle rim light noted in Phase 1 report!
			if ch.name == "RightAisleTwilightRim":
				var sl := ch as SpotLight3D
				sl.light_color = Color(0.76, 0.76, 0.94)
				sl.light_energy = 34.0
	_cam.current = true

	var unlit := (mode == "unlit")
	if unlit:
		_world_env.environment = _env_unlit
		_world_env.camera_attributes = null
		for l in _cath_orig_lights: l.visible = false
	elif mode == "neutral":
		_world_env.environment = _env_neutral
		_world_env.camera_attributes = null
		for l in _cath_orig_lights: l.visible = false
		var nd := DirectionalLight3D.new(); nd.light_energy = 1.45; nd.light_color = Color.WHITE
		nd.look_at_from_position(Vector3(10, 26, 28), Vector3(0, 4, -8), Vector3.UP)
		_cath_root.add_child(nd)
	else:
		_world_env.environment = _env_ingame
		_world_env.camera_attributes = _cam_attr_ingame

	# RAM-only replacement of AstralArmillary & 4 Banners with our high-craft v4 remodeled GLBs!
	var arm_old := _cath_root.get_node_or_null("AstralArmillary")
	if arm_old != null:
		arm_old.visible = false
	var arm_new := (load(B_MOD + "v4_armillary_sphere.glb") as PackedScene).instantiate() as Node3D
	arm_new.position = Vector3(0.0, 2.95, -2.20)
	_cath_root.add_child(arm_new)
	_apply_map(arm_new, {
		"Mat_Armillary_Atlas": _mat_unlit(B_TEX + "armillary_atlas_albedo.png") if unlit else _mat_metal("armillary_atlas", 512.0, 0.34, 1.0, 0.28, not unlit),
		"Mat_Celestial_Orb": _mat_orb(unlit, 34.0),
	})

	# Replace existing 4 flat banner nodes w/ 3D gravity-draped v4_sacred_banner.glb!
	var ban_specs := [
		[Vector3(-5.90, 15.80, -12.95),   0.0, 1.05],
		[Vector3( 5.90, 15.80, -12.95),   0.0, 1.05],
		[Vector3(-13.85, 16.50,  1.20),  20.0, 1.18],
		[Vector3( 13.85, 16.50,  1.20), -20.0, 1.18],
	]
	for ch in _cath_root.get_children():
		if ch.name.find("banner") >= 0 or ch.name.find("Banner") >= 0:
			ch.visible = false
	for bs in ban_specs:
		var bn := (load(B_MOD + "v4_sacred_banner.glb") as PackedScene).instantiate() as Node3D
		bn.position = bs[0]; bn.rotation_degrees.y = bs[1]; bn.scale = Vector3.ONE * float(bs[2])
		_cath_root.add_child(bn)
		_apply_map(bn, {
			"Mat_Banner_Cloth": _mat_unlit(B_TEX + "sacred_banner_albedo.png", true) if unlit else _mat_fabric("sacred_banner", true, not unlit),
			"Mat_Antique_Brass": _mat_unlit(B_TEX + "antique_brass_albedo.png") if unlit else _mat_metal("antique_brass", 256.0, 0.32, 1.0, 0.26, not unlit),
		})

	# Overlay sculpted 16-leaf Gothic acanthus capitals (v4_gilded_capital.glb) on visible nave piers!
	for sx in [-1.0, 1.0]:
		for bz in [-13.80, -6.30, 1.20, 8.70, 16.20]:
			var cp := (load(B_MOD + "v4_gilded_capital.glb") as PackedScene).instantiate() as Node3D
			# Align v4 capital leaves Z[1.08..2.32] onto V3 pier capital Y[17.71..19.31]!
			cp.position = Vector3(sx * 15.20, 16.72, bz)
			cp.scale = Vector3(1.12, 1.12, 1.12)
			_cath_root.add_child(cp)
			_apply_map(cp, {
				"Mat_Antique_Brass": _mat_unlit(B_TEX + "antique_brass_albedo.png") if unlit else _mat_metal("antique_brass", 256.0, 0.34, 1.0, 0.28, not unlit),
				"Mat_Stone_Trim": _mat_unlit(B_TEX + "stone_trim_albedo.png") if unlit else _mat_stone("stone_trim", 256.0, 0.42, use_nm, not unlit),
				"Mat_Column_Shaft": _mat_unlit(B_TEX + "column_shaft_albedo.png") if unlit else _mat_stone("column_shaft", 192.0, 0.38, use_nm, not unlit),
			})

	# Swap all cathedral architectural materials in RAM to Benchmark v4 native indexed sets!
	var mp := {
		"Mat_Wall_Ashlar": _mat_unlit(B_TEX + "stone_wall_albedo.png") if unlit else _mat_stone("stone_wall", 192.0, 0.42, use_nm, true, false, 0.0, 1.02, 0.34, 0.14),
		"Mat_Floor_Stone": _mat_unlit(B_TEX + "stone_floor_albedo.png") if unlit else _mat_stone("stone_floor", 192.0, 0.44, use_nm, true, true, 6.20, 1.00, 0.0, 0.0),
		"Mat_Pier_Stone": _mat_unlit(B_TEX + "column_shaft_albedo.png") if unlit else _mat_stone("column_shaft", 192.0, 0.38, use_nm, true, true, 0.80, 1.04, 0.22, 0.10),
		"Mat_Carved_Stone": _mat_unlit(B_TEX + "stone_wall_albedo.png") if unlit else _mat_stone("stone_wall", 192.0, 0.42, use_nm, true, true, 4.60, 1.08, 0.26, 0.10),
		"Mat_Antique_Gold": _mat_unlit(B_TEX + "antique_brass_albedo.png") if unlit else _mat_metal("antique_brass", 256.0, 0.32, 1.0, 0.28, true),
		"Mat_Altar_Cloth": _mat_unlit(B_TEX + "altar_cloth_albedo.png", true) if unlit else _mat_fabric("altar_cloth", true, true),
	}
	for tag in [["Mat_Glass_Center", "center", 1.56], ["Mat_Glass_Left", "left", 1.38], ["Mat_Glass_Right", "right", 1.38]]:
		var gm := ShaderMaterial.new(); gm.shader = _sh_glass
		gm.set_shader_parameter("glass_albedo", _tex(LAB_D + "glass_" + str(tag[1]) + "_albedo.png"))
		gm.set_shader_parameter("glass_mosaic", _tex(LAB_D + "glass_" + str(tag[1]) + "_mosaic.png"))
		gm.set_shader_parameter("raw_unlit", unlit)
		gm.set_shader_parameter("daylight_intensity", float(tag[2]))
		mp[str(tag[0])] = gm

	_walk_swap_cath(_cath_root, mp, unlit)


func _walk_swap_cath(n: Node, mp: Dictionary, unlit: bool) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		if mi.material_override != null and mi.material_override is ShaderMaterial:
			var sm := mi.material_override as ShaderMaterial
			var atex: Variant = sm.get_shader_parameter("albedo_tex")
			if atex is Texture2D:
				var rp := (atex as Texture2D).resource_path
				for k in ["ivy_px_a.png", "ivy_px_b.png", "flora_px_iris.png", "flora_px_grass.png"]:
					if rp.ends_with(k):
						if unlit:
							mi.material_override = _mat_unlit(LAB_D + k, true)
						else:
							var cm := ShaderMaterial.new(); cm.shader = _sh_cutout
							cm.set_shader_parameter("albedo_tex", _tex(LAB_D + k))
							cm.set_shader_parameter("anchor_bottom", k.begins_with("flora"))
							cm.set_shader_parameter("enable_aerial_fog", true)
							mi.material_override = cm
		elif mi.mesh != null:
			# Hide old V3 flat banners & swap materials on cathedral GLBs
			for si in range(mi.mesh.get_surface_count()):
				var bm := mi.mesh.surface_get_material(si)
				if bm != null:
					var nm := bm.resource_name
					if nm == "Mat_Banner_Cloth" and mi.get_parent() != null and mi.get_parent().name.find("SacredBannerV4") < 0 and mi.name.find("SacredBannerV4") < 0:
						mi.visible = false
					elif nm == "Mat_Antique_Gold" and mi.get_parent() != null and mi.get_parent().name == "Candelabra":
						mi.set_surface_override_material(si, _mat_unlit(B_TEX + "antique_brass_albedo.png", false, 0.25) if unlit else _mat_metal("antique_brass", 256.0, 0.30, 0.25, 0.28, true))
					elif mp.has(nm):
						mi.set_surface_override_material(si, mp[nm] as Material)
	for ch in n.get_children():
		_walk_swap_cath(ch, mp, unlit)


func _run_all(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var t0 := Time.get_ticks_msec()
	print("[BENCH] Starting full Benchmark v4 GPU capture -> ", out_dir)
	await _wait(4)

	# 1. Per-asset 3D specimens (Unlit / Neutral / Cathedral) for 5 repeating textures
	for spec in [
		["stone_wall", "box_wall", 192.0],
		["stone_floor", "box_floor", 192.0],
		["stone_trim", "box_wall", 256.0],
		["column_shaft", "cylinder", 192.0],
		["antique_brass", "brass_combo", 256.0],
		["sacred_fabric", "curtain", 256.0],
	]:
		var key: String = str(spec[0]); var shape: String = str(spec[1]); var sz: float = float(spec[2])
		for mode: String in ["unlit", "neutral", "cath"]:
			_clear_stage(); _set_studio_light(mode)
			var unlit: bool = (mode == "unlit")
			var mat: Material
			if key == "antique_brass":
				mat = _mat_unlit(B_TEX + "antique_brass_albedo.png") if unlit else _mat_metal("antique_brass", sz, 0.34, 1.0, 0.22 if mode == "cath" else 0.14)
			elif key == "sacred_fabric":
				mat = _mat_unlit(B_TEX + "sacred_fabric_albedo.png") if unlit else _mat_fabric("sacred_fabric", false)
			else:
				mat = _mat_unlit(B_TEX + key + "_albedo.png") if unlit else _mat_stone(key, sz, 0.42)

			var mi := MeshInstance3D.new()
			if shape == "box_wall":
				mi.mesh = _make_box_cw(Vector3(4.0, 4.0, 0.8), 4.0)
				mi.rotation_degrees.y = -18.0
				_cam.fov = 32.0; _cam.look_at_from_position(Vector3(0.0, 0.15, 7.6), Vector3(0.0, 0.0, 0.0), Vector3.UP)
			elif shape == "box_floor":
				mi.mesh = _make_box_cw(Vector3(6.8, 0.4, 6.8), 4.0)
				_cam.fov = 34.0; _cam.look_at_from_position(Vector3(0.0, 3.6, 5.4), Vector3(0.0, 0.0, -0.2), Vector3.UP)
			elif shape == "cylinder":
				mi.mesh = _make_column_mesh(1.15, 4.4, 32)
				_cam.fov = 32.0; _cam.look_at_from_position(Vector3(0.0, 0.2, 6.8), Vector3(0.0, 0.0, 0.0), Vector3.UP)
			elif shape == "brass_combo":
				mi.mesh = _make_box_cw(Vector3(4.0, 4.0, 0.5), 4.0)
				mi.position = Vector3(-0.9, 0.0, -0.4); mi.rotation_degrees.y = 14.0
				var cyl := MeshInstance3D.new()
				var cm := CylinderMesh.new(); cm.top_radius = 0.72; cm.bottom_radius = 0.72; cm.height = 3.6; cm.radial_segments = 24
				cyl.mesh = cm; cyl.position = Vector3(1.65, 0.0, 0.5); cyl.material_override = mat
				_stage_holder.add_child(cyl)
				_cam.fov = 32.0; _cam.look_at_from_position(Vector3(0.2, 0.2, 7.8), Vector3(0.1, 0.0, 0.0), Vector3.UP)
			elif shape == "curtain":
				mi.mesh = _make_draped_curtain(3.8, 4.0)
				mi.rotation_degrees.y = -14.0
				_cam.fov = 32.0; _cam.look_at_from_position(Vector3(0.0, 0.1, 6.8), Vector3(0.0, 0.0, 0.0), Vector3.UP)
			mi.set_surface_override_material(0, mat)
			_stage_holder.add_child(mi)
			await _wait(2)
			_shot(out_dir.path_join("spec_%s_%s.png" % [key, mode]), 640, 360)
	print("[BENCH] Repeating 3D specimen previews done")

	# 2. HERO ARMILLARY SPHERE TURNAROUND + MACROS + BEFORE V3
	_cam.fov = 31.0
	var a_v4 := _show_armillary_v4("unlit")
	_cam.look_at_from_position(Vector3(0, 2.55, 9.5), Vector3(0, 2.55, 0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("arm_unlit.png"), 960, 540)

	a_v4 = _show_armillary_v4("neutral")
	await _wait(2); _shot(out_dir.path_join("arm_neutral.png"), 960, 540)

	a_v4 = _show_armillary_v4("cath")
	await _wait(2); _shot(out_dir.path_join("arm_front.png"), 960, 540)
	a_v4.rotation_degrees.y = 38.0
	await _wait(2); _shot(out_dir.path_join("arm_3q.png"), 960, 540)
	a_v4.rotation_degrees.y = 84.0
	await _wait(2); _shot(out_dir.path_join("arm_side.png"), 960, 540)
	a_v4.rotation_degrees.y = 18.0
	# Tight craft macro 1: Broad Zodiac Ecliptic Band engraved glyphs & degree ticks!
	_cam.fov = 22.0
	_cam.look_at_from_position(Vector3(0.0, 3.05, 4.15), Vector3(0.0, 2.85, 1.15), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("arm_macro_zodiac.png"), 960, 540)
	# Tight craft macro 2: Octagonal Gothic Blind-Tracery Bronze Pedestal & flying scroll brackets!
	_cam.fov = 25.0
	_cam.look_at_from_position(Vector3(1.15, 0.95, 3.65), Vector3(0.0, 0.65, 0.0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("arm_macro_pedestal.png"), 960, 540)
	# Tight craft macro 3: Starfield Crystal Orb + axis bearings + inner solar pointer!
	_cam.fov = 21.0
	_cam.look_at_from_position(Vector3(-0.35, 2.85, 4.85), Vector3(0.0, 2.74, 0.0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("arm_macro_orb.png"), 960, 540)

	# BEFORE V3 Armillary comparison (same camera & lighting!)
	_clear_stage(); _set_studio_light("cath")
	var a_v3 := (load(V3_MOD + "v3_prop_armillary.glb") as PackedScene).instantiate() as Node3D
	_stage_holder.add_child(a_v3)
	var v3_gold := StandardMaterial3D.new()
	v3_gold.albedo_texture = _tex(V3_TEX + "gold_px_albedo.png")
	v3_gold.metallic = 0.44; v3_gold.roughness = 0.58; v3_gold.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	var v3_orb := StandardMaterial3D.new(); v3_orb.albedo_color = Color(0.13, 0.12, 0.22); v3_orb.metallic = 0.36; v3_orb.roughness = 0.56
	_apply_map(a_v3, {"Mat_Antique_Gold": v3_gold, "Mat_Celestial_Orb": v3_orb})
	_cam.fov = 31.0; _cam.look_at_from_position(Vector3(0, 2.55, 9.5), Vector3(0, 2.55, 0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("arm_before_v3.png"), 960, 540)
	print("[BENCH] Armillary turnaround + macros done")

	# 3. SCULPTED 16-LEAF GOTHIC ACANTHUS CAPITAL TURNAROUND + MACROS + BEFORE V3
	_cam.fov = 28.0
	var c_v4 := _show_capital_v4("unlit")
	_cam.look_at_from_position(Vector3(0, 1.65, 6.2), Vector3(0, 1.62, 0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("cap_unlit.png"), 960, 540)
	c_v4 = _show_capital_v4("neutral")
	await _wait(2); _shot(out_dir.path_join("cap_neutral.png"), 960, 540)
	c_v4 = _show_capital_v4("cath")
	await _wait(2); _shot(out_dir.path_join("cap_front.png"), 960, 540)
	c_v4.rotation_degrees.y = 35.0
	await _wait(2); _shot(out_dir.path_join("cap_3q.png"), 960, 540)
	c_v4.rotation_degrees.y = 90.0
	await _wait(2); _shot(out_dir.path_join("cap_side.png"), 960, 540)
	c_v4.rotation_degrees.y = 22.0
	_cam.fov = 21.0
	_cam.look_at_from_position(Vector3(0.4, 1.88, 3.8), Vector3(0.0, 1.80, 0.35), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("cap_macro_leaf.png"), 960, 540)
	# BEFORE V3 Pier capital
	_clear_stage(); _set_studio_light("cath")
	var p_v3 := (load(V3_MOD + "v3_pier_slender.glb") as PackedScene).instantiate() as Node3D
	p_v3.position = Vector3(0, -16.85, 0)
	_stage_holder.add_child(p_v3)
	var v3_st := StandardMaterial3D.new(); v3_st.albedo_texture = _tex(V3_TEX + "carved_px_albedo.png"); v3_st.roughness = 0.85
	_apply_map(p_v3, {"Mat_Antique_Gold": v3_gold, "Mat_Carved_Stone": v3_st, "Mat_Pier_Stone": v3_st})
	_cam.fov = 28.0; _cam.look_at_from_position(Vector3(0, 1.65, 6.2), Vector3(0, 1.62, 0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("cap_before_v3.png"), 960, 540)
	print("[BENCH] Gilded Capital turnaround + macros done")

	# 4. 3D DRAPED EMBROIDERED BANNER TURNAROUND + MACROS + BEFORE V3
	_cam.fov = 31.0
	var b_v4 := _show_banner_v4("unlit")
	_cam.look_at_from_position(Vector3(0, 0.0, 9.8), Vector3(0, -0.05, 0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("ban_unlit.png"), 960, 540)
	b_v4 = _show_banner_v4("neutral")
	await _wait(2); _shot(out_dir.path_join("ban_neutral.png"), 960, 540)
	b_v4 = _show_banner_v4("cath")
	await _wait(2); _shot(out_dir.path_join("ban_front.png"), 960, 540)
	b_v4.rotation_degrees.y = 38.0
	await _wait(2); _shot(out_dir.path_join("ban_3q.png"), 960, 540)
	b_v4.rotation_degrees.y = 64.0
	await _wait(2); _shot(out_dir.path_join("ban_side.png"), 960, 540)
	b_v4.rotation_degrees.y = 14.0
	_cam.fov = 22.0
	_cam.look_at_from_position(Vector3(0.0, 0.55, 4.4), Vector3(0.0, 0.55, 0.0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("ban_macro_eye.png"), 960, 540)
	_cam.look_at_from_position(Vector3(0.0, -1.65, 4.6), Vector3(0.0, -1.65, 0.0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("ban_macro_hem.png"), 960, 540)
	# BEFORE V3 Banner
	_clear_stage(); _set_studio_light("cath")
	var b_v3 := (load(V3_MOD + "v3_prop_banner.glb") as PackedScene).instantiate() as Node3D
	b_v3.position = Vector3(0, 2.55, 0); _stage_holder.add_child(b_v3)
	var v3_bm := StandardMaterial3D.new()
	v3_bm.albedo_texture = _tex(V3_TEX + "banner_px_albedo.png")
	v3_bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; v3_bm.cull_mode = BaseMaterial3D.CULL_DISABLED
	v3_bm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_apply_map(b_v3, {"Mat_Banner_Cloth": v3_bm, "Mat_Antique_Gold": v3_gold})
	_cam.fov = 31.0; _cam.look_at_from_position(Vector3(0, 0.0, 9.8), Vector3(0, -0.05, 0), Vector3.UP)
	await _wait(2); _shot(out_dir.path_join("ban_before_v3.png"), 960, 540)
	print("[BENCH] Sacred Banner turnaround + macros done")

	# 5. ACTUAL 1600x900 IN-GAME CATHEDRAL (RAM-ONLY SWAP!)
	await _build_ingame_v4(false, "cath")
	_cam.fov = 41.0; _cam.look_at_from_position(Vector3(0, 5.10, 35.6), Vector3(0, 9.25, -6.0), Vector3.UP)
	await _wait(4); _shot(out_dir.path_join("ingame_v4_sharp.png"))
	var vram: float = snappedf(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / (1024.0 * 1024.0), 0.1)
	var draws := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	var tris := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
	# Altar & Hero telephoto closeup inside actual cathedral!
	_cam.fov = 26.0; _cam.look_at_from_position(Vector3(-1.8, 3.85, 16.5), Vector3(0.0, 3.95, -2.2), Vector3.UP)
	await _wait(3); _shot(out_dir.path_join("ingame_v4_altar_closeup.png"))
	# Fluted pier + 16-leaf sculpted acanthus capital + 3D draped embroidered banner closeup!
	_cam.fov = 28.0; _cam.look_at_from_position(Vector3(-3.5, 12.2, 16.8), Vector3(-13.8, 15.2, 1.2), Vector3.UP)
	await _wait(3); _shot(out_dir.path_join("ingame_v4_pier_banner_closeup.png"))

	# 36-frame pan (sharp_aniso)
	var f_sh := out_dir.path_join("frames_sharp"); DirAccess.make_dir_recursive_absolute(f_sh)
	_cam.fov = 41.0
	for fi in range(36):
		var px := lerpf(-0.85, 0.85, float(fi) / 35.0)
		_cam.look_at_from_position(Vector3(px, 5.10, 35.6), Vector3(px * 0.72, 9.25, -6.0), Vector3.UP)
		await _wait(1); _shot(f_sh.path_join("f_%04d.png" % fi), 800, 450)

	# nearest_mipmap comparison + 36-frame pan
	await _build_ingame_v4(true, "cath")
	_cam.fov = 41.0; _cam.look_at_from_position(Vector3(0, 5.10, 35.6), Vector3(0, 9.25, -6.0), Vector3.UP)
	await _wait(3); _shot(out_dir.path_join("ingame_v4_nearmip.png"))
	var f_nm := out_dir.path_join("frames_nearmip"); DirAccess.make_dir_recursive_absolute(f_nm)
	for fi in range(36):
		var px := lerpf(-0.85, 0.85, float(fi) / 35.0)
		_cam.look_at_from_position(Vector3(px, 5.10, 35.6), Vector3(px * 0.72, 9.25, -6.0), Vector3.UP)
		await _wait(1); _shot(f_nm.path_join("f_%04d.png" % fi), 800, 450)

	# Full cathedral Unlit & Neutral audit frames!
	await _build_ingame_v4(false, "unlit")
	_cam.fov = 41.0; _cam.look_at_from_position(Vector3(0, 5.10, 35.6), Vector3(0, 9.25, -6.0), Vector3.UP)
	await _wait(3); _shot(out_dir.path_join("ingame_v4_unlit.png"))
	await _build_ingame_v4(false, "neutral")
	_cam.fov = 41.0; _cam.look_at_from_position(Vector3(0, 5.10, 35.6), Vector3(0, 9.25, -6.0), Vector3.UP)
	await _wait(3); _shot(out_dir.path_join("ingame_v4_neutral.png"))

	var pf := FileAccess.open(out_dir.path_join("perf.json"), FileAccess.WRITE)
	pf.store_string(JSON.stringify({"vram_mb": vram, "draw_calls": draws, "primitives": tris}, "  "))
	pf.close()
	print("[BENCH] ALL DONE in %.1f s | VRAM=%.1f MB draws=%d tris=%d" % [(Time.get_ticks_msec() - t0) / 1000.0, vram, draws, tris])
	get_tree().quit(0)
