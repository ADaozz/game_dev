extends Node3D
## Cathedral HD-2D — Independent Pixel Material Lab (Phase 1 Spec Verification & Approval Rig)
##   * Completely isolated from production scenes/textures (ZERO writes to cathedral_v2/).
##   * Rig 1: True 1:1 world-scale inspection bench containing ALL 8 required asset classes
##            (plain stone wall, Gothic clustered pier, 16-leaf sculpted gold capital,
##             ancient flagstone floor, antique gilded armillary + candelabra, liturgical
##             banner + altar cloth, hanging ivy curtains + iris/grass flora, leaded stained
##             glass Sun-Eye sample) PLUS the real 96px 2D HeroWarrior sprite for density matching.
##   * Rig 2: Live in-memory instantiation of the 92x76x36m V3 cathedral swapping ONLY
##            material overrides in RAM to validate Groups A-F & H under exact gameplay framing.
##
## Interactive keys (when run without CD_LAB_DIR):
##   1..6 : Group A..F | 7 : Group H (Hybrid 32/48/64)
##   U / N / C : Unlit / Neutral White / Cathedral lighting
##   F : Cycle filter mode (nearest / nearest_mip / nearest_mip_aniso / sharp_aniso)
##   Tab : Toggle Rig 1 Bench vs Rig 2 In-Game Cathedral | M : Toggle tight closeup

const LAB_TEX := "res://assets/textures/material_lab/"
const V3_TEX := "res://assets/textures/cathedral_v2/"
const MOD_DIR := "res://assets/models/cathedral_v3/"
const HERO_DIR := "res://assets/sprites/hd2d_hero/"
const SUN_DIR := Vector3(-0.070, -0.520, 0.851)
const GLASS_PLANE_Z := -16.08

var _sh_stone := {}
var _sh_metal_stepped: Shader
var _sh_unlit: Shader
var _sh_glass: Shader
var _sh_cutout: Shader
var _sh_hero: Shader
var _sh_orb: Shader

var _tex_cache := {}
var _world_env: WorldEnvironment
var _env_unlit: Environment
var _env_neutral: Environment
var _env_cath_bench: Environment
var _env_ingame: Environment
var _cam_attr_ingame: CameraAttributesPractical

var _cam: Camera3D

# Rig 1 — Bench
var _bench_root: Node3D
var _bench_lights_neutral: Node3D
var _bench_lights_cath: Node3D
var _bench_lights_rake: Node3D
var _bench_meshes := {} # key -> Array[Dictionary{mi, si, mat_key, uv_scale}]
var _bench_hero_quad: MeshInstance3D
var _bench_hero_lit_mat: ShaderMaterial
var _bench_hero_unlit_mat: ShaderMaterial
var _bench_bg_mat: StandardMaterial3D

# Rig 2 — In-Game V3 Cathedral (instantiated strictly in RAM!)
var _cath_root: Node3D
var _cath_slots: Array[Dictionary] = [] # {mi, si, mat_key, uv_scale, is_override, orig_mat, sway_tex}
var _cath_env_node: WorldEnvironment

# Interactive state
var _cur_group := "C"
var _cur_light := "cathedral" # unlit | neutral | cathedral | rake
var _cur_filter := "nearest_mip_aniso" # nearest | nearest_mip | nearest_mip_aniso | sharp_aniso
var _in_game_view := false
var _closeup_view := false
var _auto_running := false


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.08, 0.08, 0.11))
	_load_shaders()
	_build_environments()
	_cam = Camera3D.new()
	_cam.current = true
	_cam.near = 0.15
	_cam.far = 260.0
	add_child(_cam)

	_build_bench_rig()
	_build_ingame_rig()

	_set_rig_mode(false)
	_apply_bench_group("C", "cathedral", "nearest_mip_aniso")
	_cam_bench_wide()

	var out_dir := OS.get_environment("CD_LAB_DIR")
	if not out_dir.is_empty():
		_auto_running = true
		call_deferred("_run_automated_lab", out_dir)


func _load_shaders() -> void:
	_sh_stone["nearest"] = load("res://shaders/hd2d_lab_stone_nn.gdshader") as Shader
	_sh_stone["nearest_mip"] = load("res://shaders/hd2d_lab_stone_nm.gdshader") as Shader
	_sh_stone["nearest_mip_aniso"] = load("res://shaders/hd2d_lab_stone_nma.gdshader") as Shader
	_sh_stone["sharp_aniso"] = load("res://shaders/hd2d_lab_stone_sharp.gdshader") as Shader
	_sh_metal_stepped = load("res://shaders/hd2d_lab_metal_stepped.gdshader") as Shader
	_sh_unlit = load("res://shaders/hd2d_lab_unlit.gdshader") as Shader
	_sh_glass = load("res://shaders/hd2d_lab_glass.gdshader") as Shader
	_sh_cutout = load("res://shaders/hd2d_lab_cutout.gdshader") as Shader
	_sh_hero = load("res://shaders/hd2d_sprite_lit.gdshader") as Shader
	_sh_orb = load("res://shaders/hd2d_lab_celestial_orb.gdshader") as Shader


func _tex(path: String) -> Texture2D:
	if _tex_cache.has(path):
		return _tex_cache[path]
	var t := load(path) as Texture2D
	_tex_cache[path] = t
	return t


func _tex_or(primary_dir: String, fallback_dir: String, fname: String) -> Texture2D:
	var p := primary_dir + fname
	if ResourceLoader.exists(p):
		return _tex(p)
	return _tex(fallback_dir + fname)


func _build_environments() -> void:
	_world_env = WorldEnvironment.new()
	add_child(_world_env)

	# 1. Pure Unlit (ZERO tonemap twist, ZERO SSAO/SSIL/bloom/fog/grading!)
	_env_unlit = Environment.new()
	_env_unlit.background_mode = Environment.BG_COLOR
	_env_unlit.background_color = Color(0.085, 0.085, 0.105)
	_env_unlit.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_env_unlit.tonemap_exposure = 1.0
	_env_unlit.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env_unlit.ambient_light_energy = 0.0
	_env_unlit.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED

	# 2. Neutral White Studio Daylight (locked ACES 1.04)
	_env_neutral = Environment.new()
	_env_neutral.background_mode = Environment.BG_COLOR
	_env_neutral.background_color = Color(0.18, 0.18, 0.20)
	_env_neutral.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env_neutral.ambient_light_color = Color(0.95, 0.96, 1.0)
	_env_neutral.ambient_light_energy = 0.42
	_env_neutral.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_env_neutral.tonemap_mode = Environment.TONE_MAPPER_ACES
	_env_neutral.tonemap_exposure = 1.04
	_env_neutral.tonemap_white = 5.6
	_env_neutral.ssao_enabled = true
	_env_neutral.ssao_radius = 1.4
	_env_neutral.ssao_intensity = 1.45

	# 3. Cathedral Motivated Lighting Bench (locked ACES 1.04, warm dawn key + cool twilight rim + candle amber!)
	_env_cath_bench = Environment.new()
	_env_cath_bench.background_mode = Environment.BG_COLOR
	_env_cath_bench.background_color = Color(0.075, 0.070, 0.115)
	_env_cath_bench.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env_cath_bench.ambient_light_color = Color(0.30, 0.27, 0.42)
	_env_cath_bench.ambient_light_energy = 0.44
	_env_cath_bench.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_env_cath_bench.tonemap_mode = Environment.TONE_MAPPER_ACES
	_env_cath_bench.tonemap_exposure = 1.04
	_env_cath_bench.tonemap_white = 5.6
	_env_cath_bench.ssao_enabled = true
	_env_cath_bench.ssao_radius = 1.65
	_env_cath_bench.ssao_intensity = 1.85
	_env_cath_bench.ssil_enabled = true
	_env_cath_bench.ssil_radius = 4.5
	_env_cath_bench.ssil_intensity = 0.55
	_env_cath_bench.glow_enabled = true
	_env_cath_bench.glow_normalized = true
	_env_cath_bench.glow_intensity = 0.30
	_env_cath_bench.glow_strength = 0.55
	_env_cath_bench.glow_bloom = 0.08
	_env_cath_bench.glow_hdr_threshold = 0.95
	_env_cath_bench.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT


func _reg_bench_slot(mi: MeshInstance3D, si: int, mat_key: String, uv_scale: float = 1.0) -> void:
	if not _bench_meshes.has(mat_key):
		_bench_meshes[mat_key] = []
	_bench_meshes[mat_key].append({"mi": mi, "si": si, "mat_key": mat_key, "uv_scale": uv_scale})


func _make_box_metric(sz: Vector3, tile_m: float = 4.0) -> ArrayMesh:
	# Clean box mesh with true 1:1 world-metric UVs (1.0 UV = tile_m meters on EVERY face!)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hx := sz.x * 0.5
	var hy := sz.y * 0.5
	var hz := sz.z * 0.5
	var faces := [
		# +Z front
		[Vector3(-hx,-hy, hz), Vector3( hx,-hy, hz), Vector3( hx, hy, hz), Vector3(-hx, hy, hz), sz.x, sz.y],
		# -Z back
		[Vector3( hx,-hy,-hz), Vector3(-hx,-hy,-hz), Vector3(-hx, hy,-hz), Vector3( hx, hy,-hz), sz.x, sz.y],
		# +X right
		[Vector3( hx,-hy, hz), Vector3( hx,-hy,-hz), Vector3( hx, hy,-hz), Vector3( hx, hy, hz), sz.z, sz.y],
		# -X left
		[Vector3(-hx,-hy,-hz), Vector3(-hx,-hy, hz), Vector3(-hx, hy, hz), Vector3(-hx, hy,-hz), sz.z, sz.y],
		# +Y top
		[Vector3(-hx, hy, hz), Vector3( hx, hy, hz), Vector3( hx, hy,-hz), Vector3(-hx, hy,-hz), sz.x, sz.z],
		# -Y bottom
		[Vector3(-hx,-hy,-hz), Vector3( hx,-hy,-hz), Vector3( hx,-hy, hz), Vector3(-hx,-hy, hz), sz.x, sz.z],
	]
	for f in faces:
		var v0: Vector3 = f[0]; var v1: Vector3 = f[1]; var v2: Vector3 = f[2]; var v3: Vector3 = f[3]
		var uw: float = float(f[4]) / tile_m
		var vh: float = float(f[5]) / tile_m
		# Godot SurfaceTool front-face winding is CLOCKWISE when viewed from outside!
		var n := (v1 - v0).cross(v2 - v0).normalized()
		var pts := [v0, v2, v1, v0, v3, v2]
		var uvs := [Vector2(0, vh), Vector2(uw, 0), Vector2(uw, vh), Vector2(0, vh), Vector2(0, 0), Vector2(uw, 0)]
		for k in range(6):
			st.set_normal(n)
			st.set_uv(uvs[k])
			st.add_vertex(pts[k])
	st.generate_tangents()
	return st.commit()


func _make_curved_drape(w: float, h: float, bow_z: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nu := 4; var nv := 6
	for iv in range(nv):
		for iu in range(nu):
			for q in [[iu,iv],[iu+1,iv],[iu+1,iv+1],[iu,iv],[iu+1,iv+1],[iu,iv+1]]:
				var u := float(q[0]) / float(nu)
				var v := float(q[1]) / float(nv)
				st.set_uv(Vector2(u, v))
				st.add_vertex(Vector3((u - 0.5) * w, (0.5 - v) * h, sin(u * PI) * bow_z + sin(v * PI * 1.4) * bow_z * 0.3))
	st.generate_normals()
	return st.commit()


func _spawn_bench_glb(glb_name: String, pos: Vector3, rot_y: float, scl: Vector3, gold_uv: float = 1.0, iron_uv: float = 1.0, cast_sh: bool = true) -> Node3D:
	var inst := (load(MOD_DIR + glb_name) as PackedScene).instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees.y = rot_y
	inst.scale = scl
	_bench_root.add_child(inst)
	_walk_register_bench(inst, gold_uv, iron_uv, cast_sh)
	return inst


func _walk_register_bench(n: Node, gold_uv: float, iron_uv: float, cast_sh: bool) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_sh else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var sm := mi.mesh.surface_get_material(si)
				if sm != null:
					var nm := sm.resource_name
					var us := 1.0
					if nm == "Mat_Antique_Gold":
						us = gold_uv
					elif nm == "Mat_Wrought_Iron":
						us = iron_uv
					_reg_bench_slot(mi, si, nm, us)
	for ch in n.get_children():
		_walk_register_bench(ch, gold_uv, iron_uv, cast_sh)


func _build_bench_rig() -> void:
	_bench_root = Node3D.new()
	_bench_root.name = "BenchRig"
	add_child(_bench_root)

	# Quiet matte neutral backdrop far behind the bench
	var bg := MeshInstance3D.new()
	var bgq := QuadMesh.new()
	bgq.size = Vector2(46.0, 24.0)
	bg.mesh = bgq
	bg.position = Vector3(0.0, 8.0, -7.5)
	_bench_bg_mat = StandardMaterial3D.new()
	_bench_bg_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_bench_bg_mat.albedo_color = Color(0.09, 0.085, 0.12)
	bg.material_override = _bench_bg_mat
	bg.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_bench_root.add_child(bg)

	# 1. Ancient Flagstone Floor Deck (24m x 24m, exact 1 UV = 4.0 m!)
	var fl := MeshInstance3D.new()
	fl.mesh = _make_box_metric(Vector3(24.0, 0.4, 24.0), 4.0)
	fl.position = Vector3(0.0, -0.2, 4.0)
	_bench_root.add_child(fl)
	_reg_bench_slot(fl, 0, "Mat_Floor_Stone", 1.0)

	# 2. Plain Ashlar Stone Wall Slab (4.4m x 4.4m, exact 1 UV = 4.0 m) + Carved Stone Plinth & Cornice
	var wall := MeshInstance3D.new()
	wall.mesh = _make_box_metric(Vector3(4.4, 4.4, 0.65), 4.0)
	wall.position = Vector3(-5.15, 2.2, -2.0)
	_bench_root.add_child(wall)
	_reg_bench_slot(wall, 0, "Mat_Wall_Ashlar", 1.0)

	var plinth := MeshInstance3D.new()
	plinth.mesh = _make_box_metric(Vector3(4.65, 0.55, 0.85), 4.0)
	plinth.position = Vector3(-5.15, 0.275, -1.95)
	_bench_root.add_child(plinth)
	_reg_bench_slot(plinth, 0, "Mat_Carved_Stone", 1.0)

	var corn := MeshInstance3D.new()
	corn.mesh = _make_box_metric(Vector3(4.65, 0.42, 0.88), 4.0)
	corn.position = Vector3(-5.15, 4.55, -1.92)
	_bench_root.add_child(corn)
	_reg_bench_slot(corn, 0, "Mat_Carved_Stone", 1.0)

	# 3. Gothic Clustered Pier (true 1:1 world scale — plinth + fluted limestone drum shaft!)
	_spawn_bench_glb("v3_pier_slender.glb", Vector3(-2.45, 0.0, -0.75), 18.0, Vector3.ONE, 1.0, 1.0, true)

	# 4. Sculpted 16-Leaf Antique-Gold Pier Capital at EYE LEVEL (exact 1:1 world scale!)
	#    Capital gold sits at local Y[17.71..19.31], carved abacus Y[19.31..20.5] -> offset Y = -16.75!
	_spawn_bench_glb("v3_pier_slender.glb", Vector3(-0.15, -16.75, -0.55), 22.0, Vector3.ONE, 1.0, 1.0, true)
	var cap_pad := MeshInstance3D.new()
	cap_pad.mesh = _make_box_metric(Vector3(1.9, 0.90, 1.9), 4.0)
	cap_pad.position = Vector3(-0.15, 0.45, -0.55)
	_bench_root.add_child(cap_pad)
	_reg_bench_slot(cap_pad, 0, "Mat_Carved_Stone", 1.0)

	# 5. Traditional Leaded Stained Glass Sample (backlit Sun-Eye section @ TRUE 1:1 world px/m inside stone frame!)
	#    Full center lancet is 8.2m x 17.8m -> a 3.0m x 4.4m crop around the iconic Sun-Eye is uv_span = (3.0/8.2, 4.4/17.8)!
	var gw := 3.0; var gh := 4.4
	var gf_l := MeshInstance3D.new(); gf_l.mesh = _make_box_metric(Vector3(0.42, gh + 0.8, 0.72), 4.0); gf_l.position = Vector3(1.85 - gw * 0.5 - 0.21, 2.75, -2.25); _bench_root.add_child(gf_l); _reg_bench_slot(gf_l, 0, "Mat_Carved_Stone", 1.0)
	var gf_r := MeshInstance3D.new(); gf_r.mesh = _make_box_metric(Vector3(0.42, gh + 0.8, 0.72), 4.0); gf_r.position = Vector3(1.85 + gw * 0.5 + 0.21, 2.75, -2.25); _bench_root.add_child(gf_r); _reg_bench_slot(gf_r, 0, "Mat_Carved_Stone", 1.0)
	var gf_b := MeshInstance3D.new(); gf_b.mesh = _make_box_metric(Vector3(gw + 0.84, 0.65, 0.78), 4.0); gf_b.position = Vector3(1.85, 0.325, -2.25); _bench_root.add_child(gf_b); _reg_bench_slot(gf_b, 0, "Mat_Carved_Stone", 1.0)
	var gf_t := MeshInstance3D.new(); gf_t.mesh = _make_box_metric(Vector3(gw + 0.84, 0.45, 0.78), 4.0); gf_t.position = Vector3(1.85, 5.15, -2.25); _bench_root.add_child(gf_t); _reg_bench_slot(gf_t, 0, "Mat_Carved_Stone", 1.0)
	var gq := MeshInstance3D.new()
	var gqm := QuadMesh.new(); gqm.size = Vector2(gw, gh)
	gq.mesh = gqm
	gq.position = Vector3(1.85, 2.78, -2.42)
	gq.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_bench_root.add_child(gq)
	_reg_bench_slot(gq, 0, "Mat_Glass_Sample", 1.0)

	# 6. Carved Altar Block + Draped Liturgical Altar Cloth + Antique Gilded Astral Armillary Sphere!
	var alt := MeshInstance3D.new()
	alt.mesh = _make_box_metric(Vector3(2.4, 1.05, 1.5), 4.0)
	alt.position = Vector3(3.15, 0.525, 0.85)
	_bench_root.add_child(alt)
	_reg_bench_slot(alt, 0, "Mat_Carved_Stone", 1.0)

	var acloth := MeshInstance3D.new()
	acloth.mesh = _make_curved_drape(0.88, 1.12, 0.05)
	acloth.position = Vector3(3.15, 0.56, 1.62)
	_bench_root.add_child(acloth)
	_reg_bench_slot(acloth, 0, "Mat_Altar_Cloth", 1.0)

	# Compensated uv_scale: v3_prop_armillary UV tile is 1.4m vs 4.0m -> 0.35!
	_spawn_bench_glb("v3_prop_armillary.glb", Vector3(3.15, 1.05, 0.85), -24.0, Vector3.ONE * 0.72, 0.35 * 0.72, 1.0, true)

	# Candelabra (true 1:1 scale, UV tile 1.0m vs 4.0m -> 0.25!)
	_spawn_bench_glb("v3_prop_candelabra.glb", Vector3(5.30, 0.0, 0.75), -14.0, Vector3.ONE, 0.25, 0.25, true)

	# Hanging Religious Banner (true 1:1 world scale, gold rod UV 1.0m vs 4.0m -> 0.25!)
	_spawn_bench_glb("v3_prop_banner.glb", Vector3(5.85, 5.25, -1.65), -12.0, Vector3.ONE * 0.92, 0.25, 1.0, true)

	# 7. Organic Curved Pixel Vegetation (Hanging Ivy Curtains + Iris/Grass Crack Tufts @ true 1:1!)
	for iv in [
		[Vector3(-6.20, 2.75, -1.58), Vector2(2.2, 4.6), "Mat_Ivy_A", 12.0],
		[Vector3(-3.85, 3.05, -1.56), Vector2(1.9, 3.8), "Mat_Ivy_B", -8.0],
		[Vector3( 3.95, 3.15, -1.95), Vector2(2.1, 4.4), "Mat_Ivy_A", -14.0],
	]:
		var mi := MeshInstance3D.new()
		mi.mesh = _make_curved_drape(iv[1].x, iv[1].y, 0.22)
		mi.position = iv[0]
		mi.rotation_degrees.y = iv[3]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_bench_root.add_child(mi)
		_reg_bench_slot(mi, 0, iv[2], 1.0)

	for fl_s in [
		[Vector3(-4.05, 0.44,  1.25), "Mat_Flora_Iris"],
		[Vector3(-3.10, 0.38,  1.65), "Mat_Flora_Grass"],
		[Vector3( 0.85, 0.42,  1.45), "Mat_Flora_Iris"],
		[Vector3( 1.75, 0.36,  1.95), "Mat_Flora_Grass"],
		[Vector3( 4.45, 0.40,  1.60), "Mat_Flora_Iris"],
	]:
		for ang in [-18.0, 24.0]:
			var mi := MeshInstance3D.new()
			mi.mesh = _make_curved_drape(1.25, 1.00, 0.10)
			mi.position = fl_s[0]
			mi.rotation_degrees.y = ang
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_bench_root.add_child(mi)
			_reg_bench_slot(mi, 0, fl_s[1], 1.0)

	# 8. Real 96px 2D HeroWarrior Sprite (2.22m world height -> ~43.2 px/m reference benchmark!)
	var h_alb := _tex(HERO_DIR + "hero_h96_mid_idle_0.png")
	var h_nrm := _tex(HERO_DIR + "hero_h96_mid_idle_0_nrm.png")
	var h_orm := _tex(HERO_DIR + "hero_h96_mid_idle_0_orm.png")
	_bench_hero_lit_mat = ShaderMaterial.new()
	_bench_hero_lit_mat.shader = _sh_hero
	_bench_hero_lit_mat.set_shader_parameter("albedo_tex", h_alb)
	_bench_hero_lit_mat.set_shader_parameter("normal_tex", h_nrm)
	_bench_hero_lit_mat.set_shader_parameter("orm_tex", h_orm)
	_bench_hero_lit_mat.set_shader_parameter("normal_strength", 1.35)
	_bench_hero_lit_mat.set_shader_parameter("cel_steps", 4.0)
	_bench_hero_lit_mat.set_shader_parameter("cel_blend", 0.50)
	_bench_hero_lit_mat.set_shader_parameter("shadow_lift", 0.22)
	_bench_hero_lit_mat.set_shader_parameter("shadow_tint", Color(0.24, 0.21, 0.32))
	_bench_hero_lit_mat.set_shader_parameter("rim_strength", 0.72)

	_bench_hero_unlit_mat = ShaderMaterial.new()
	_bench_hero_unlit_mat.shader = _sh_unlit
	_bench_hero_unlit_mat.set_shader_parameter("albedo_tex", h_alb)
	_bench_hero_unlit_mat.set_shader_parameter("use_alpha_scissor", true)
	_bench_hero_unlit_mat.set_shader_parameter("alpha_scissor", 0.42)

	var aspect := float(h_alb.get_width()) / maxf(1.0, float(h_alb.get_height()))
	var hh := 2.22
	var hqm := QuadMesh.new(); hqm.size = Vector2(hh * aspect, hh)
	_bench_hero_quad = MeshInstance3D.new()
	_bench_hero_quad.mesh = hqm
	_bench_hero_quad.position = Vector3(-1.32, hh * 0.485, 2.05)
	_bench_hero_quad.material_override = _bench_hero_lit_mat
	_bench_hero_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_bench_root.add_child(_bench_hero_quad)

	# --- 3 Bench Light Rigs (Neutral White / Cathedral Motivated / Raking Oblique) ---
	_bench_lights_neutral = Node3D.new(); _bench_root.add_child(_bench_lights_neutral)
	var nk := DirectionalLight3D.new()
	nk.light_color = Color(1.0, 1.0, 1.0); nk.light_energy = 1.42; nk.shadow_enabled = true; nk.shadow_blur = 2.0
	nk.look_at_from_position(Vector3(7.0, 10.5, 9.0), Vector3(0.0, 1.8, 0.0), Vector3.UP)
	_bench_lights_neutral.add_child(nk)
	var nf := DirectionalLight3D.new()
	nf.light_color = Color(0.95, 0.97, 1.0); nf.light_energy = 0.38; nf.shadow_enabled = false
	nf.look_at_from_position(Vector3(-8.0, 5.5, 6.0), Vector3(0.0, 1.5, 0.0), Vector3.UP)
	_bench_lights_neutral.add_child(nf)

	_bench_lights_cath = Node3D.new(); _bench_root.add_child(_bench_lights_cath)
	var ck := DirectionalLight3D.new()
	ck.light_color = Color(1.0, 0.80, 0.58); ck.light_energy = 1.52; ck.shadow_enabled = true; ck.shadow_blur = 2.6
	ck.look_at_from_position(Vector3(9.5, 11.5, 7.5), Vector3(-1.5, 1.6, 0.0), Vector3.UP)
	_bench_lights_cath.add_child(ck)
	var cr := DirectionalLight3D.new()
	cr.light_color = Color(0.60, 0.68, 0.96); cr.light_energy = 0.46; cr.shadow_enabled = false
	cr.look_at_from_position(Vector3(-10.0, 7.0, 5.0), Vector3(1.5, 2.0, -0.5), Vector3.UP)
	_bench_lights_cath.add_child(cr)
	var co := OmniLight3D.new()
	co.position = Vector3(4.95, 2.95, 1.45); co.light_color = Color(1.0, 0.64, 0.28)
	co.light_energy = 9.5; co.omni_range = 10.5; co.omni_attenuation = 1.75
	_bench_lights_cath.add_child(co)
	var cg := OmniLight3D.new()
	cg.position = Vector3(1.85, 2.80, -0.90); cg.light_color = Color(0.84, 0.66, 0.98)
	cg.light_energy = 4.2; cg.omni_range = 8.0; cg.omni_attenuation = 1.6
	_bench_lights_cath.add_child(cg)

	_bench_lights_rake = Node3D.new(); _bench_root.add_child(_bench_lights_rake)
	var rk := DirectionalLight3D.new()
	rk.light_color = Color(1.0, 0.93, 0.82); rk.light_energy = 2.15; rk.shadow_enabled = true; rk.shadow_blur = 1.6
	rk.look_at_from_position(Vector3(14.0, 4.2, 4.2), Vector3(-2.0, 1.5, -1.2), Vector3.UP)
	_bench_lights_rake.add_child(rk)
	var rf := DirectionalLight3D.new()
	rf.light_color = Color(0.68, 0.74, 0.94); rf.light_energy = 0.25
	rf.look_at_from_position(Vector3(-8.0, 6.0, 8.0), Vector3(0.0, 1.5, 0.0), Vector3.UP)
	_bench_lights_rake.add_child(rf)


func _build_ingame_rig() -> void:
	var ps := load("res://scenes/cathedral_hd2d_v2.tscn") as PackedScene
	_cath_root = ps.instantiate() as Node3D
	_cath_root.name = "InGameCathedralRAM"
	add_child(_cath_root)
	# Freeze continuous dust/candle jitter so temporal pan test measures PURE texture/filter stability!
	_cath_root.set_process(false)
	_cath_root.set_physics_process(false)
	# Adopt its Environment/CameraAttributes & remove duplicate WorldEnvironment + Camera3D to keep 0 warnings
	for ch in _cath_root.get_children():
		if ch is WorldEnvironment:
			_cath_env_node = ch as WorldEnvironment
			_env_ingame = _cath_env_node.environment.duplicate() as Environment
			_cam_attr_ingame = _cath_env_node.camera_attributes.duplicate() as CameraAttributesPractical
			_cath_env_node.environment = null
			_cath_env_node.camera_attributes = null
		elif ch is Camera3D:
			(ch as Camera3D).current = false
	_cam.current = true
	_scan_cath_slots(_cath_root, "")


func _scan_cath_slots(n: Node, ancestor_tag: String) -> void:
	var tag := ancestor_tag
	if n.name.begins_with("AstralArmillary"):
		tag = "armillary"
	elif n.name.begins_with("Candelabra"):
		tag = "candelabra"
	elif n.name.find("banner") >= 0 or n.name.find("Banner") >= 0:
		tag = "banner"

	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		if mi.material_override != null and mi.material_override is ShaderMaterial:
			var sm := mi.material_override as ShaderMaterial
			var atex: Variant = sm.get_shader_parameter("albedo_tex")
			if atex is Texture2D:
				var rp := (atex as Texture2D).resource_path
				for k in ["ivy_px_a.png", "ivy_px_b.png", "flora_px_iris.png", "flora_px_grass.png"]:
					if rp.ends_with(k):
						_cath_slots.append({"mi": mi, "si": -1, "mat_key": k, "uv_scale": 1.0, "orig_mat": sm})
		elif mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var bm := mi.mesh.surface_get_material(si)
				if bm != null:
					var nm := bm.resource_name
					if nm in ["Mat_Wall_Ashlar", "Mat_Carved_Stone", "Mat_Pier_Stone", "Mat_Floor_Stone",
							  "Mat_Antique_Gold", "Mat_Wrought_Iron", "Mat_Glass_Center", "Mat_Glass_Left",
							  "Mat_Glass_Right", "Mat_Banner_Cloth", "Mat_Altar_Cloth", "Mat_Celestial_Orb"]:
						var us := 1.0
						if nm == "Mat_Antique_Gold":
							if tag == "armillary": us = 0.35
							elif tag == "candelabra": us = 0.25
							elif mi.get_parent() != null and mi.get_parent().name.find("banner") >= 0: us = 0.25
						elif nm == "Mat_Wrought_Iron" and tag == "candelabra":
							us = 0.25
						_cath_slots.append({"mi": mi, "si": si, "mat_key": nm, "uv_scale": us, "orig_mat": mi.get_surface_override_material(si)})
	for ch in n.get_children():
		_scan_cath_slots(ch, tag)


func _set_rig_mode(in_game: bool) -> void:
	_in_game_view = in_game
	_bench_root.visible = not in_game
	_cath_root.visible = in_game
	if in_game:
		_world_env.environment = _env_ingame
		_world_env.camera_attributes = _cam_attr_ingame
	else:
		_world_env.camera_attributes = null


func _group_dirs(group_id: String) -> Dictionary:
	# Maps each material class to its texture directory (supports uniform A..F AND Hybrid H 32/48/64!)
	if group_id == "F":
		return {"arch": V3_TEX, "carved": V3_TEX, "metal": V3_TEX, "cloth": V3_TEX, "veg": V3_TEX, "glass": V3_TEX, "comp_uv": false, "sz_arch": 384.0, "sz_carv": 384.0, "sz_met": 192.0}
	if group_id == "H":
		return {
			"arch": LAB_TEX + "group_C/",    # 32 px/m, 6 stops (wall, floor, pier)
			"carved": LAB_TEX + "group_D/",  # 48 px/m, 8 stops (carved stone, capitals, altar)
			"metal": LAB_TEX + "group_D/",   # 48 px/m, 8 stops (armillary, gold capital, candelabra)
			"cloth": LAB_TEX + "group_D/",   # 48 px/m, 8 stops (banners, altar runner)
			"veg": LAB_TEX + "group_D/",     # 48 px/m, 8 stops (ivy, iris, grass)
			"glass": LAB_TEX + "group_D/",   # 64 px/m, 40-color indexed medieval glass!
			"comp_uv": true, "sz_arch": 128.0, "sz_carv": 192.0, "sz_met": 192.0,
		}
	var sz_map := {"A": 64.0, "B": 96.0, "C": 128.0, "D": 192.0, "E": 256.0}
	var d := LAB_TEX + "group_" + group_id + "/"
	var sz: float = sz_map.get(group_id, 128.0)
	return {"arch": d, "carved": d, "metal": d, "cloth": d, "veg": d, "glass": d, "comp_uv": true, "sz_arch": sz, "sz_carv": sz, "sz_met": sz}


func _make_lab_stone_mat(dir_p: String, fallback: String, prefix: String, flt_mode: String, uv_s: float, sz: float, n_depth: float, r_min: float, r_max: float, r_ovr: float, gain: float, tint: Color, is_metal: bool, met_scale: float, spec_cap: float, ao_str: float, stepped_metal: bool = false, ingame: bool = false, recv_proj: bool = false, proj_str: float = 0.0, vault_dark: float = 0.0, apse_dim: float = 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	if stepped_metal and is_metal:
		m.shader = _sh_metal_stepped
		m.set_shader_parameter("albedo_tex", _tex_or(dir_p, fallback, prefix + "_albedo.png"))
		m.set_shader_parameter("normal_tex", _tex_or(dir_p, fallback, prefix + "_normal.png"))
		m.set_shader_parameter("roughness_tex", _tex_or(dir_p, fallback, prefix + "_roughness.png"))
		m.set_shader_parameter("metallic_tex", _tex_or(dir_p, fallback, prefix + "_metallic.png"))
		m.set_shader_parameter("uv_scale", uv_s)
		m.set_shader_parameter("albedo_tint", tint)
		m.set_shader_parameter("albedo_gain", gain)
		m.set_shader_parameter("normal_depth", n_depth)
		m.set_shader_parameter("spec_steps", 3.0)
		m.set_shader_parameter("spec_strength", 0.68)
		return m

	m.shader = _sh_stone[flt_mode]
	m.set_shader_parameter("albedo_tex", _tex_or(dir_p, fallback, prefix + "_albedo.png"))
	m.set_shader_parameter("normal_tex", _tex_or(dir_p, fallback, prefix + "_normal.png"))
	m.set_shader_parameter("roughness_tex", _tex_or(dir_p, fallback, prefix + "_roughness.png"))
	if is_metal:
		m.set_shader_parameter("ao_tex", _tex_or(dir_p, fallback, "carved_px_ao.png"))
		m.set_shader_parameter("metallic_tex", _tex_or(dir_p, fallback, prefix + "_metallic.png"))
		m.set_shader_parameter("use_metallic_map", true)
	else:
		m.set_shader_parameter("ao_tex", _tex_or(dir_p, fallback, prefix + "_ao.png"))
		m.set_shader_parameter("use_metallic_map", false)
	m.set_shader_parameter("uv_scale", uv_s)
	m.set_shader_parameter("tex_size", Vector2(sz, sz))
	m.set_shader_parameter("albedo_tint", tint)
	m.set_shader_parameter("albedo_gain", gain)
	m.set_shader_parameter("normal_depth", n_depth)
	m.set_shader_parameter("rough_min", r_min)
	m.set_shader_parameter("rough_max", r_max)
	m.set_shader_parameter("rough_override", r_ovr)
	m.set_shader_parameter("metallic_scale", met_scale)
	m.set_shader_parameter("specular_cap", spec_cap)
	m.set_shader_parameter("ao_strength", ao_str)

	if ingame:
		m.set_shader_parameter("macro_weather_amp", 0.065 if not is_metal else 0.03)
		m.set_shader_parameter("vault_darken_strength", vault_dark)
		m.set_shader_parameter("base_damp_strength", 0.26 if not is_metal else 0.04)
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


func _make_unlit_mat(tex: Texture2D, uv_s: float = 1.0, alpha_cut: bool = false) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _sh_unlit
	m.set_shader_parameter("albedo_tex", tex)
	m.set_shader_parameter("uv_scale", uv_s)
	m.set_shader_parameter("use_alpha_scissor", alpha_cut)
	return m


func _apply_bench_custom(dirs: Dictionary, light_mode: String, flt_mode: String, nrm_depth: float = 0.90, floor_r_ovr: float = -1.0, metal_mode: String = "stepped") -> void:
	var unlit := (light_mode == "unlit")
	_bench_lights_neutral.visible = (light_mode == "neutral")
	_bench_lights_cath.visible = (light_mode == "cathedral")
	_bench_lights_rake.visible = (light_mode == "rake")
	if unlit:
		_world_env.environment = _env_unlit
		_bench_bg_mat.albedo_color = Color(0.085, 0.085, 0.105)
		_bench_hero_quad.material_override = _bench_hero_unlit_mat
	elif light_mode == "neutral":
		_world_env.environment = _env_neutral
		_bench_bg_mat.albedo_color = Color(0.18, 0.18, 0.20)
		_bench_hero_quad.material_override = _bench_hero_lit_mat
	else:
		_world_env.environment = _env_cath_bench
		_bench_bg_mat.albedo_color = Color(0.075, 0.070, 0.115)
		_bench_hero_quad.material_override = _bench_hero_lit_mat

	var fb := LAB_TEX + "group_C/"
	var comp_uv: bool = dirs["comp_uv"]
	var met_step := (metal_mode == "stepped")
	var met_r_min := 0.14 if metal_mode == "chrome" else 0.48
	var met_r_max := 0.24 if metal_mode == "chrome" else 0.84
	var met_s := 0.88 if metal_mode == "chrome" else 0.46
	var met_spec := 0.85 if metal_mode == "chrome" else 0.30

	var orb_m: Material
	if comp_uv:
		var om := ShaderMaterial.new()
		om.shader = _sh_orb
		om.set_shader_parameter("raw_unlit", unlit)
		om.set_shader_parameter("pixel_grid", clampf(float(dirs["sz_met"]) / 6.0, 14.0, 42.0))
		om.set_shader_parameter("nebula_intensity", 0.82 if light_mode == "neutral" else 0.96)
		om.set_shader_parameter("star_intensity", 1.25 if light_mode == "neutral" else 1.50)
		om.set_shader_parameter("rim_intensity", 0.46)
		orb_m = om
	else:
		var sm_orb := StandardMaterial3D.new()
		sm_orb.albedo_color = Color(0.14, 0.12, 0.24)
		sm_orb.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if unlit else BaseMaterial3D.SHADING_MODE_PER_PIXEL
		sm_orb.metallic = 0.36; sm_orb.roughness = 0.54
		orb_m = sm_orb
	var wax_m := StandardMaterial3D.new()
	wax_m.albedo_color = Color(0.92, 0.84, 0.70)
	wax_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if unlit else BaseMaterial3D.SHADING_MODE_PER_PIXEL
	wax_m.roughness = 0.74

	for mk in _bench_meshes.keys():
		for slot in _bench_meshes[mk]:
			var mi: MeshInstance3D = slot["mi"]
			var si: int = slot["si"]
			var us: float = slot["uv_scale"] if comp_uv else 1.0
			var mat: Material = null
			match mk:
				"Mat_Wall_Ashlar":
					mat = _make_unlit_mat(_tex_or(dirs["arch"], fb, "wall_px_albedo.png"), us) if unlit else _make_lab_stone_mat(dirs["arch"], fb, "wall_px", flt_mode, us, dirs["sz_arch"], nrm_depth, 0.78, 0.97, -1.0, 1.0, Color.WHITE, false, 0.0, 0.18, 0.55)
				"Mat_Floor_Stone":
					var f_spec := 0.72 if (floor_r_ovr >= 0.0 and floor_r_ovr < 0.35) else 0.26
					mat = _make_unlit_mat(_tex_or(dirs["arch"], fb, "floor_px_albedo.png"), us) if unlit else _make_lab_stone_mat(dirs["arch"], fb, "floor_px", flt_mode, us, dirs["sz_arch"], nrm_depth, 0.58, 0.96, floor_r_ovr, 1.0, Color.WHITE, false, 0.0, f_spec, 0.55)
				"Mat_Pier_Stone":
					mat = _make_unlit_mat(_tex_or(dirs["arch"], fb, "pier_px_albedo.png"), us) if unlit else _make_lab_stone_mat(dirs["arch"], fb, "pier_px", flt_mode, us, dirs["sz_arch"], nrm_depth, 0.64, 0.94, -1.0, 1.02, Color.WHITE, false, 0.0, 0.22, 0.50)
				"Mat_Carved_Stone":
					mat = _make_unlit_mat(_tex_or(dirs["carved"], fb, "carved_px_albedo.png"), us) if unlit else _make_lab_stone_mat(dirs["carved"], fb, "carved_px", flt_mode, us, dirs["sz_carv"], nrm_depth, 0.66, 0.95, -1.0, 1.02, Color.WHITE, false, 0.0, 0.22, 0.55)
				"Mat_Antique_Gold":
					mat = _make_unlit_mat(_tex_or(dirs["metal"], fb, "gold_px_albedo.png"), us) if unlit else _make_lab_stone_mat(dirs["metal"], fb, "gold_px", flt_mode, us, dirs["sz_met"], nrm_depth * 0.9, met_r_min, met_r_max, -1.0, 1.10, Color(1.0, 0.96, 0.88), true, met_s, met_spec, 0.25, met_step)
				"Mat_Wrought_Iron":
					mat = _make_unlit_mat(_tex_or(dirs["metal"], fb, "iron_px_albedo.png"), us) if unlit else _make_lab_stone_mat(dirs["metal"], fb, "iron_px", flt_mode, us, dirs["sz_met"], nrm_depth * 0.9, 0.56, 0.88, -1.0, 0.96, Color(0.92, 0.94, 1.0), true, 0.48, 0.24, 0.25, met_step)
				"Mat_Glass_Sample":
					var gm := ShaderMaterial.new()
					gm.shader = _sh_glass
					gm.set_shader_parameter("glass_albedo", _tex_or(dirs["glass"], fb, "glass_center_albedo.png"))
					gm.set_shader_parameter("glass_mosaic", _tex_or(dirs["glass"], fb, "glass_center_mosaic.png"))
					gm.set_shader_parameter("raw_unlit", unlit)
					gm.set_shader_parameter("daylight_intensity", 1.15 if light_mode == "neutral" else 1.48)
					# True 1:1 crop of iconic Sun-Eye upper center (full window 8.2x17.8m -> 3.0x4.4m = 0.366 x 0.247)
					gm.set_shader_parameter("uv_offset", Vector2(0.317, 0.145))
					gm.set_shader_parameter("uv_span", Vector2(0.366, 0.247))
					mat = gm
				"Mat_Banner_Cloth":
					mat = _make_unlit_mat(_tex_or(dirs["cloth"], fb, "banner_px_albedo.png"), 1.0, true) if unlit else _make_cutout_mat(_tex_or(dirs["cloth"], fb, "banner_px_albedo.png"), false, 0.06, false)
				"Mat_Altar_Cloth":
					mat = _make_unlit_mat(_tex_or(dirs["cloth"], fb, "altar_cloth_px_albedo.png"), 1.0, true) if unlit else _make_cutout_mat(_tex_or(dirs["cloth"], fb, "altar_cloth_px_albedo.png"), false, 0.06, false)
				"Mat_Ivy_A":
					mat = _make_unlit_mat(_tex_or(dirs["veg"], fb, "ivy_px_a.png"), 1.0, true) if unlit else _make_cutout_mat(_tex_or(dirs["veg"], fb, "ivy_px_a.png"), false, 0.04, false)
				"Mat_Ivy_B":
					mat = _make_unlit_mat(_tex_or(dirs["veg"], fb, "ivy_px_b.png"), 1.0, true) if unlit else _make_cutout_mat(_tex_or(dirs["veg"], fb, "ivy_px_b.png"), false, 0.04, false)
				"Mat_Flora_Iris":
					mat = _make_unlit_mat(_tex_or(dirs["veg"], fb, "flora_px_iris.png"), 1.0, true) if unlit else _make_cutout_mat(_tex_or(dirs["veg"], fb, "flora_px_iris.png"), true, 0.08, false)
				"Mat_Flora_Grass":
					mat = _make_unlit_mat(_tex_or(dirs["veg"], fb, "flora_px_grass.png"), 1.0, true) if unlit else _make_cutout_mat(_tex_or(dirs["veg"], fb, "flora_px_grass.png"), true, 0.08, false)
				"Mat_Celestial_Orb":
					mat = orb_m
				"Mat_Wax_Candle":
					mat = wax_m
			if mat != null:
				mi.set_surface_override_material(si, mat)


func _make_cutout_mat(tex: Texture2D, anchor_bot: bool, self_illum: float, aerial: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _sh_cutout
	m.set_shader_parameter("albedo_tex", tex)
	m.set_shader_parameter("anchor_bottom", anchor_bot)
	m.set_shader_parameter("self_illum", self_illum)
	m.set_shader_parameter("enable_aerial_fog", aerial)
	return m


func _apply_bench_group(group_id: String, light_mode: String, flt_mode: String) -> void:
	var dirs := _group_dirs(group_id)
	var mm := "ggx" if group_id == "F" else "stepped"
	var fm := "sharp_aniso" if group_id == "F" else flt_mode
	_apply_bench_custom(dirs, light_mode, fm, 0.90, -1.0, mm)


func _apply_ingame_group(group_id: String, flt_mode: String = "nearest_mip_aniso") -> void:
	if group_id == "F":
		# Restore exact original untouched V3 baseline materials in RAM!
		for s in _cath_slots:
			var mi: MeshInstance3D = s["mi"]
			var si: int = s["si"]
			if si < 0:
				mi.material_override = s["orig_mat"]
			else:
				mi.set_surface_override_material(si, s["orig_mat"])
		return
	var dirs := _group_dirs(group_id)
	_apply_ingame_dirs(dirs, flt_mode)


func _apply_ingame_dirs(dirs: Dictionary, flt_mode: String) -> void:
	var fb := LAB_TEX + "group_C/"
	var cache := {}
	var comp_uv: bool = dirs["comp_uv"]
	for s in _cath_slots:
		var mi: MeshInstance3D = s["mi"]
		var si: int = s["si"]
		var mk: String = s["mat_key"]
		var us: float = s["uv_scale"] if comp_uv else 1.0
		var ck := "%s_%.3f" % [mk, us]
		if not cache.has(ck):
			var mat: Material = null
			match mk:
				"Mat_Wall_Ashlar":
					mat = _make_lab_stone_mat(dirs["arch"], fb, "wall_px", flt_mode, us, dirs["sz_arch"], 0.92, 0.78, 0.97, -1.0, 0.90, Color(0.95, 0.93, 1.0), false, 0.0, 0.16, 0.65, false, true, false, 0.0, 0.36, 0.18)
				"Mat_Carved_Stone":
					mat = _make_lab_stone_mat(dirs["carved"], fb, "carved_px", flt_mode, us, dirs["sz_carv"], 0.98, 0.66, 0.95, -1.0, 0.98, Color(0.98, 0.96, 1.0), false, 0.0, 0.22, 0.65, false, true, true, 4.80, 0.28, 0.12)
				"Mat_Pier_Stone":
					mat = _make_lab_stone_mat(dirs["arch"], fb, "pier_px", flt_mode, us, dirs["sz_arch"], 0.90, 0.62, 0.93, -1.0, 1.00, Color(0.98, 0.96, 1.0), false, 0.0, 0.24, 0.62, false, true, true, 0.85, 0.24, 0.12)
				"Mat_Floor_Stone":
					mat = _make_lab_stone_mat(dirs["arch"], fb, "floor_px", flt_mode, us, dirs["sz_arch"], 1.12, 0.58, 0.96, -1.0, 0.92, Color(0.96, 0.94, 1.0), false, 0.0, 0.26, 0.68, false, true, true, 6.20, 0.0, 0.0)
				"Mat_Antique_Gold":
					mat = _make_lab_stone_mat(dirs["metal"], fb, "gold_px", flt_mode, us, dirs["sz_met"], 0.82, 0.50, 0.82, -1.0, 1.18, Color(1.0, 0.94, 0.82), true, 0.44, 0.28, 0.22, false, true, false, 0.0, 0.18, 0.06)
				"Mat_Wrought_Iron":
					mat = _make_lab_stone_mat(dirs["metal"], fb, "iron_px", flt_mode, us, dirs["sz_met"], 0.82, 0.56, 0.86, -1.0, 0.94, Color(0.92, 0.94, 1.0), true, 0.48, 0.24, 0.22, false, true, false, 0.0, 0.18, 0.06)
				"Mat_Glass_Center", "Mat_Glass_Left", "Mat_Glass_Right":
					var tag := "center" if mk.ends_with("Center") else ("left" if mk.ends_with("Left") else "right")
					var gm := ShaderMaterial.new(); gm.shader = _sh_glass
					gm.set_shader_parameter("glass_albedo", _tex_or(dirs["glass"], fb, "glass_" + tag + "_albedo.png"))
					gm.set_shader_parameter("glass_mosaic", _tex_or(dirs["glass"], fb, "glass_" + tag + "_mosaic.png"))
					gm.set_shader_parameter("daylight_intensity", 1.56 if tag == "center" else 1.38)
					mat = gm
				"Mat_Banner_Cloth":
					mat = _make_cutout_mat(_tex_or(dirs["cloth"], fb, "banner_px_albedo.png"), false, 0.07, true)
				"Mat_Altar_Cloth":
					mat = _make_cutout_mat(_tex_or(dirs["cloth"], fb, "altar_cloth_px_albedo.png"), false, 0.08, true)
				"ivy_px_a.png", "ivy_px_b.png":
					mat = _make_cutout_mat(_tex_or(dirs["veg"], fb, mk), false, 0.04, true)
				"flora_px_iris.png", "flora_px_grass.png":
					mat = _make_cutout_mat(_tex_or(dirs["veg"], fb, mk), true, 0.09, true)
				"Mat_Celestial_Orb":
					var om := ShaderMaterial.new()
					om.shader = _sh_orb
					om.set_shader_parameter("raw_unlit", false)
					om.set_shader_parameter("pixel_grid", clampf(float(dirs["sz_met"]) / 6.0, 14.0, 42.0))
					om.set_shader_parameter("nebula_intensity", 0.98)
					om.set_shader_parameter("star_intensity", 1.55)
					om.set_shader_parameter("rim_intensity", 0.52)
					mat = om
			cache[ck] = mat
		if si < 0:
			mi.material_override = cache[ck]
		else:
			mi.set_surface_override_material(si, cache[ck])


# --- Locked Camera Presets ---
func _cam_bench_wide() -> void:
	_cam.fov = 34.0
	_cam.look_at_from_position(Vector3(0.0, 3.05, 14.6), Vector3(0.0, 2.35, -0.4), Vector3.UP)

func _cam_bench_closeup() -> void:
	_cam.fov = 31.0
	_cam.look_at_from_position(Vector3(0.05, 1.95, 7.65), Vector3(0.55, 1.85, -0.25), Vector3.UP)

func _cam_bench_wall_macro() -> void:
	_cam.fov = 28.0
	_cam.look_at_from_position(Vector3(-3.85, 2.05, 6.20), Vector3(-3.85, 1.75, -1.55), Vector3.UP)

func _cam_bench_metal_macro() -> void:
	_cam.fov = 28.0
	_cam.look_at_from_position(Vector3(2.45, 2.40, 6.65), Vector3(2.45, 2.15, 0.45), Vector3.UP)

func _cam_bench_floor_graze(pan_x: float = 0.0, pan_z: float = 0.0) -> void:
	_cam.fov = 36.0
	_cam.look_at_from_position(Vector3(-0.6 + pan_x, 1.55, 10.2 + pan_z), Vector3(-0.6 + pan_x * 0.85, 0.65, -2.2 + pan_z * 0.5), Vector3.UP)

func _cam_ingame_main(pan_x: float = 0.0) -> void:
	_cam.fov = 41.0
	_cam.look_at_from_position(Vector3(pan_x, 5.10, 35.6), Vector3(pan_x * 0.72, 9.25, -6.0), Vector3.UP)


func _wait_frames(n: int = 3) -> void:
	for _i in range(n):
		await get_tree().process_frame
	await RenderingServer.frame_post_draw


func _save_shot(path: String, resize_w: int = 0, resize_h: int = 0) -> void:
	var img := get_viewport().get_texture().get_image()
	if resize_w > 0 and resize_h > 0:
		img.resize(resize_w, resize_h, Image.INTERPOLATE_BILINEAR)
	img.save_png(path)


func _run_automated_lab(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var t0 := Time.get_ticks_msec()
	if OS.get_environment("CD_LAB_QUICK_ORB") == "1":
		print("[LAB] Quick Celestial Orb verification capture -> ", out_dir)
		await _wait_frames(4)
		# Refresh full-res 1600x900 key candidate views with restored purple starfield orb!
		_set_rig_mode(true)
		for pair in [["C", "nearest_mip_aniso", "gC_ingame.png"], ["D", "nearest_mip_aniso", "gD_ingame.png"],
					 ["D", "sharp_aniso", "gD_ingame_sharp.png"], ["H", "nearest_mip_aniso", "gH_ingame.png"],
					 ["H", "sharp_aniso", "gH_ingame_sharp.png"], ["F", "sharp_aniso", "gF_ingame.png"]]:
			_apply_ingame_group(pair[0], pair[1])
			_cam_ingame_main(0.0)
			await _wait_frames(3)
			_save_shot(out_dir.path_join(pair[2]))
		# Tight in-game Armillary telephoto macro (V3 before vs Spec D+ after!)
		_cam.fov = 22.0
		_cam.look_at_from_position(Vector3(0.0, 5.45, 9.2), Vector3(0.0, 5.45, -2.2), Vector3.UP)
		_apply_ingame_group("F", "sharp_aniso")
		await _wait_frames(3)
		_save_shot(out_dir.path_join("orb_macro_v3_before.png"))
		_apply_ingame_group("D", "sharp_aniso")
		await _wait_frames(3)
		_save_shot(out_dir.path_join("orb_macro_D_sharp_after.png"))
		# Bench unlit pixel-art orb check (Satin GGX gold + quantized cosmic nebula!)
		_set_rig_mode(false)
		_cam.fov = 22.0
		_cam.look_at_from_position(Vector3(3.15, 2.85, 5.2), Vector3(3.15, 2.85, 0.85), Vector3.UP)
		_apply_bench_custom(_group_dirs("D"), "unlit", "sharp_aniso", 0.90, -1.0, "ggx")
		await _wait_frames(2)
		_save_shot(out_dir.path_join("orb_bench_unlit.png"))
		_apply_bench_custom(_group_dirs("D"), "cathedral", "sharp_aniso", 0.90, -1.0, "ggx")
		await _wait_frames(2)
		_save_shot(out_dir.path_join("orb_bench_lit_satin_ggx.png"))
		print("[LAB] Quick Orb capture finished in %.1f s!" % ((Time.get_ticks_msec() - t0) / 1000.0))
		get_tree().quit(0)
		return
	print("[LAB] Starting full Pixel Material Lab GPU capture -> ", out_dir)
	await _wait_frames(5)

	# === PHASE 1: SINGLE-VARIABLE ISOLATIONS ===
	# 1A. Texel Density (fixed 6 stops, dither=false, nearest_mip_aniso)
	for dens in [16, 24, 32, 48, 64, 96]:
		var d := V3_TEX if dens == 96 else (LAB_TEX + "sv_dens_%d/" % dens)
		var dirs := {"arch": d, "carved": d, "metal": LAB_TEX + "group_C/", "cloth": LAB_TEX + "group_C/", "veg": LAB_TEX + "group_C/", "glass": LAB_TEX + "group_C/", "comp_uv": (dens != 96), "sz_arch": float(dens * 4), "sz_carv": float(dens * 4), "sz_met": 128.0}
		_set_rig_mode(false)
		_apply_bench_custom(dirs, "neutral", "nearest_mip_aniso", 0.90, -1.0, "stepped")
		_cam_bench_wall_macro()
		await _wait_frames(3)
		_save_shot(out_dir.path_join("sv_dens_%d_bench.png" % dens))

		_set_rig_mode(true)
		_apply_ingame_dirs(dirs, "nearest_mip_aniso")
		_cam_ingame_main(0.0)
		await _wait_frames(3)
		_save_shot(out_dir.path_join("sv_dens_%d_ingame.png" % dens))
	print("[LAB] 1A density sweep done")

	# 1B. Local Color Ramp Count (fixed 32 px/m, dither=false, nearest_mip_aniso)
	_set_rig_mode(false)
	_cam_bench_wall_macro()
	for st in [4, 6, 8, 12]:
		var d := LAB_TEX + "sv_ramp_%d/" % st
		var dirs := {"arch": d, "carved": LAB_TEX + "group_C/", "metal": LAB_TEX + "group_C/", "cloth": LAB_TEX + "group_C/", "veg": LAB_TEX + "group_C/", "glass": LAB_TEX + "group_C/", "comp_uv": true, "sz_arch": 128.0, "sz_carv": 128.0, "sz_met": 128.0}
		_apply_bench_custom(dirs, "unlit", "nearest_mip_aniso")
		await _wait_frames(2)
		_save_shot(out_dir.path_join("sv_ramp_%d_unlit.png" % st))
		_apply_bench_custom(dirs, "cathedral", "nearest_mip_aniso")
		await _wait_frames(2)
		_save_shot(out_dir.path_join("sv_ramp_%d_lit.png" % st))
	print("[LAB] 1B ramp sweep done")

	# 1C. Pixel Cluster Organization (clean vs bayer vs noisy @ fixed 32 px/m, 6 stops)
	for cm in ["clean", "bayer", "noisy"]:
		var d := LAB_TEX + "sv_clust_%s/" % cm
		var dirs := {"arch": d, "carved": LAB_TEX + "group_C/", "metal": LAB_TEX + "group_C/", "cloth": LAB_TEX + "group_C/", "veg": LAB_TEX + "group_C/", "glass": LAB_TEX + "group_C/", "comp_uv": true, "sz_arch": 128.0, "sz_carv": 128.0, "sz_met": 128.0}
		_apply_bench_custom(dirs, "unlit", "nearest_mip_aniso")
		await _wait_frames(2)
		_save_shot(out_dir.path_join("sv_clust_%s_unlit.png" % cm))
		_apply_bench_custom(dirs, "cathedral", "nearest_mip_aniso")
		await _wait_frames(2)
		_save_shot(out_dir.path_join("sv_clust_%s_lit.png" % cm))
	print("[LAB] 1C cluster sweep done")

	# 1D. Normal Map Strength (0.00 / 0.45 / 0.90 / 1.50 under raking oblique light @ group_C)
	var dirs_c := _group_dirs("C")
	_cam_bench_wall_macro()
	for pair in [["000", 0.0], ["045", 0.45], ["090", 0.90], ["150", 1.50]]:
		_apply_bench_custom(dirs_c, "rake", "nearest_mip_aniso", float(pair[1]))
		await _wait_frames(2)
		_save_shot(out_dir.path_join("sv_nrm_%s.png" % pair[0]))
	print("[LAB] 1D normal sweep done")

	# 1E. Roughness Distribution (floor) & Metal Specular (Armillary + Gold Capital)
	_cam_bench_floor_graze()
	for rpair in [["matte", 0.92], ["stepped_px", -1.0], ["glossy_pbr", 0.18]]:
		_apply_bench_custom(dirs_c, "rake", "nearest_mip_aniso", 0.90, float(rpair[1]))
		await _wait_frames(2)
		_save_shot(out_dir.path_join("sv_rgh_%s.png" % rpair[0]))

	_cam_bench_metal_macro()
	for mm in ["stepped", "ggx", "chrome"]:
		_apply_bench_custom(dirs_c, "cathedral", "nearest_mip_aniso", 0.90, -1.0, mm)
		await _wait_frames(2)
		_save_shot(out_dir.path_join("sv_met_%s.png" % mm))
	print("[LAB] 1E roughness & metal sweep done")

	# 1F. Filtering & Mipmap Sweep (static grazing floor + 36 slow pan frames per mode!)
	for fm in ["nearest", "nearest_mip", "nearest_mip_aniso", "sharp_aniso"]:
		_apply_bench_custom(dirs_c, "cathedral", fm, 0.90, -1.0, "stepped")
		_cam_bench_floor_graze(0.0, 0.0)
		await _wait_frames(3)
		_save_shot(out_dir.path_join("sv_flt_%s_static.png" % fm))

		var fdir := out_dir.path_join("frames_flt_" + fm)
		DirAccess.make_dir_recursive_absolute(fdir)
		for fi in range(36):
			var t := float(fi) / 35.0
			_cam_bench_floor_graze(lerpf(-0.65, 0.65, t), lerpf(0.0, -0.55, t))
			await _wait_frames(1)
			_save_shot(fdir.path_join("f_%04d.png" % fi), 800, 450)
	print("[LAB] 1F filtering & pan sequences done")

	# === PHASE 2: COMBINED STYLE GROUPS A..F + H (Hybrid 32/48/64) ===
	var perf := {}
	for gid in ["A", "B", "C", "D", "E", "F", "H"]:
		_set_rig_mode(false)
		_cam_bench_wide()
		_apply_bench_group(gid, "unlit", "nearest_mip_aniso")
		await _wait_frames(3)
		_save_shot(out_dir.path_join("g%s_bench_unlit.png" % gid))

		_apply_bench_group(gid, "neutral", "nearest_mip_aniso")
		await _wait_frames(3)
		_save_shot(out_dir.path_join("g%s_bench_neutral.png" % gid))

		_apply_bench_group(gid, "cathedral", "nearest_mip_aniso")
		await _wait_frames(3)
		_save_shot(out_dir.path_join("g%s_bench_cathedral.png" % gid))

		_cam_bench_closeup()
		await _wait_frames(2)
		_save_shot(out_dir.path_join("g%s_closeup.png" % gid))

		# Actual In-Game Cathedral View (exact V3 92x76x36m geometry & camera, RAM-only override!)
		_set_rig_mode(true)
		_apply_ingame_group(gid, "nearest_mip_aniso")
		_cam_ingame_main(0.0)
		await _wait_frames(4)
		_save_shot(out_dir.path_join("g%s_ingame.png" % gid))

		var vram_mb := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / (1024.0 * 1024.0)
		var draws := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		var tris := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
		perf[gid] = {"vram_mb": snapped(vram_mb, 0.1), "draw_calls": draws, "primitives": tris}

		# 36 gentle walking-speed gameplay lateral pan frames (+/-0.85m -> ~1.8 px/frame)
		# so Farneback dense flow accurately cancels camera motion and isolates TRUE texture crawl!
		var gdir := out_dir.path_join("frames_g" + gid)
		DirAccess.make_dir_recursive_absolute(gdir)
		for fi in range(36):
			var t := float(fi) / 35.0
			_cam_ingame_main(lerpf(-0.85, 0.85, t))
			await _wait_frames(1)
			_save_shot(gdir.path_join("f_%04d.png" % fi), 640, 360)
		print("[LAB] Group ", gid, " complete | VRAM=", perf[gid]["vram_mb"], "MB draws=", draws, " tris=", tris)

	# Bonus In-Game sharp_aniso filter check on both D (48px/8st) and H (Hybrid 32/48/64)!
	for sgid in ["D", "H"]:
		_set_rig_mode(true)
		_apply_ingame_group(sgid, "sharp_aniso")
		_cam_ingame_main(0.0)
		await _wait_frames(3)
		_save_shot(out_dir.path_join("g%s_ingame_sharp.png" % sgid))
		var sdir := out_dir.path_join("frames_g%s_sharp" % sgid)
		DirAccess.make_dir_recursive_absolute(sdir)
		for fi in range(36):
			var t := float(fi) / 35.0
			_cam_ingame_main(lerpf(-0.85, 0.85, t))
			await _wait_frames(1)
			_save_shot(sdir.path_join("f_%04d.png" % fi), 640, 360)

	var jf := FileAccess.open(out_dir.path_join("perf_metrics.json"), FileAccess.WRITE)
	jf.store_string(JSON.stringify(perf, "  "))
	jf.close()
	print("[LAB] ALL CAPTURES FINISHED in %.1f s!" % ((Time.get_ticks_msec() - t0) / 1000.0))
	get_tree().quit(0)


func _unhandled_input(event: InputEvent) -> void:
	if _auto_running or not (event is InputEventKey) or not event.pressed or event.echo:
		return
	var k := (event as InputEventKey).keycode
	match k:
		KEY_1: _cur_group = "A"
		KEY_2: _cur_group = "B"
		KEY_3: _cur_group = "C"
		KEY_4: _cur_group = "D"
		KEY_5: _cur_group = "E"
		KEY_6: _cur_group = "F"
		KEY_7: _cur_group = "H"
		KEY_U: _cur_light = "unlit"
		KEY_N: _cur_light = "neutral"
		KEY_C: _cur_light = "cathedral"
		KEY_F:
			var order := ["nearest", "nearest_mip", "nearest_mip_aniso", "sharp_aniso"]
			_cur_filter = order[(order.find(_cur_filter) + 1) % order.size()]
		KEY_TAB:
			_in_game_view = not _in_game_view
			_set_rig_mode(_in_game_view)
		KEY_M:
			_closeup_view = not _closeup_view
		_:
			return
	if _in_game_view:
		_apply_ingame_group(_cur_group, _cur_filter)
		_cam_ingame_main(0.0)
	else:
		_apply_bench_group(_cur_group, _cur_light, _cur_filter)
		if _closeup_view: _cam_bench_closeup()
		else: _cam_bench_wide()
	print("[LAB] Group=%s Light=%s Filter=%s InGame=%s" % [_cur_group, _cur_light, _cur_filter, str(_in_game_view)])
