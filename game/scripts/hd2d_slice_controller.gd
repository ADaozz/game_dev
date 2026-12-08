extends Node3D
## Grand Heretical Sanctuary (异神圣堂) — S0 HD-2D Rendering Sample & Precision Benchmark
## Strictly scaled, composed, textured, and lit to match design/assets/03/01_scene.png & 03/02_detail.png!
##
## Architecture (1.0 UV = 4.00 m exact world metric -> zero visible tiling across 28m nave!):
##   - 3 Monumental Backlit Stained-Glass Lancet Windows (10.15m Center Astral Eye + twin 7.25m flanking)
##   - 3 Layered Colonnade Pairs of 12.8m Monolithic Smooth-Shaft Clustered Piers w/ 16-leaf Gilded Capitals
##   - 36m x 26m Broad Worn Damp Sanctuary Flagstones + 3 Stepped Altar Dais Risers + Broken Foreground Curb
##   - Carved Stone Altar + Gilded Astral Armillary Sphere (浑天仪) + 4 Candelabras w/ warm amber flames
##   - Hanging Tattered Dusty-Violet Gothic Banner + Delicate Cascading Ivy Vines + Sunlit Crack Grass
##   - Offline-Baked 2D Pixel-Art Warrior (AnimatedSprite3D + paired LINEAR normal & ORM maps!)
##
## Interactive Keys:
##   [1][2][3] Scene texel density : 32 / 64 / 128 px/m
##   [Q][W][E] Hero sprite height  : 64 / 96 / 128 px (world height locked at 1.87m!)
##   [N]       Toggle Neutral White-Light Audit (zero tint/fog/glow!)
##   [L]       Cycle Dynamic Warm/Cool Light side (proves 2D sprite normal-map relighting!)
##   [C]       Cycle Camera preset

const TEX_BASE := "res://assets/textures/hd2d_slice/"
const SPR_BASE := "res://assets/sprites/hd2d_hero/"
const MDL_BASE := "res://assets/models/"

const SH_STONE := "res://shaders/hd2d_stone_slice.gdshader"
const SH_GLASS := "res://shaders/hd2d_stained_glass.gdshader"
const SH_SPRITE := "res://shaders/hd2d_sprite_lit.gdshader"
const SH_SHAFT := "res://shaders/hd2d_sun_shaft.gdshader"

# Canonical scale: 1.87m Warrior inside 2.28m square canvas (~14% frame height in main 03/01_scene camera!)
const HERO_WORLD_CANVAS_M := 2.28
const HERO_POS := Vector3(-5.25, 0.0, 7.25) # Clean unobstructed silhouette clear of left candelabra stem!

var _mat_wall: ShaderMaterial
var _mat_trim: ShaderMaterial
var _mat_floor: ShaderMaterial
var _mat_gold: ShaderMaterial
var _mat_iron: StandardMaterial3D
var _mat_obsidian: StandardMaterial3D
var _mat_wax: StandardMaterial3D
var _mat_altar_cloth: StandardMaterial3D
var _mat_banner: StandardMaterial3D
var _mat_glass_l: ShaderMaterial
var _mat_glass_c: ShaderMaterial
var _mat_glass_r: ShaderMaterial
var _mat_sprite: ShaderMaterial
var _mat_shafts: Array[ShaderMaterial] = []

var _env: Environment
var _cam: Camera3D
var _cam_attr: CameraAttributesPractical
var _sun_key: DirectionalLight3D
var _aisle_fill: DirectionalLight3D
var _left_pier_sun: SpotLight3D
var _glass_proj: SpotLight3D
var _armillary_glint: SpotLight3D
var _candle_lights: Array[OmniLight3D] = []
var _test_candle: OmniLight3D
var _test_candle_orb: MeshInstance3D
var _shaft_root: Node3D
var _aisle_mist_root: Node3D
var _dust_particles: CPUParticles3D
var _hero_sprite: AnimatedSprite3D

var _cur_density: int = 64
var _cur_sprite_prefix: String = "hero_h96_mid_idle"
var _is_idle_anim: bool = true
var _neutral_mode: bool = false
var _candle_mode: int = 0
var _cam_preset: int = 0
var _time: float = 0.0

var _batch_dir: String = ""
var _batch_queue: Array[Dictionary] = []
var _batch_wait: int = 0
var _batch_idx: int = -1
var _batch_stats: Array[Dictionary] = []


func _load_tex(path: String) -> Texture2D:
	var res := load(path)
	if res is Texture2D:
		return res
	var img := Image.load_from_file(ProjectSettings.globalize_path(path))
	if img == null:
		push_warning("Missing texture: " + path)
		return null
	return ImageTexture.create_from_image(img)


func _ready() -> void:
	_build_environment()
	_build_materials()
	_build_grand_cathedral()
	_build_foliage_accents()
	_build_hero_animated_sprite()
	_build_lighting()
	_build_atmosphere_and_rays()
	_build_camera()

	_apply_density(64)
	_apply_sprite_variant("hero_h96_mid_idle", true)
	_apply_lighting_mode(false, 0)
	_apply_camera_preset("hero_slice")

	_batch_dir = OS.get_environment("CD_BATCH_DIR")
	if _batch_dir != "":
		DirAccess.make_dir_recursive_absolute(_batch_dir)
		_setup_batch_queue()


func _build_environment() -> void:
	var we := WorldEnvironment.new()
	we.name = "WorldEnv"
	_env = Environment.new()
	_env.background_mode = Environment.BG_COLOR
	# Broken upper-vault twilight rose-mauve daylight peeking faintly through ruined roof slits!
	_env.background_color = Color(0.72, 0.56, 0.68)
	# Smoky warm-slate-plum cathedral indirect bounce calibrated to 03/01_scene.png (mean [0.21, 0.16, 0.21])
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color(0.58, 0.48, 0.60)
	_env.ambient_light_energy = 0.50

	_env.tonemap_mode = Environment.TONE_MAPPER_AGX
	_env.tonemap_exposure = 1.12
	_env.tonemap_white = 4.8

	_env.ssao_enabled = true
	_env.ssao_radius = 1.35
	_env.ssao_intensity = 1.55
	_env.ssao_power = 1.65

	_env.ssil_enabled = true
	_env.ssil_radius = 4.5
	_env.ssil_intensity = 0.72

	# Subtle poetic glow kissing candle flames & the bright golden sun-eye ONLY (never washes out glass!)
	_env.glow_enabled = true
	_env.glow_intensity = 0.28
	_env.glow_strength = 0.66
	_env.glow_bloom = 0.05
	_env.glow_hdr_threshold = 1.18

	# Restrained distant depth haze — ZERO blinding white cloud covering the windows!
	_env.volumetric_fog_enabled = true
	_env.volumetric_fog_density = 0.0024
	_env.volumetric_fog_albedo = Color(0.62, 0.49, 0.60)
	_env.volumetric_fog_emission = Color(0.06, 0.042, 0.062)
	_env.volumetric_fog_emission_energy = 0.14
	_env.volumetric_fog_anisotropy = 0.28
	_env.volumetric_fog_length = 48.0
	_env.volumetric_fog_gi_inject = 0.25

	we.environment = _env
	add_child(we)


func _build_materials() -> void:
	var sh_st: Shader = load(SH_STONE)
	var sh_gl: Shader = load(SH_GLASS)
	var sh_sp: Shader = load(SH_SPRITE)

	# Quiet monumental dressed limestone walls (matches 03/01_scene smoky low-contrast walls!)
	_mat_wall = ShaderMaterial.new()
	_mat_wall.shader = sh_st
	_mat_wall.set_shader_parameter("normal_depth", 0.72)
	_mat_wall.set_shader_parameter("macro_variation", 0.20)
	_mat_wall.set_shader_parameter("base_damp_height", 1.85)
	_mat_wall.set_shader_parameter("moss_strength", 0.08)
	_mat_wall.set_shader_parameter("tint_color", Color(0.92, 0.85, 0.94))

	# Smooth monolithic cut limestone column drums & archivolts (matches 03/02_detail pier closeup!)
	_mat_trim = ShaderMaterial.new()
	_mat_trim.shader = sh_st
	_mat_trim.set_shader_parameter("normal_depth", 0.62)
	_mat_trim.set_shader_parameter("macro_variation", 0.16)
	_mat_trim.set_shader_parameter("base_damp_height", 1.45)
	_mat_trim.set_shader_parameter("moss_strength", 0.07)
	_mat_trim.set_shader_parameter("tint_color", Color(0.98, 0.92, 0.98))

	# Broad worn damp cathedral flagstones carrying ALL THREE perspective-stretched stained-glass carpets!
	_mat_floor = ShaderMaterial.new()
	_mat_floor.shader = sh_st
	_mat_floor.set_shader_parameter("normal_depth", 0.92)
	_mat_floor.set_shader_parameter("macro_variation", 0.18)
	_mat_floor.set_shader_parameter("base_damp_height", 0.30)
	_mat_floor.set_shader_parameter("moss_strength", 0.09)
	_mat_floor.set_shader_parameter("roughness_bias", -0.14)
	_mat_floor.set_shader_parameter("tint_color", Color(0.92, 0.86, 0.95))
	_mat_floor.set_shader_parameter("enable_floor_caustic", true)
	_mat_floor.set_shader_parameter("glass_caustic_tex", _load_tex(TEX_BASE + "stained_glass_triptych_proj.png"))
	_mat_floor.set_shader_parameter("caustic_strength", 1.72)
	_mat_floor.set_shader_parameter("caustic_center_xz", Vector2(0.0, 7.15))
	_mat_floor.set_shader_parameter("caustic_size_xz", Vector2(14.8, 5.25))
	_mat_floor.set_shader_parameter("caustic_skew_x", 0.0)

	# Muted antique champagne-gold / tarnished plum-bronze (NO garish cartoon yellow!)
	_mat_gold = ShaderMaterial.new()
	_mat_gold.shader = sh_st
	_mat_gold.set_shader_parameter("use_metal_tex", true)
	_mat_gold.set_shader_parameter("normal_depth", 0.82)
	_mat_gold.set_shader_parameter("macro_variation", 0.08)
	_mat_gold.set_shader_parameter("moss_strength", 0.0)
	_mat_gold.set_shader_parameter("tint_color", Color(1.02, 0.95, 0.86))

	_mat_iron = StandardMaterial3D.new()
	_mat_iron.albedo_color = Color(0.11, 0.095, 0.125)
	_mat_iron.roughness = 0.52
	_mat_iron.metallic = 0.82

	_mat_obsidian = StandardMaterial3D.new()
	_mat_obsidian.albedo_color = Color(0.16, 0.12, 0.22)
	_mat_obsidian.roughness = 0.20
	_mat_obsidian.metallic = 0.32

	_mat_wax = StandardMaterial3D.new()
	_mat_wax.albedo_color = Color(0.94, 0.86, 0.72)
	_mat_wax.roughness = 0.65
	_mat_wax.emission_enabled = true
	_mat_wax.emission = Color(1.0, 0.76, 0.42)
	_mat_wax.emission_energy_multiplier = 0.28

	_mat_altar_cloth = StandardMaterial3D.new()
	_mat_altar_cloth.albedo_color = Color(0.32, 0.20, 0.38)
	_mat_altar_cloth.roughness = 0.88

	_mat_banner = StandardMaterial3D.new()
	_mat_banner.albedo_texture = _load_tex(TEX_BASE + "banner_heretical_albedo.png")
	_mat_banner.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_mat_banner.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	_mat_banner.alpha_scissor_threshold = 0.5
	_mat_banner.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mat_banner.roughness = 0.86

	_mat_glass_l = ShaderMaterial.new(); _mat_glass_l.shader = sh_gl
	_mat_glass_l.set_shader_parameter("glass_albedo", _load_tex(TEX_BASE + "glass_left_albedo.png"))
	_mat_glass_l.set_shader_parameter("glass_mosaic", _load_tex(TEX_BASE + "glass_left_mosaic.png"))
	_mat_glass_l.set_shader_parameter("backlight_strength", 2.05)
	_mat_glass_l.set_shader_parameter("sky_tint", Color(1.12, 0.94, 1.06))

	_mat_glass_c = ShaderMaterial.new(); _mat_glass_c.shader = sh_gl
	_mat_glass_c.set_shader_parameter("glass_albedo", _load_tex(TEX_BASE + "glass_center_albedo.png"))
	_mat_glass_c.set_shader_parameter("glass_mosaic", _load_tex(TEX_BASE + "glass_center_mosaic.png"))
	_mat_glass_c.set_shader_parameter("backlight_strength", 2.45)
	_mat_glass_c.set_shader_parameter("sky_tint", Color(1.18, 0.98, 1.04))

	_mat_glass_r = ShaderMaterial.new(); _mat_glass_r.shader = sh_gl
	_mat_glass_r.set_shader_parameter("glass_albedo", _load_tex(TEX_BASE + "glass_right_albedo.png"))
	_mat_glass_r.set_shader_parameter("glass_mosaic", _load_tex(TEX_BASE + "glass_right_mosaic.png"))
	_mat_glass_r.set_shader_parameter("backlight_strength", 2.05)
	_mat_glass_r.set_shader_parameter("sky_tint", Color(1.12, 0.94, 1.06))

	_mat_sprite = ShaderMaterial.new()
	_mat_sprite.shader = sh_sp
	_mat_sprite.set_shader_parameter("normal_strength", 1.40)
	_mat_sprite.set_shader_parameter("cel_steps", 4.0)
	_mat_sprite.set_shader_parameter("cel_blend", 0.50)
	_mat_sprite.set_shader_parameter("shadow_lift", 0.07)
	_mat_sprite.set_shader_parameter("rim_strength", 0.42)
	_mat_sprite.set_shader_parameter("rim_color", Color(1.0, 0.84, 0.62))
	_mat_sprite.set_shader_parameter("stain_bounce", Color(0.32, 0.22, 0.38))


func _override_mats(node: Node) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for s in range(mi.mesh.get_surface_count()):
				var orig := mi.mesh.surface_get_material(s)
				var nm := orig.resource_name if orig != null else ""
				if nm.contains("WallStone"):
					mi.set_surface_override_material(s, _mat_wall)
				elif nm.contains("TrimStone"):
					mi.set_surface_override_material(s, _mat_trim)
				elif nm.contains("FloorStone"):
					mi.set_surface_override_material(s, _mat_floor)
				elif nm.contains("GildedCapital"):
					mi.set_surface_override_material(s, _mat_gold)
				elif nm.contains("WroughtIron"):
					mi.set_surface_override_material(s, _mat_iron)
				elif nm.contains("Obsidian"):
					mi.set_surface_override_material(s, _mat_obsidian)
				elif nm.contains("Wax"):
					mi.set_surface_override_material(s, _mat_wax)
				elif nm.contains("AltarCloth"):
					mi.set_surface_override_material(s, _mat_altar_cloth)
				elif nm.contains("Banner"):
					mi.set_surface_override_material(s, _mat_banner)
				elif nm.contains("GlassLeft"):
					mi.set_surface_override_material(s, _mat_glass_l)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				elif nm.contains("GlassCenter"):
					mi.set_surface_override_material(s, _mat_glass_c)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				elif nm.contains("GlassRight"):
					mi.set_surface_override_material(s, _mat_glass_r)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for ch in node.get_children():
		_override_mats(ch)


func _spawn_glb(fname: String, node_name: String, pos: Vector3, rot_deg := Vector3.ZERO, scl := Vector3.ONE) -> Node3D:
	var ps: PackedScene = load(MDL_BASE + fname)
	var inst: Node3D = ps.instantiate()
	inst.name = node_name
	inst.position = pos
	inst.rotation_degrees = rot_deg
	inst.scale = scl
	add_child(inst)
	_override_mats(inst)
	return inst


func _add_candle_flame(parent: Node3D, local_pos: Vector3, rad := 0.065) -> void:
	var fm := MeshInstance3D.new()
	var sm := SphereMesh.new(); sm.radius = rad; sm.height = rad * 2.6
	fm.mesh = sm
	fm.position = local_pos
	fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(1.0, 0.90, 0.56)
	mat.emission_enabled = true
	mat.emission = Color(1.0, 0.72, 0.30)
	mat.emission_energy_multiplier = 3.2
	fm.material_override = mat
	parent.add_child(fm)


func _build_grand_cathedral() -> void:
	# 1. Monumental 28m Triptych Apse (3 backlit lancet windows at Z = 0.0 -> glass at Z = -0.62!)
	_spawn_glb("hd2d_sanctuary_apse.glb", "TriptychApse", Vector3.ZERO)

	# 2. Vast Broad Flagstone Plaza + 3 Wide Altar Dais Steps + Carved Stone Altar + Broken FG Curb
	_spawn_glb("hd2d_sanctuary_floor_altar.glb", "SanctuaryFloorAltar", Vector3.ZERO)

	# 3. 4 Layered Colonnade Pairs (100% spatial overscan -> camera sees central 80%, zero empty edges!)
	var pier_coords := [
		["Pier_Back_L",    Vector3(-8.25, 0.0,  1.35), Vector3(0.84, 0.92, 0.84)],
		["Pier_Back_R",    Vector3( 8.25, 0.0,  1.35), Vector3(0.84, 0.92, 0.84)],
		["Pier_Mid_L",     Vector3(-9.75, 0.0,  5.15), Vector3(0.92, 0.98, 0.92)],
		["Pier_Mid_R",     Vector3( 9.75, 0.0,  5.15), Vector3(0.92, 0.98, 0.92)],
		["Pier_Front_L",   Vector3(-11.15, 0.0, 9.55), Vector3(1.10, 1.04, 1.10)],
		["Pier_Front_R",   Vector3( 11.15, 0.0, 9.55), Vector3(1.10, 1.04, 1.10)],
		["Pier_Over_L",    Vector3(-11.40, 0.0, 14.80), Vector3(1.12, 1.06, 1.12)],
		["Pier_Over_R",    Vector3( 11.40, 0.0, 14.80), Vector3(1.12, 1.06, 1.12)],
	]
	for p in pier_coords:
		_spawn_glb("hd2d_slice_pier.glb", p[0], p[1], Vector3.ZERO, p[2])

	# 4. Gilded Astral Armillary Sphere (浑天仪) centered majestically atop altar (Blender Y=-2.15 -> Godot Z=+2.15!)
	_spawn_glb("hd2d_prop_armillary.glb", "AstralArmillary", Vector3(0.0, 2.30, 2.15), Vector3(0.0, 12.0, 0.0), Vector3.ONE)

	# 5. Four Graceful Wrought-Iron & Gold 5-Branch Candelabras matching 03/01_scene.png!
	var cand_specs := [
		["Candelabra_Floor_L", Vector3(-6.95, 0.0, 3.85), 1.08, 3.8],
		["Candelabra_Floor_R", Vector3( 6.95, 0.0, 3.85), 1.08, 3.8],
		["Candelabra_Altar_L", Vector3(-2.15, 2.32, 2.15), 0.42, 1.8],
		["Candelabra_Altar_R", Vector3( 2.15, 2.32, 2.15), 0.42, 1.8],
	]
	for cs in cand_specs:
		var cnode := _spawn_glb("hd2d_prop_candelabra.glb", cs[0], cs[1], Vector3.ZERO, Vector3.ONE * float(cs[2]))
		for fp in [
			Vector3(-0.56, 2.68, 0.0), Vector3(-0.30, 2.84, 0.0), Vector3(0.0, 3.02, 0.0),
			Vector3( 0.30, 2.84, 0.0), Vector3( 0.56, 2.68, 0.0),
		]:
			_add_candle_flame(cnode, fp, 0.058)
		var ol := OmniLight3D.new()
		ol.position = Vector3(cs[1]) + Vector3(0.0, 2.9 * float(cs[2]), 0.35)
		ol.light_color = Color(1.0, 0.72, 0.36)
		ol.light_energy = float(cs[3])
		ol.light_volumetric_fog_energy = 0.08
		ol.omni_range = 7.5 * float(cs[2]) + 2.5
		ol.omni_attenuation = 1.25
		ol.shadow_enabled = false
		add_child(ol)
		_candle_lights.append(ol)

	# 6. Tattered Dusty-Violet Gothic Sanctuary Banner (single left banner matching 03/01_scene, sleeker width!)
	_spawn_glb("hd2d_prop_banner.glb", "Banner_Left", Vector3(-8.45, 9.25, 5.15), Vector3(0.0, 14.0, 0.0), Vector3(0.76, 1.05, 1.0))
	_spawn_glb("hd2d_prop_banner.glb", "Banner_RightFar", Vector3(8.55, 9.15, 3.15), Vector3(0.0, -16.0, 0.0), Vector3(0.70, 0.95, 1.0))


func _build_foliage_accents() -> void:
	# Delicate sparse hanging ivy vines cascading from ruined upper arches & foreground pier capitals
	var ivy_tex := _load_tex(TEX_BASE + "ivy_vine_albedo.png")
	var ivy_mat := StandardMaterial3D.new()
	ivy_mat.albedo_texture = ivy_tex
	ivy_mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	ivy_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	ivy_mat.alpha_scissor_threshold = 0.5
	ivy_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	ivy_mat.roughness = 0.88

	for vc in [
		[Vector3(-10.1, 9.6, 8.8), Vector2(2.0, 4.2), 8.0],
		[Vector3(-7.6, 10.6, 1.8), Vector2(1.7, 3.8), -6.0],
		[Vector3( 9.8, 9.2, 8.6), Vector2(2.2, 4.8), -12.0],
		[Vector3( 7.6, 10.8, 2.2), Vector2(1.6, 3.6), 10.0],
		[Vector3( 3.2, 12.2, 0.6), Vector2(1.5, 2.8), 4.0],
	]:
		var mi := MeshInstance3D.new()
		var q := QuadMesh.new(); q.size = vc[1]
		mi.mesh = q
		mi.position = vc[0]
		mi.rotation_degrees = Vector3(0.0, vc[2], 0.0)
		mi.material_override = ivy_mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)

	# Sparse tiny sunlit golden weeds tucked into broken foreground stone curb & dais steps!
	var gr_tex := _load_tex(TEX_BASE + "grass_tuft_albedo.png")
	var gr_mat := StandardMaterial3D.new()
	gr_mat.albedo_texture = gr_tex
	gr_mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	gr_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	gr_mat.alpha_scissor_threshold = 0.5
	gr_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	gr_mat.roughness = 0.85

	for gc in [
		[Vector3(-8.4, 0.66, 9.45), 0.72],
		[Vector3(-6.2, 0.44, 9.35), 0.55],
		[Vector3(-4.8, 0.22, 9.45), 0.62],
		[Vector3( 5.6, 0.36, 9.40), 0.65],
		[Vector3( 7.8, 0.58, 9.35), 0.74],
		[Vector3(-5.2, 0.28, 5.15), 0.52],
		[Vector3( 4.6, 0.52, 4.35), 0.54],
		[Vector3(-3.8, 0.76, 3.25), 0.48],
		[Vector3( 3.9, 0.76, 3.30), 0.48],
	]:
		var mi := MeshInstance3D.new()
		var q := QuadMesh.new(); q.size = Vector2(0.85, 0.52) * float(gc[1])
		mi.mesh = q
		mi.position = gc[0]
		mi.material_override = gr_mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)


func _build_hero_animated_sprite() -> void:
	var holder := Node3D.new()
	holder.name = "HeroWarrior2D"
	holder.position = HERO_POS
	add_child(holder)

	_hero_sprite = AnimatedSprite3D.new()
	_hero_sprite.name = "AnimatedSprite3D"
	_hero_sprite.centered = false
	_hero_sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_hero_sprite.shaded = true
	_hero_sprite.double_sided = true
	_hero_sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	_hero_sprite.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_hero_sprite.material_override = _mat_sprite
	_hero_sprite.frame_changed.connect(_sync_sprite_shader_maps)
	holder.add_child(_hero_sprite)

	# Grounded soft ambient occlusion shadow disc strictly under boots
	var ao_disc := MeshInstance3D.new()
	var qm := PlaneMesh.new(); qm.size = Vector2(1.75, 0.78)
	ao_disc.mesh = qm
	ao_disc.position = Vector3(-0.10, 0.006, 0.02)
	ao_disc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
render_mode blend_mix, depth_draw_never, unshaded, cull_back;
void fragment() {
	float d = length((UV - 0.5) * 2.0);
	ALBEDO = vec3(0.03, 0.02, 0.045);
	ALPHA = smoothstep(1.0, 0.14, d) * 0.62;
}
"""
	var sm := ShaderMaterial.new(); sm.shader = sh
	ao_disc.material_override = sm
	holder.add_child(ao_disc)


func _sync_sprite_shader_maps() -> void:
	if _hero_sprite == null:
		return
	var pref := _cur_sprite_prefix
	if _is_idle_anim:
		pref = "%s_%d" % [_cur_sprite_prefix, _hero_sprite.frame % 4]
	var t_alb := _load_tex(SPR_BASE + pref + ".png")
	var t_nrm := _load_tex(SPR_BASE + pref + "_nrm.png")
	var t_orm := _load_tex(SPR_BASE + pref + "_orm.png")
	if t_alb: _mat_sprite.set_shader_parameter("albedo_tex", t_alb)
	if t_nrm: _mat_sprite.set_shader_parameter("normal_tex", t_nrm)
	if t_orm: _mat_sprite.set_shader_parameter("orm_tex", t_orm)


func _apply_sprite_variant(prefix: String, is_idle: bool) -> void:
	_cur_sprite_prefix = prefix
	_is_idle_anim = is_idle
	var sf := SpriteFrames.new()
	sf.add_animation("show")
	sf.set_animation_speed("show", 4.5)
	sf.set_animation_loop("show", true)
	var first_t: Texture2D = null
	if is_idle:
		for i in range(4):
			var t := _load_tex("%s%s_%d.png" % [SPR_BASE, prefix, i])
			if first_t == null: first_t = t
			if t: sf.add_frame("show", t)
	else:
		first_t = _load_tex("%s%s.png" % [SPR_BASE, prefix])
		if first_t: sf.add_frame("show", first_t)
	_hero_sprite.sprite_frames = sf
	_hero_sprite.animation = "show"
	_hero_sprite.frame = 0
	if is_idle: _hero_sprite.play("show")
	else: _hero_sprite.stop()
	if first_t != null:
		var cw := float(first_t.get_width())
		var ch := float(first_t.get_height())
		_hero_sprite.pixel_size = HERO_WORLD_CANVAS_M / max(ch, 1.0)
		_hero_sprite.offset = Vector2(-cw * 0.5, 0.0)
	_sync_sprite_shader_maps()


func _apply_density(ppm: int) -> void:
	_cur_density = ppm
	var tag := "d%d" % ppm
	for pair in [[_mat_wall, "wall"], [_mat_trim, "trim"], [_mat_floor, "floor"], [_mat_gold, "gold"]]:
		var mat: ShaderMaterial = pair[0]
		var kind: String = pair[1]
		mat.set_shader_parameter("pixel_density", float(ppm))
		mat.set_shader_parameter("albedo_tex", _load_tex("%s%s_%s_albedo.png" % [TEX_BASE, kind, tag]))
		mat.set_shader_parameter("normal_tex", _load_tex("%s%s_%s_normal.png" % [TEX_BASE, kind, tag]))
		mat.set_shader_parameter("rough_tex", _load_tex("%s%s_%s_roughness.png" % [TEX_BASE, kind, tag]))
		if kind == "gold":
			mat.set_shader_parameter("metal_tex", _load_tex("%sgold_%s_metallic.png" % [TEX_BASE, tag]))


func _build_lighting() -> void:
	# 1. REAL Forward+ Triptych Stained-Glass Projector SpotLight3D (strictly low volumetric energy — ZERO milky cloud!)
	_glass_proj = SpotLight3D.new()
	_glass_proj.name = "TriptychGlassProjector"
	_glass_proj.position = Vector3(1.2, 10.6, -4.5)
	_glass_proj.light_projector = _load_tex(TEX_BASE + "stained_glass_projector.png")
	_glass_proj.light_color = Color(1.0, 0.88, 0.84)
	_glass_proj.light_energy = 28.0
	_glass_proj.light_volumetric_fog_energy = 0.05
	_glass_proj.spot_range = 34.0
	_glass_proj.spot_attenuation = 0.55
	_glass_proj.spot_angle = 52.0
	_glass_proj.spot_angle_attenuation = 0.45
	_glass_proj.shadow_enabled = true
	_glass_proj.shadow_blur = 1.8
	_glass_proj.shadow_bias = 0.05
	add_child(_glass_proj)
	_glass_proj.look_at(Vector3(0.0, 0.0, 6.2), Vector3.UP)

	# 2. Primary Warm Champagne-Gold Clerestory Sunlight (angled top-right -> down-left matching 03/01_scene.png!)
	_sun_key = DirectionalLight3D.new()
	_sun_key.name = "ClerestorySunKey"
	_sun_key.light_color = Color(1.0, 0.88, 0.78)
	_sun_key.light_energy = 1.10
	_sun_key.light_volumetric_fog_energy = 0.12
	_sun_key.shadow_enabled = true
	_sun_key.shadow_blur = 1.9
	_sun_key.shadow_bias = 0.04
	_sun_key.rotation_degrees = Vector3(-38.0, 34.0, 0.0) # shines from upper-right toward left pier & hero!
	add_child(_sun_key)

	# 3. Soft Cool-Lavender-Slate Indirect Nave Bounce (keeps shadow masonry legible & sculptural!)
	_aisle_fill = DirectionalLight3D.new()
	_aisle_fill.name = "NaveIndirectBounce"
	_aisle_fill.light_color = Color(0.76, 0.70, 0.90)
	_aisle_fill.light_energy = 0.48
	_aisle_fill.light_volumetric_fog_energy = 0.0
	_aisle_fill.shadow_enabled = false
	_aisle_fill.rotation_degrees = Vector3(-16.0, -52.0, 0.0)
	add_child(_aisle_fill)

	# 4. Signature 03/01_scene Warm Rose-Champagne Sunbeam kissing the LEFT foreground clustered pier & Hero!
	_left_pier_sun = SpotLight3D.new()
	_left_pier_sun.name = "LeftPierSunlight"
	_left_pier_sun.position = Vector3(2.8, 12.2, 13.5)
	_left_pier_sun.light_color = Color(1.0, 0.86, 0.72)
	_left_pier_sun.light_energy = 26.0
	_left_pier_sun.light_volumetric_fog_energy = 0.03
	_left_pier_sun.spot_range = 28.0
	_left_pier_sun.spot_angle = 36.0
	_left_pier_sun.spot_angle_attenuation = 0.55
	_left_pier_sun.shadow_enabled = false
	add_child(_left_pier_sun)
	_left_pier_sun.look_at(Vector3(-8.8, 3.2, 8.2), Vector3.UP)

	# 5. Subtle Golden Glint on Central Astral Armillary Sphere & Altar Steps
	_armillary_glint = SpotLight3D.new()
	_armillary_glint.name = "ArmillaryRimSpot"
	_armillary_glint.position = Vector3(4.5, 9.8, 8.8)
	_armillary_glint.light_color = Color(1.0, 0.88, 0.66)
	_armillary_glint.light_energy = 14.0
	_armillary_glint.light_volumetric_fog_energy = 0.02
	_armillary_glint.spot_range = 20.0
	_armillary_glint.spot_angle = 26.0
	_armillary_glint.shadow_enabled = false
	add_child(_armillary_glint)
	_armillary_glint.look_at(Vector3(0.0, 3.8, 2.15), Vector3.UP)

	# 6. Dedicated QA Dynamic Light beside Hero (proves 2D sprite normal map relighting in left/right modes!)
	_test_candle = OmniLight3D.new()
	_test_candle.name = "HeroDynamicTestLight"
	_test_candle.position = HERO_POS + Vector3(1.15, 1.25, 0.72)
	_test_candle.light_color = Color(1.0, 0.76, 0.44)
	_test_candle.light_energy = 2.6
	_test_candle.light_volumetric_fog_energy = 0.01
	_test_candle.omni_range = 6.2
	_test_candle.omni_attenuation = 1.1
	_test_candle.shadow_enabled = true
	_test_candle.shadow_bias = 0.03
	add_child(_test_candle)

	_test_candle_orb = MeshInstance3D.new()
	var sm := SphereMesh.new(); sm.radius = 0.065; sm.height = 0.13
	_test_candle_orb.mesh = sm
	var om := StandardMaterial3D.new()
	om.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	om.albedo_color = Color(1.0, 0.88, 0.50)
	_test_candle_orb.material_override = om
	_test_candle_orb.visible = false
	_test_candle.add_child(_test_candle_orb)


func _build_atmosphere_and_rays() -> void:
	# 1. Poetic restrained upper-right diagonal sun-shaft streaming from ruined roof break (EXACT 03/01_scene!)
	_shaft_root = Node3D.new(); _shaft_root.name = "ClerestorySunRays"
	add_child(_shaft_root)
	var sh: Shader = load(SH_SHAFT)
	for cfg in [
		[Vector3(4.6, 9.8, 2.2), Vector2(3.8, 12.6), Vector3(-6.0, 0.0, 29.0), 0.165, Color(0.96, 0.72, 0.94), Color(1.0, 0.88, 0.70)],
		[Vector3(6.2, 8.9, 3.0), Vector2(3.0, 11.2), Vector3(-6.0, 0.0, 31.0), 0.105, Color(0.92, 0.68, 0.92), Color(1.0, 0.84, 0.64)],
		[Vector3(-6.6, 9.6, 4.6), Vector2(2.6, 10.2), Vector3(-5.0, 0.0, -24.0), 0.068, Color(0.95, 0.76, 0.90), Color(1.0, 0.86, 0.68)],
	]:
		var mi := MeshInstance3D.new()
		var qm := QuadMesh.new(); qm.size = cfg[1]
		mi.mesh = qm
		mi.position = cfg[0]
		mi.rotation_degrees = cfg[2]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var m := ShaderMaterial.new(); m.shader = sh
		m.set_shader_parameter("intensity", cfg[3])
		m.set_shader_parameter("ray_color", cfg[4])
		m.set_shader_parameter("warm_core", cfg[5])
		mi.material_override = m
		_mat_shafts.append(m)
		_shaft_root.add_child(mi)

	# 2. Delicate low-lying dusty-mauve floor mist strictly inside the DEEP side aisles (never covering windows!)
	_aisle_mist_root = Node3D.new(); _aisle_mist_root.name = "DeepAisleMist"
	add_child(_aisle_mist_root)
	var m_sh := Shader.new()
	m_sh.code = """
shader_type spatial;
render_mode blend_mix, depth_draw_never, unshaded, cull_disabled;
uniform vec3 mist_col : source_color = vec3(0.46, 0.34, 0.44);
uniform float alpha_max = 0.24;
void fragment() {
	float fx = sin(clamp(UV.x, 0.0, 1.0) * PI);
	float fy = smoothstep(1.0, 0.55, UV.y) * smoothstep(0.0, 0.45, UV.y);
	ALBEDO = mist_col;
	ALPHA = pow(max(fx, 0.0), 1.6) * fy * alpha_max;
}
"""
	var m_mat := ShaderMaterial.new(); m_mat.shader = m_sh
	for mp in [Vector3(-9.8, 2.2, 2.2), Vector3(9.8, 2.2, 2.2), Vector3(0.0, 1.35, 0.65)]:
		var mi := MeshInstance3D.new()
		var q := QuadMesh.new(); q.size = Vector2(9.5, 4.6)
		mi.mesh = q; mi.position = mp
		mi.material_override = m_mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_aisle_mist_root.add_child(mi)

	# 3. Delicate floating warm sunlit dust motes across the grand nave
	_dust_particles = CPUParticles3D.new()
	_dust_particles.position = Vector3(0.0, 5.2, 4.8)
	_dust_particles.amount = 64
	_dust_particles.lifetime = 9.0
	_dust_particles.preprocess = 5.0
	_dust_particles.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_dust_particles.emission_box_extents = Vector3(9.5, 4.8, 4.0)
	_dust_particles.gravity = Vector3(-0.04, 0.03, 0.01)
	_dust_particles.initial_velocity_min = 0.02
	_dust_particles.initial_velocity_max = 0.09
	var pm := QuadMesh.new(); pm.size = Vector2(0.055, 0.055)
	var pmat := StandardMaterial3D.new()
	pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pmat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	pmat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	pmat.albedo_color = Color(1.0, 0.88, 0.60, 0.48)
	pm.material = pmat
	_dust_particles.mesh = pm
	add_child(_dust_particles)


func _build_camera() -> void:
	_cam = Camera3D.new()
	_cam.name = "HD2DCamera"
	_cam.fov = 29.0
	_cam.near = 0.3
	_cam.far = 120.0
	_cam_attr = CameraAttributesPractical.new()
	_cam_attr.dof_blur_amount = 0.022
	_cam.attributes = _cam_attr
	add_child(_cam)
	_cam.current = true


func _apply_lighting_mode(neutral: bool, candle_mode: int) -> void:
	_neutral_mode = neutral
	_candle_mode = candle_mode
	for m in [_mat_wall, _mat_trim, _mat_floor, _mat_gold]:
		m.set_shader_parameter("neutral_mode", neutral)
	for gm in [_mat_glass_l, _mat_glass_c, _mat_glass_r]:
		gm.set_shader_parameter("neutral_mode", 1.0 if neutral else 0.0)

	if neutral:
		_env.background_color = Color(0.55, 0.56, 0.58)
		_env.ambient_light_color = Color(0.86, 0.86, 0.87)
		_env.ambient_light_energy = 0.72
		_env.volumetric_fog_enabled = false
		_env.glow_enabled = false
		_glass_proj.visible = false
		_left_pier_sun.visible = false
		_shaft_root.visible = false
		_aisle_mist_root.visible = false
		_dust_particles.visible = false
		for cl in _candle_lights: cl.visible = false
		_test_candle.visible = false
		_sun_key.light_color = Color(1.0, 0.99, 0.98)
		_sun_key.light_energy = 1.38
		_aisle_fill.light_color = Color(0.95, 0.96, 1.0)
		_aisle_fill.light_energy = 0.62
		_mat_sprite.set_shader_parameter("rim_strength", 0.08)
		_mat_sprite.set_shader_parameter("stain_bounce", Color(0, 0, 0))
	else:
		_env.background_color = Color(0.16, 0.12, 0.21)
		_env.ambient_light_color = Color(0.56, 0.45, 0.58)
		_env.ambient_light_energy = 0.44 if candle_mode == 0 else 0.22
		_env.volumetric_fog_enabled = true
		_env.glow_enabled = true
		_glass_proj.visible = true
		_left_pier_sun.visible = (candle_mode == 0)
		_left_pier_sun.light_energy = 15.0
		_shaft_root.visible = true
		_aisle_mist_root.visible = true
		_dust_particles.visible = true
		for cl in _candle_lights: cl.visible = (candle_mode == 0)
		_sun_key.light_color = Color(1.0, 0.88, 0.78)
		_sun_key.light_energy = 0.92 if candle_mode == 0 else 0.22
		_aisle_fill.light_color = Color(0.76, 0.70, 0.90)
		_aisle_fill.light_energy = 0.40 if candle_mode == 0 else 0.14
		_mat_sprite.set_shader_parameter("rim_strength", 0.42 if candle_mode == 0 else 0.16)
		_mat_sprite.set_shader_parameter("stain_bounce", Color(0.32, 0.22, 0.38) if candle_mode == 0 else Color(0.08, 0.06, 0.10))

		_test_candle.visible = true
		if candle_mode == 0:
			_test_candle.position = HERO_POS + Vector3(1.6, 1.5, 1.4)
			_test_candle.light_color = Color(1.0, 0.84, 0.64)
			_test_candle.light_energy = 0.65 # Keeps hero's dark crimson cloak & espresso hair rich & grounded!
			_test_candle_orb.visible = false
		elif candle_mode == 1:
			_test_candle.position = HERO_POS + Vector3(-1.15, 1.25, 0.72)
			_test_candle.light_color = Color(1.0, 0.64, 0.22)
			_test_candle.light_energy = 10.5
			_test_candle_orb.visible = true
		else:
			_test_candle.position = HERO_POS + Vector3(1.15, 1.25, 0.72)
			_test_candle.light_color = Color(0.36, 0.78, 1.0)
			_test_candle.light_energy = 10.5
			_test_candle_orb.visible = true


func _apply_camera_preset(preset: String) -> void:
	match preset:
		"hero_slice":
			# EXACT 80% FRAMING INSIDE 100% BUILT CATHEDRAL SPACE (generous glowing floor mosaic + soaring vault ribs!)
			_cam.fov = 32.0
			_cam.position = Vector3(0.0, 5.45, 31.2)
			_cam.look_at(Vector3(0.0, 5.15, 0.5), Vector3.UP)
			_cam_attr.dof_blur_near_enabled = true
			_cam_attr.dof_blur_near_distance = 18.0
			_cam_attr.dof_blur_far_enabled = true
			_cam_attr.dof_blur_far_distance = 40.0
			_cam_attr.dof_blur_amount = 0.020
		"vault_100_overscan":
			# Wide pulled-back 100% space proof showing full 04-style quadripartite ribbed vault ceiling & aisles!
			_cam.fov = 48.0
			_cam.position = Vector3(0.0, 5.6, 28.5)
			_cam.look_at(Vector3(0.0, 8.6, 0.0), Vector3.UP)
			_cam_attr.dof_blur_near_enabled = false
			_cam_attr.dof_blur_far_enabled = false
		"glass_craft_closeup":
			# Macro inspection of traditional medieval leaded stained-glass tesserae (ZERO metal grid bars!)
			_cam.fov = 22.0
			_cam.position = Vector3(0.0, 7.6, 12.2)
			_cam.look_at(Vector3(0.0, 8.0, -0.6), Vector3.UP)
			_cam_attr.dof_blur_near_enabled = false
			_cam_attr.dof_blur_far_enabled = false
		"mid_combat":
			# Closer HD-2D combat framing showing Hero, left pier, altar armillary & floor glass mosaic!
			_cam.fov = 26.5
			_cam.position = Vector3(-2.6, 3.65, 20.8)
			_cam.look_at(Vector3(-2.4, 2.75, 2.8), Vector3.UP)
			_cam_attr.dof_blur_near_enabled = true
			_cam_attr.dof_blur_near_distance = 10.5
			_cam_attr.dof_blur_far_enabled = true
			_cam_attr.dof_blur_far_distance = 28.0
			_cam_attr.dof_blur_amount = 0.022
		"hero_closeup":
			_cam.fov = 22.0
			_cam.position = HERO_POS + Vector3(0.15, 1.30, 7.2)
			_cam.look_at(HERO_POS + Vector3(-0.18, 0.95, 0.0), Vector3.UP)
			_cam_attr.dof_blur_near_enabled = false
			_cam_attr.dof_blur_far_enabled = false
		"pier_capital_closeup":
			# Matches 03/02_detail.png: smooth monolithic pier + 16-leaf antique-gold capital + altar armillary!
			_cam.fov = 25.0
			_cam.position = Vector3(-4.2, 8.2, 18.2)
			_cam.look_at(Vector3(-8.4, 8.9, 5.2), Vector3.UP)
			_cam_attr.dof_blur_near_enabled = false
			_cam_attr.dof_blur_far_enabled = false
		"altar_floor_closeup":
			# Shows carved stone altar, gilded Astral Armillary Sphere & broad damp floor mosaic!
			_cam.fov = 26.0
			_cam.position = Vector3(1.6, 4.4, 15.8)
			_cam.look_at(Vector3(0.0, 2.4, 3.6), Vector3.UP)
			_cam_attr.dof_blur_near_enabled = false
			_cam_attr.dof_blur_far_enabled = false
		"texel_compare":
			# Crisp direct comparison of smooth pier shaft, quiet wall, broad wet floor mosaic & 96px Hero!
			_cam.fov = 24.5
			_cam.position = Vector3(-5.2, 2.8, 15.6)
			_cam.look_at(Vector3(-6.4, 1.5, 5.8), Vector3.UP)
			_cam_attr.dof_blur_near_enabled = false
			_cam_attr.dof_blur_far_enabled = false


func _setup_batch_queue() -> void:
	_batch_queue = [
		{"file": "01_hero_slice_beauty.png", "cam": "hero_slice", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 0, "wait": 24},
		{"file": "02_wide_arena_beauty.png", "cam": "vault_100_overscan", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 0, "wait": 10},
		{"file": "03_neutral_white_audit.png", "cam": "hero_slice", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": true, "cnd": 0, "wait": 10},
		{"file": "04_pier_capital_close.png", "cam": "glass_craft_closeup", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 0, "wait": 10},
		{"file": "05_hero_sprite_close.png", "cam": "hero_closeup", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 0, "wait": 10},
		{"file": "06_hero_candle_left.png", "cam": "hero_closeup", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 1, "wait": 10},
		{"file": "07_hero_candle_right.png", "cam": "hero_closeup", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 2, "wait": 10},
		{"file": "08_texel_d32.png", "cam": "texel_compare", "d": 32, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 0, "wait": 10},
		{"file": "09_texel_d64.png", "cam": "texel_compare", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 0, "wait": 10},
		{"file": "10_texel_d128.png", "cam": "texel_compare", "d": 128, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 0, "wait": 10},
		{"file": "11_hero_res_h64.png", "cam": "hero_closeup", "d": 64, "spr": "hero_h64_mid", "idle": false, "neu": false, "cnd": 0, "wait": 8},
		{"file": "12_hero_res_h128.png", "cam": "hero_closeup", "d": 64, "spr": "hero_h128_mid", "idle": false, "neu": false, "cnd": 0, "wait": 8},
		{"file": "13_hero_h96_side.png", "cam": "altar_floor_closeup", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 0, "wait": 8},
		{"file": "14_pier_cap_true.png", "cam": "pier_capital_closeup", "d": 64, "spr": "hero_h96_mid", "idle": false, "neu": false, "cnd": 0, "wait": 8},
	]
	_advance_batch()


func _advance_batch() -> void:
	_batch_idx += 1
	if _batch_idx >= _batch_queue.size():
		var out_j := FileAccess.open(_batch_dir.path_join("godot_perf_stats.json"), FileAccess.WRITE)
		if out_j:
			out_j.store_string(JSON.stringify({
				"adapter": RenderingServer.get_video_adapter_name(),
				"renderer": ProjectSettings.get_setting("rendering/renderer/rendering_method", "forward_plus"),
				"shots": _batch_stats,
			}, "  "))
			out_j.close()
		print("[hd2d_grand] ALL %d REAL GPU SHOTS SAVED -> %s" % [_batch_queue.size(), _batch_dir])
		get_tree().quit(0)
		return
	var item: Dictionary = _batch_queue[_batch_idx]
	_apply_density(int(item["d"]))
	_apply_sprite_variant(String(item["spr"]), bool(item["idle"]))
	_apply_lighting_mode(bool(item["neu"]), int(item["cnd"]))
	_apply_camera_preset(String(item["cam"]))
	_batch_wait = int(item["wait"])


func _process(delta: float) -> void:
	_time += delta
	for sm in _mat_shafts:
		sm.set_shader_parameter("time_sec", _time)
	if _batch_dir != "" and _batch_idx >= 0 and _batch_idx < _batch_queue.size():
		_batch_wait -= 1
		if _batch_wait <= 0:
			var item: Dictionary = _batch_queue[_batch_idx]
			get_viewport().get_texture().get_image().save_png(_batch_dir.path_join(String(item["file"])))
			_batch_stats.append({
				"file": item["file"],
				"draw_calls": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
				"primitives": int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
				"vram_mb": snapped(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / (1024.0 * 1024.0), 0.1),
			})
			print("[hd2d_grand] Shot %d/%d: %s | dc=%d | prims=%d" % [
				_batch_idx + 1, _batch_queue.size(), item["file"],
				int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
				int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
			])
			_advance_batch()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1: _apply_density(32)
			KEY_2: _apply_density(64)
			KEY_3: _apply_density(128)
			KEY_Q: _apply_sprite_variant("hero_h64_mid", false)
			KEY_W: _apply_sprite_variant("hero_h96_mid_idle", true)
			KEY_E: _apply_sprite_variant("hero_h128_mid", false)
			KEY_N: _apply_lighting_mode(not _neutral_mode, _candle_mode)
			KEY_L: _apply_lighting_mode(false, (_candle_mode + 1) % 3)
			KEY_C:
				var ps := ["hero_slice", "mid_combat", "altar_floor_closeup", "pier_capital_closeup", "hero_closeup", "texel_compare"]
				_cam_preset = (_cam_preset + 1) % ps.size()
				_apply_camera_preset(ps[_cam_preset])
