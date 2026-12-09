extends Node3D
## Cathedral HD-2D V9 Art Direction Vertical Slice & Gate M1 Procedural Moss Lab.
## Isolated experimental scene — NEVER modifies formal test_chamber.tscn or V7.1/V8 baselines.
##
## Features:
##   - Loads sculpted Blender 4.5.10 LTS GLB (`res://assets/models/cathedral_v9/cathedral_v9_vertical_slice.glb`)
##   - Exact CAM_B_V7_1_FINAL framing: pos=(0, 4.35, 30.2), tgt=(0, 5.65, -3.5), fov=40 deg
##   - All 4 mandatory Gate V9-S Rendering Modes:
##       Mode A (Pure Albedo), Mode B (Neutral Lighting), Mode C (Artistic HD-2D), Mode D (Final Atmosphere)
##   - Genuine 3D Forward+ localized lantern, chandelier, brazier, altar, and clerestory sun lighting
##   - Immutable 128px Knight scale/silhouette benchmark on Z=8.40m (2.24m tall, NEAREST unblurred)
##   - Switchable material palettes (Dir A Sacred / Dir B Decayed / Dir C Occult), densities (native/24/32/48),
##     and samplers (NEAREST_MIPMAP_ANISO / NEAREST_MIPMAP / NEAREST)
##   - Integrated Gate M1 Deterministic Moisture-Driven Moss System (None / Cand A / Cand B / Cand C)
##     with 3D GrowthSuitability Heatmap, 11-Tag Semantic Anchor Overlay, and JSON telemetry export.

const GLB_PATH := "res://assets/models/cathedral_v9/cathedral_v9_vertical_slice.glb"
const TEX_V9 := "res://assets/textures/cathedral_v9/"
const KNIGHT_IDLE_PATH := "res://assets/combat_benchmark_01/gate_a2/characters/knight_body_128px_1x.png"
const KNIGHT_COMBAT_PATH := "res://assets/combat_benchmark_01/gate_a3/characters/knight_combat_body_128px_1x.png"

const SH_NMA := "res://shaders/cathedral_v9/v9_surface_hd2d.gdshader"
const SH_NM := "res://shaders/cathedral_v9/v9_surface_nm.gdshader"
const SH_NEAREST := "res://shaders/cathedral_v9/v9_surface_nearest.gdshader"
const SH_GLASS := "res://shaders/cathedral_v9/v9_stained_glass.gdshader"
const SH_SUNBEAM := "res://shaders/cathedral_v9/v9_sunbeam.gdshader"

# Exact CAM_B_V7_1_FINAL camera coordinate specification (immutable comparison lock)
const CAM_PRESETS := {
	"camb": {
		"pos": Vector3(0.0, 4.35, 30.2),
		"tgt": Vector3(0.0, 5.65, -3.5),
		"fov": 40.0,
	},
	"close_pier": {
		"pos": Vector3(-5.8, 5.6, 15.6),
		"tgt": Vector3(-14.0, 6.2, 8.7),
		"fov": 38.0,
	},
	"close_altar": {
		"pos": Vector3(0.0, 3.6, 4.8),
		"tgt": Vector3(0.0, 3.2, -7.8),
		"fov": 36.0,
	},
	"close_floor_knight": {
		"pos": Vector3(-1.4, 2.25, 16.4),
		"tgt": Vector3(-1.4, 1.35, 8.4),
		"fov": 34.0,
	},
	"close_apse_moss": {
		"pos": Vector3(-8.4, 2.6, -4.6),
		"tgt": Vector3(-11.8, 2.2, -13.9),
		"fov": 38.0,
	},
	"close_plinth_moss": {
		"pos": Vector3(-8.2, 1.65, 13.4),
		"tgt": Vector3(-14.0, 1.05, 8.7),
		"fov": 34.0,
	},
	"high_overview": {
		"pos": Vector3(0.0, 14.5, 32.0),
		"tgt": Vector3(0.0, 2.2, -3.0),
		"fov": 48.0,
	},
}

var _cam: Camera3D = null
var _world_env: WorldEnvironment = null
var _arch_root: Node3D = null
var _lights_neutral: Node3D = null
var _lights_artistic: Node3D = null
var _beams_root: Node3D = null
var _knight_root: Node3D = null
var _moss_holder: Node3D = null
var _debug_holder: Node3D = null

var _surface_mats: Array[ShaderMaterial] = []
var _glass_mats: Array[ShaderMaterial] = []
var _slot_meshes: Dictionary = {}  # mat_name -> Array[MeshInstance3D]
var _tex_cache: Dictionary = {}
var _moss_gen: MossProceduralGenerator = null

var _cur_mode := "D"
var _cur_palette := "A"
var _cur_density := "native"
var _cur_sampler := "nma"
var _cur_moss_preset := "B"
var _cur_moss_debug := "none"
var _cur_cam := "camb"
var _show_knight := true
var _knight_combat_pose := false


func _ready() -> void:
	_moss_gen = MossProceduralGenerator.new()
	_setup_camera_and_env()
	_load_vertical_slice_glb()
	_setup_lights()
	_setup_sunbeams()
	_setup_knight_reference()

	_moss_holder = Node3D.new()
	_moss_holder.name = "MossHolder"
	add_child(_moss_holder)

	_debug_holder = Node3D.new()
	_debug_holder.name = "MossDebugHolder"
	add_child(_debug_holder)

	var args := OS.get_cmdline_user_args()
	var batch_v9_dir := ""
	var batch_m1_dir := ""
	var single_shot := ""

	for a in args:
		if a.begins_with("--v9-mode="):
			_cur_mode = a.split("=", true, 1)[1].to_upper()
		elif a.begins_with("--v9-palette="):
			_cur_palette = a.split("=", true, 1)[1].to_upper()
		elif a.begins_with("--v9-density="):
			_cur_density = a.split("=", true, 1)[1].to_lower()
		elif a.begins_with("--v9-sampler="):
			_cur_sampler = a.split("=", true, 1)[1].to_lower()
		elif a.begins_with("--moss-preset="):
			_cur_moss_preset = a.split("=", true, 1)[1].to_upper()
		elif a.begins_with("--moss-debug="):
			_cur_moss_debug = a.split("=", true, 1)[1].to_lower()
		elif a.begins_with("--cam="):
			_cur_cam = a.split("=", true, 1)[1].to_lower()
		elif a.begins_with("--v9-knight="):
			_show_knight = a.split("=", true, 1)[1] != "0"
		elif a.begins_with("--batch-capture-v9="):
			batch_v9_dir = a.split("=", true, 1)[1]
		elif a.begins_with("--batch-capture-m1="):
			batch_m1_dir = a.split("=", true, 1)[1]
		elif a.begins_with("--screenshot="):
			single_shot = a.split("=", true, 1)[1]

	_apply_materials()
	_apply_render_mode(_cur_mode)
	_apply_camera(_cur_cam)
	_apply_moss(_cur_moss_preset, _cur_moss_debug)
	_update_knight_visibility()

	if not batch_v9_dir.is_empty():
		call_deferred("_run_v9_capture_suite", batch_v9_dir)
	elif not batch_m1_dir.is_empty():
		call_deferred("_run_m1_capture_suite", batch_m1_dir)
	elif not single_shot.is_empty():
		call_deferred("_capture_single_and_quit", single_shot)


func _setup_camera_and_env() -> void:
	_cam = Camera3D.new()
	_cam.name = "V9_MainCamera"
	_cam.near = 0.2
	_cam.far = 140.0
	add_child(_cam)
	_cam.current = true

	_world_env = WorldEnvironment.new()
	_world_env.name = "V9_WorldEnvironment"
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.035, 0.038, 0.055)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.18, 0.21, 0.30)
	env.ambient_light_energy = 0.26
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.02
	env.tonemap_white = 4.2
	# Restrained thresholded glow ONLY active in Mode D (zero fog/bloom smear in Modes A/B/C!)
	env.glow_enabled = false
	env.glow_intensity = 0.32
	env.glow_bloom = 0.14
	env.glow_hdr_threshold = 1.15
	env.ssao_enabled = true
	env.ssao_radius = 1.25
	env.ssao_intensity = 1.35
	_world_env.environment = env
	add_child(_world_env)


func _load_vertical_slice_glb() -> void:
	_arch_root = Node3D.new()
	_arch_root.name = "V9_Architecture_Root"
	add_child(_arch_root)

	if not ResourceLoader.exists(GLB_PATH):
		return
	var packed := load(GLB_PATH) as PackedScene
	if packed == null:
		return
	var inst := packed.instantiate()
	_arch_root.add_child(inst)
	_index_mesh_slots(inst)


func _index_mesh_slots(node: Node) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for s in range(mi.mesh.get_surface_count()):
				var sm := mi.mesh.surface_get_material(s)
				var mname := sm.resource_name if sm != null else ""
				if mname.is_empty():
					mname = mi.name
				if not _slot_meshes.has(mname):
					_slot_meshes[mname] = []
				_slot_meshes[mname].append({"mi": mi, "surf": s})
	for ch in node.get_children():
		_index_mesh_slots(ch)


func _load_v9_tex(mat_id: String, density: String) -> Texture2D:
	var key := mat_id + "|" + density
	if _tex_cache.has(key):
		return _tex_cache[key]

	var suffix := "_native.png"
	if density in ["24", "32", "48"]:
		suffix = "_" + density + "pxm.png"
	var res_path := TEX_V9 + mat_id + suffix
	var abs_path := ProjectSettings.globalize_path(res_path)
	if not FileAccess.file_exists(abs_path):
		# Fallback safely to native if density variant absent
		abs_path = ProjectSettings.globalize_path(TEX_V9 + mat_id + "_native.png")
	if not FileAccess.file_exists(abs_path):
		# Temporary preview fallback ONLY while remaining V9-P accent masters await Codex quota:
		var preview_fallbacks := {
			"v9_altar_relief_cand_a_gothic_arcade_sun": TEX_V9 + "v9_altar_mensa_cand_a_honed_sacred_limestone_native.png",
			"v9_altar_relief_cand_b_eclipse_sanctuary": TEX_V9 + "v9_altar_mensa_cand_b_ivory_ash_slab_native.png",
			"v9_metal_bronze_cand_a_antique_armillary": "res://assets/textures/cathedral_v7/v7_armillary_atlas_albedo.png",
			"v9_metal_bronze_cand_b_patinated_brass_iron": "res://assets/textures/cathedral_v7/v7_armillary_atlas_albedo.png",
			"v9_banner_cloth_cand_a_oxblood_suneye": "res://assets/textures/cathedral_v4/sacred_banner_albedo.png",
			"v9_banner_cloth_cand_b_burgundy_eclipse": "res://assets/textures/cathedral_v4/sacred_banner_albedo.png",
			"v9_stained_glass_cand_a_suneye_oracle": "res://assets/textures/cathedral_v4/glass_center_albedo.png",
			"v9_stained_glass_cand_b_celestial_lancet": "res://assets/textures/cathedral_v4/glass_left_albedo.png",
		}
		if preview_fallbacks.has(mat_id):
			abs_path = ProjectSettings.globalize_path(preview_fallbacks[mat_id])
	if not FileAccess.file_exists(abs_path):
		return null

	var img := Image.load_from_file(abs_path)
	if img == null or img.is_empty():
		return null
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_tex_cache[key] = tex
	return tex


func _palette_map(palette_id: String) -> Dictionary:
	match palette_id:
		"B":
			# Direction B — Decayed Liturgical Beauty (cool weathered ash-slate, aged bone altar, tarnished bronze)
			return {
				"Mat_V9_Wall": ["v9_wall_cand_b_cool_slate_ashlar", 0.90, 0.0, 0.22, 0.0, Color(0.96, 0.97, 1.0), 1.02, false],
				"Mat_V9_Column_Shaft": ["v9_column_shaft_cand_a_calm_ashlar_drum", 0.88, 0.0, 0.22, 0.0, Color(0.84, 0.87, 0.94), 1.00, false],
				"Mat_V9_Arch_Trim_Capital": ["v9_arch_trim_cand_a_gothic_foliate", 0.86, 0.0, 0.24, 0.0, Color(0.86, 0.89, 0.94), 1.02, false],
				"Mat_V9_Arch_Trim_Voussoir": ["v9_arch_trim_cand_b_occult_chamfer", 0.88, 0.0, 0.24, 0.0, Color(0.95, 0.96, 1.0), 1.04, false],
				"Mat_V9_Arch_Trim_Cornice": ["v9_arch_trim_cand_a_gothic_foliate", 0.88, 0.0, 0.24, 0.0, Color(0.86, 0.88, 0.93), 1.00, false],
				"Mat_V9_Arch_Trim_Plinth": ["v9_arch_trim_cand_b_occult_chamfer", 0.92, 0.0, 0.18, 0.0, Color(0.88, 0.90, 0.94), 0.96, false],
				"Mat_V9_Floor_Combat": ["v9_floor_combat_cand_b_ash_basalt_slabs", 0.62, 0.0, 0.42, 0.28, Color(0.95, 0.97, 1.0), 1.00, false],
				"Mat_V9_Floor_Border": ["v9_floor_border_cand_a_carved_stone_trim", 0.74, 0.0, 0.30, 0.14, Color(0.86, 0.88, 0.92), 0.94, false],
				"Mat_V9_Altar_Mensa": ["v9_altar_mensa_cand_b_ivory_ash_slab", 0.74, 0.0, 0.28, 0.0, Color(0.98, 0.98, 0.98), 1.08, false],
				"Mat_V9_Altar_Relief": ["v9_altar_relief_cand_a_gothic_arcade_sun", 0.82, 0.0, 0.26, 0.0, Color(0.94, 0.95, 0.96), 1.04, false],
				"Mat_V9_Metal_Bronze": ["v9_metal_bronze_cand_b_patinated_brass_iron", 0.42, 0.76, 0.55, 0.0, Color(1.0, 0.98, 0.95), 1.06, false],
				"Mat_V9_Banner_Cloth": ["v9_banner_cloth_cand_b_burgundy_eclipse", 0.94, 0.0, 0.08, 0.0, Color(1.0, 0.98, 0.98), 1.02, true],
				"Mat_V9_Stained_Glass_Center": ["v9_stained_glass_cand_a_suneye_oracle"],
				"Mat_V9_Stained_Glass_Side": ["v9_stained_glass_cand_b_celestial_lancet"],
			}
		"C":
			# Direction C — Occult Architectural Elegance (two-tone basalt/silver-ash, bronze inlay, eclipse altar)
			return {
				"Mat_V9_Wall": ["v9_wall_cand_b_cool_slate_ashlar", 0.88, 0.0, 0.24, 0.0, Color(0.90, 0.93, 1.0), 0.98, false],
				"Mat_V9_Column_Shaft": ["v9_column_shaft_cand_a_calm_ashlar_drum", 0.86, 0.0, 0.26, 0.0, Color(0.94, 0.95, 0.98), 1.08, false],
				"Mat_V9_Arch_Trim_Capital": ["v9_arch_trim_cand_b_occult_chamfer", 0.84, 0.0, 0.28, 0.0, Color(0.96, 0.97, 1.0), 1.06, false],
				"Mat_V9_Arch_Trim_Voussoir": ["v9_arch_trim_cand_b_occult_chamfer", 0.86, 0.0, 0.26, 0.0, Color(0.90, 0.92, 0.98), 1.00, false],
				"Mat_V9_Arch_Trim_Cornice": ["v9_arch_trim_cand_b_occult_chamfer", 0.84, 0.0, 0.30, 0.0, Color(0.98, 0.96, 0.94), 1.04, false],
				"Mat_V9_Arch_Trim_Plinth": ["v9_arch_trim_cand_b_occult_chamfer", 0.90, 0.0, 0.22, 0.0, Color(0.86, 0.88, 0.94), 0.94, false],
				"Mat_V9_Floor_Combat": ["v9_floor_combat_cand_a_dark_slate_flags", 0.56, 0.0, 0.46, 0.30, Color(0.94, 0.96, 1.0), 0.98, false],
				"Mat_V9_Floor_Border": ["v9_floor_border_cand_b_astrolabe_inlay", 0.68, 0.0, 0.36, 0.16, Color(1.0, 0.98, 0.96), 1.02, false],
				"Mat_V9_Altar_Mensa": ["v9_altar_mensa_cand_b_ivory_ash_slab", 0.72, 0.0, 0.30, 0.0, Color(1.0, 0.99, 0.96), 1.12, false],
				"Mat_V9_Altar_Relief": ["v9_altar_relief_cand_b_eclipse_sanctuary", 0.78, 0.0, 0.32, 0.0, Color(1.0, 0.99, 0.96), 1.08, false],
				"Mat_V9_Metal_Bronze": ["v9_metal_bronze_cand_a_antique_armillary", 0.38, 0.82, 0.60, 0.0, Color(1.0, 0.98, 0.92), 1.10, false],
				"Mat_V9_Banner_Cloth": ["v9_banner_cloth_cand_b_burgundy_eclipse", 0.92, 0.0, 0.10, 0.0, Color(1.0, 0.96, 0.96), 1.04, true],
				"Mat_V9_Stained_Glass_Center": ["v9_stained_glass_cand_a_suneye_oracle"],
				"Mat_V9_Stained_Glass_Side": ["v9_stained_glass_cand_b_celestial_lancet"],
			}
		_:
			# Direction A (DEFAULT) — Sacred Monumentality (matches User Target HD-2D Reference warm-ash limestone!)
			return {
				"Mat_V9_Wall": ["v9_wall_cand_a_warm_ash_ashlar", 0.90, 0.0, 0.22, 0.0, Color(0.98, 0.96, 0.93), 0.98, false],
				"Mat_V9_Column_Shaft": ["v9_column_shaft_cand_a_calm_ashlar_drum", 0.88, 0.0, 0.22, 0.0, Color(1.0, 0.98, 0.95), 1.02, false],
				"Mat_V9_Arch_Trim_Capital": ["v9_arch_trim_cand_a_gothic_foliate", 0.86, 0.0, 0.25, 0.0, Color(1.0, 0.98, 0.94), 1.04, false],
				"Mat_V9_Arch_Trim_Voussoir": ["v9_arch_trim_cand_a_gothic_foliate", 0.88, 0.0, 0.24, 0.0, Color(0.98, 0.96, 0.93), 1.00, false],
				"Mat_V9_Arch_Trim_Cornice": ["v9_arch_trim_cand_a_gothic_foliate", 0.88, 0.0, 0.24, 0.0, Color(0.98, 0.96, 0.93), 1.02, false],
				"Mat_V9_Arch_Trim_Plinth": ["v9_arch_trim_cand_a_gothic_foliate", 0.92, 0.0, 0.18, 0.0, Color(0.92, 0.90, 0.88), 0.92, false],
				"Mat_V9_Floor_Combat": ["v9_floor_combat_cand_a_dark_slate_flags", 0.58, 0.0, 0.44, 0.30, Color(0.96, 0.97, 1.0), 0.98, false],
				"Mat_V9_Floor_Border": ["v9_floor_border_cand_a_carved_stone_trim", 0.72, 0.0, 0.32, 0.14, Color(0.98, 0.96, 0.93), 0.98, false],
				"Mat_V9_Altar_Mensa": ["v9_altar_mensa_cand_a_honed_sacred_limestone", 0.74, 0.0, 0.28, 0.0, Color(1.0, 0.99, 0.96), 1.08, false],
				"Mat_V9_Altar_Relief": ["v9_altar_relief_cand_a_gothic_arcade_sun", 0.82, 0.0, 0.26, 0.0, Color(1.0, 0.98, 0.94), 1.06, false],
				"Mat_V9_Metal_Bronze": ["v9_metal_bronze_cand_a_antique_armillary", 0.38, 0.82, 0.58, 0.0, Color(1.0, 0.97, 0.90), 1.10, false],
				"Mat_V9_Banner_Cloth": ["v9_banner_cloth_cand_a_oxblood_suneye", 0.94, 0.0, 0.08, 0.0, Color(1.0, 0.98, 0.98), 1.02, true],
				"Mat_V9_Stained_Glass_Center": ["v9_stained_glass_cand_a_suneye_oracle"],
				"Mat_V9_Stained_Glass_Side": ["v9_stained_glass_cand_b_celestial_lancet"],
			}


func _apply_materials() -> void:
	_surface_mats.clear()
	_glass_mats.clear()
	var sh_path := SH_NMA
	if _cur_sampler == "nm":
		sh_path = SH_NM
	elif _cur_sampler == "nearest":
		sh_path = SH_NEAREST
	var sh_surf := load(sh_path) as Shader
	var sh_glass := load(SH_GLASS) as Shader

	var pmap := _palette_map(_cur_palette)
	for slot_name in _slot_meshes:
		if not pmap.has(slot_name):
			continue
		var spec: Array = pmap[slot_name]
		var mat_id: String = spec[0]
		var tex := _load_v9_tex(mat_id, _cur_density)
		if tex == null:
			continue

		var smat := ShaderMaterial.new()
		if slot_name.begins_with("Mat_V9_Stained_Glass"):
			smat.shader = sh_glass
			smat.set_shader_parameter("glass_tex", tex)
			smat.set_shader_parameter("emission_strength", 1.15 if slot_name.ends_with("Center") else 0.85)
			_glass_mats.append(smat)
		else:
			smat.shader = sh_surf
			smat.set_shader_parameter("albedo_tex", tex)
			smat.set_shader_parameter("roughness_val", float(spec[1]))
			smat.set_shader_parameter("metallic_val", float(spec[2]))
			smat.set_shader_parameter("specular_val", float(spec[3]))
			smat.set_shader_parameter("floor_grazing_gloss", float(spec[4]))
			smat.set_shader_parameter("tint_color", spec[5])
			smat.set_shader_parameter("albedo_gain", float(spec[6]))
			smat.set_shader_parameter("double_sided_cloth", bool(spec[7]))
			smat.set_shader_parameter("aerial_fog_color", Color(0.09, 0.11, 0.16))
			smat.set_shader_parameter("aerial_fog_start", 32.0)
			smat.set_shader_parameter("aerial_fog_end", 72.0)
			smat.set_shader_parameter("aerial_fog_max", 0.18)
			_surface_mats.append(smat)

		for entry in _slot_meshes[slot_name]:
			var mi: MeshInstance3D = entry["mi"]
			var surf_idx: int = entry["surf"]
			mi.set_surface_override_material(surf_idx, smat)


func _setup_lights() -> void:
	# 1. Neutral Lighting Rig (Mode B — honest flat-neutral daylight check!)
	_lights_neutral = Node3D.new()
	_lights_neutral.name = "Lights_ModeB_Neutral"
	add_child(_lights_neutral)

	var ndir := DirectionalLight3D.new()
	ndir.rotation_degrees = Vector3(-42.0, 26.0, 0.0)
	ndir.light_color = Color(0.98, 0.98, 1.0)
	ndir.light_energy = 1.05
	ndir.shadow_enabled = true
	_lights_neutral.add_child(ndir)

	var nfill := OmniLight3D.new()
	nfill.position = Vector3(0.0, 9.5, 10.0)
	nfill.light_color = Color(0.92, 0.94, 0.98)
	nfill.light_energy = 2.4
	nfill.omni_range = 42.0
	nfill.omni_attenuation = 1.1
	_lights_neutral.add_child(nfill)

	# 2. Artistic HD-2D Lighting Rig (Modes C & D — Target Reference Chiaroscuro!)
	_lights_artistic = Node3D.new()
	_lights_artistic.name = "Lights_ModeCD_Artistic"
	add_child(_lights_artistic)

	# Upper-left diagonal golden clerestory sunlight (casts grounded architectural & Knight shadows!)
	# Calibrated to match User Target HD-2D Cathedral Reference luminance (L mean ~ 62-72, p90 ~ 120-135!)
	var sun := DirectionalLight3D.new()
	sun.name = "Clerestory_Key_Sun"
	sun.rotation_degrees = Vector3(-34.0, -48.0, 0.0)
	sun.light_color = Color(1.0, 0.88, 0.68)
	sun.light_energy = 2.65
	sun.shadow_enabled = true
	sun.shadow_bias = 0.04
	sun.shadow_normal_bias = 1.1
	_lights_artistic.add_child(sun)

	# Helper to add localized warm wrought-iron flame pools (with crisp layered pixel-diamond candle glow!)
	var add_warm_pool := func(lname: String, pos: Vector3, col: Color, energy: float, rng_m: float, add_flame: bool) -> void:
		var ol := OmniLight3D.new()
		ol.name = lname
		ol.position = pos
		ol.light_color = col
		ol.light_energy = energy
		ol.omni_range = rng_m
		ol.omni_attenuation = 1.25
		ol.shadow_enabled = false
		_lights_artistic.add_child(ol)
		if add_flame:
			var glow_sh := load("res://shaders/hd2d_glow_particle.gdshader") as Shader
			var fm := MeshInstance3D.new()
			var qm := QuadMesh.new()
			qm.size = Vector2(0.55, 0.85)
			fm.mesh = qm
			fm.position = pos
			fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if glow_sh != null:
				var fmat := ShaderMaterial.new()
				fmat.shader = glow_sh
				fmat.set_shader_parameter("mode", 0)
				fmat.set_shader_parameter("core_color", Color(1.0, 0.96, 0.80))
				fmat.set_shader_parameter("halo_color", Color(1.0, 0.58, 0.18))
				fmat.set_shader_parameter("intensity", 2.15)
				fm.material_override = fmat
			_lights_artistic.add_child(fm)

	# Chandelier warm overhead pools (illuminating upper capitals, arches, banners & reflective floor grazing!)
	add_warm_pool.call("Chandelier_L_Pool", Vector3(-7.6, 10.7, 5.2), Color(1.0, 0.80, 0.48), 9.5, 24.0, true)
	add_warm_pool.call("Chandelier_R_Pool", Vector3( 7.6, 10.7, 5.2), Color(1.0, 0.80, 0.48), 9.5, 24.0, true)

	# Flanking Pier Wall Lantern Sconces (rhythmic warm golden pools along colonnade piers & floor margins!)
	for pz in [16.2, 8.7, 1.2]:
		add_warm_pool.call("Lantern_L_" + str(int(pz)), Vector3(-12.55, 3.85, pz), Color(1.0, 0.74, 0.38), 6.2, 16.5, true)
		add_warm_pool.call("Lantern_R_" + str(int(pz)), Vector3( 12.55, 3.85, pz), Color(1.0, 0.74, 0.38), 6.2, 16.5, true)

	# Twin Ritual Altar Braziers + Central Hero Altar Warm Focal Glow (Level 1/2 focal gravity!)
	add_warm_pool.call("Brazier_L", Vector3(-4.65, 2.75, -6.10), Color(1.0, 0.68, 0.30), 8.2, 18.0, true)
	add_warm_pool.call("Brazier_R", Vector3( 4.65, 2.75, -6.10), Color(1.0, 0.68, 0.30), 8.2, 18.0, true)
	add_warm_pool.call("Altar_Hero_Warm_Rim", Vector3(0.0, 4.2, -5.20), Color(1.0, 0.86, 0.60), 7.5, 20.0, false)

	# Cool skylight / stained-glass fill washing upper nave & rear apse masonry (prevents crushed black!)
	var apse_cool := OmniLight3D.new()
	apse_cool.name = "Apse_StainedGlass_CoolWash"
	apse_cool.position = Vector3(0.0, 10.4, -9.8)
	apse_cool.light_color = Color(0.55, 0.68, 1.0)
	apse_cool.light_energy = 7.2
	apse_cool.omni_range = 32.0
	apse_cool.omni_attenuation = 1.15
	_lights_artistic.add_child(apse_cool)

	# Upper-left clerestory directional bounce onto nave piers & open combat flagstones
	var combat_spot := SpotLight3D.new()
	combat_spot.name = "CombatPlane_Clerestory_Pool"
	combat_spot.position = Vector3(-10.5, 14.5, 11.5)
	combat_spot.look_at_from_position(Vector3(-10.5, 14.5, 11.5), Vector3(0.5, 0.0, 7.8), Vector3.UP)
	combat_spot.light_color = Color(1.0, 0.90, 0.72)
	combat_spot.light_energy = 11.5
	combat_spot.spot_range = 36.0
	combat_spot.spot_angle = 42.0
	combat_spot.spot_angle_attenuation = 1.35
	_lights_artistic.add_child(combat_spot)

	# Mid-nave subtle architectural readability fill (keeps carved capitals & vaults legible like Target Ref!)
	var nave_bounce := OmniLight3D.new()
	nave_bounce.name = "Nave_Architectural_Bounce"
	nave_bounce.position = Vector3(0.0, 9.0, 14.0)
	nave_bounce.light_color = Color(0.76, 0.78, 0.88)
	nave_bounce.light_energy = 5.4
	nave_bounce.omni_range = 34.0
	nave_bounce.omni_attenuation = 1.25
	_lights_artistic.add_child(nave_bounce)


func _setup_sunbeams() -> void:
	# Restrained diagonal upper-left golden clerestory sunbeams (visible ONLY in Mode D!)
	_beams_root = Node3D.new()
	_beams_root.name = "ModeD_ClerestorySunbeams"
	add_child(_beams_root)

	var bsh := load(SH_SUNBEAM) as Shader
	var beam_specs := [
		[Vector3(-7.4, 10.2, 6.2),  Vector2(4.6, 15.5), Vector3(0.0, 12.0, -34.0), 0.14],
		[Vector3(-6.2, 10.6, 0.8),  Vector2(4.2, 16.0), Vector3(0.0,  8.0, -35.0), 0.15],
		[Vector3(-5.8, 10.8, -4.8), Vector2(4.8, 16.5), Vector3(0.0,  6.0, -36.0), 0.16],
	]
	for idx in range(beam_specs.size()):
		var bs: Array = beam_specs[idx]
		var mi := MeshInstance3D.new()
		mi.name = "Sunbeam_%d" % idx
		var qm := QuadMesh.new()
		qm.size = bs[1]
		mi.mesh = qm
		mi.position = bs[0]
		mi.rotation_degrees = bs[2]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var sm := ShaderMaterial.new()
		sm.shader = bsh
		sm.set_shader_parameter("beam_color", Color(1.0, 0.86, 0.58))
		sm.set_shader_parameter("intensity", float(bs[3]))
		mi.material_override = sm
		_beams_root.add_child(mi)


func _setup_knight_reference() -> void:
	# Immutable 128px Dark-Fantasy Knight scale & visual-unity benchmark on Z=8.40m (2.24m height!)
	_knight_root = Node3D.new()
	_knight_root.name = "Immutable_128px_Knight_Reference"
	add_child(_knight_root)

	var sp := Sprite3D.new()
	sp.name = "KnightSprite"
	var kpath := KNIGHT_COMBAT_PATH if _knight_combat_pose else KNIGHT_IDLE_PATH
	var abs_p := ProjectSettings.globalize_path(kpath)
	if FileAccess.file_exists(abs_p):
		var img := Image.load_from_file(abs_p)
		if img != null and not img.is_empty():
			sp.texture = ImageTexture.create_from_image(img)
			# Exact world-scale calibration: 128px body -> 2.24m tall = 0.0175 m/px
			sp.pixel_size = 2.24 / float(maxi(img.get_height(), 1))
	sp.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sp.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sp.shaded = false
	sp.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	sp.position = Vector3(-1.8, 1.12, 8.40)
	_knight_root.add_child(sp)

	# Grounded soft radial-falloff contact shadow under Knight's boots (no hard disk rim!)
	var sh_mi := MeshInstance3D.new()
	var sh_m := QuadMesh.new()
	sh_m.size = Vector2(1.45, 1.05)
	sh_mi.mesh = sh_m
	sh_mi.position = Vector3(-1.8, 0.012, 8.40)
	sh_mi.rotation_degrees = Vector3(-90.0, 0.0, 0.0)
	sh_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var smat := ShaderMaterial.new()
	smat.shader = load("res://shaders/cathedral_v9/v9_contact_shadow.gdshader") as Shader
	sh_mi.material_override = smat
	_knight_root.add_child(sh_mi)


func _update_knight_visibility() -> void:
	if _knight_root != null:
		_knight_root.visible = _show_knight


func _apply_render_mode(mode_letter: String) -> void:
	_cur_mode = mode_letter.to_upper()
	var mode_id := 3
	match _cur_mode:
		"A": mode_id = 0
		"B": mode_id = 1
		"C": mode_id = 2
		_:   mode_id = 3

	for m in _surface_mats:
		m.set_shader_parameter("render_mode_id", mode_id)
	for g in _glass_mats:
		g.set_shader_parameter("render_mode_id", mode_id)
	if _moss_gen != null:
		_moss_gen.set_pure_albedo_mode(mode_id == 0)

	_lights_neutral.visible = (mode_id == 1)
	_lights_artistic.visible = (mode_id >= 2)
	_beams_root.visible = (mode_id >= 3)

	var env := _world_env.environment
	if mode_id == 0:
		env.ambient_light_energy = 0.0
		env.ssao_enabled = false
		env.glow_enabled = false
		env.tonemap_exposure = 1.0
	elif mode_id == 1:
		env.ambient_light_color = Color(0.75, 0.77, 0.80)
		env.ambient_light_energy = 0.55
		env.ssao_enabled = false
		env.glow_enabled = false
		env.tonemap_exposure = 1.0
	elif mode_id == 2:
		env.ambient_light_color = Color(0.26, 0.30, 0.40)
		env.ambient_light_energy = 0.62
		env.ssao_enabled = true
		env.glow_enabled = false
		env.tonemap_exposure = 1.24
	else:
		env.ambient_light_color = Color(0.28, 0.32, 0.42)
		env.ambient_light_energy = 0.68
		env.ssao_enabled = true
		env.glow_enabled = true
		env.tonemap_exposure = 1.28


func _apply_camera(cam_name: String) -> void:
	_cur_cam = cam_name
	var spec: Dictionary = CAM_PRESETS.get(cam_name, CAM_PRESETS["camb"])
	_cam.fov = float(spec["fov"])
	_cam.look_at_from_position(spec["pos"], spec["tgt"], Vector3.UP)


func _apply_moss(preset_key: String, debug_mode: String = "none") -> void:
	_cur_moss_preset = preset_key.to_upper()
	_cur_moss_debug = debug_mode.to_lower()
	for ch in _moss_holder.get_children():
		ch.queue_free()
	for ch in _debug_holder.get_children():
		ch.queue_free()

	if _cur_moss_preset == "NONE" or _cur_moss_preset == "OFF":
		return

	var preset := MossDomainModel.build_candidate_preset(_cur_moss_preset)
	_moss_gen.generate_layout(preset)
	_moss_gen.build_scene_nodes(_moss_holder, _cur_mode == "A", _cur_mode == "D")
	if _cur_moss_debug in ["heatmap", "anchors"]:
		_moss_gen.build_debug_overlay(_debug_holder, _cur_moss_debug)


func _wait_frames(n: int = 4) -> void:
	for _i in range(n):
		await get_tree().process_frame


func _save_shot(out_path: String) -> void:
	await _wait_frames(5)
	var img := get_viewport().get_texture().get_image()
	if img != null and not img.is_empty():
		var dir := out_path.get_base_dir()
		DirAccess.make_dir_recursive_absolute(dir)
		img.save_png(out_path)


func _capture_single_and_quit(out_path: String) -> void:
	await _save_shot(out_path)
	get_tree().quit(0)


## Automated Gate V9-S RTX 4060 Ti GPU Capture Suite (all 4 Modes + Palettes + Closeups + Densities + Samplers + Shimmer)
func _run_v9_capture_suite(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var report := {"shots": [], "gpu": RenderingServer.get_video_adapter_name()}

	# 1. Core 4 Rendering Modes (Mode A / B / C / D) on Direction A + Candidate B Moss + Knight on CAM B
	_cur_palette = "A"
	_cur_density = "native"
	_cur_sampler = "nma"
	_apply_materials()
	_show_knight = true
	_update_knight_visibility()
	_apply_camera("camb")
	_apply_moss("B", "none")

	for m in ["A", "B", "C", "D"]:
		_apply_render_mode(m)
		var p := out_dir.path_join("v9_s_01_camb_mode_%s.png" % m)
		await _save_shot(p)
		report["shots"].append(p)

	# 2. Direction B (Decayed) & Direction C (Occult) in Mode D on exact CAM B
	for pal in ["B", "C"]:
		_cur_palette = pal
		_apply_materials()
		_apply_render_mode("D")
		var p := out_dir.path_join("v9_s_02_camb_dir_%s_mode_D.png" % pal)
		await _save_shot(p)
		report["shots"].append(p)

	# Return to Direction A for close-up & technical validation shots
	_cur_palette = "A"
	_apply_materials()
	_apply_render_mode("D")

	# 3. Architectural Close-ups (Pier Capital/Shaft/Plinth, Hero Altar+Armillary+Relief, Knight+Floor)
	for cam_k in ["close_pier", "close_altar", "close_floor_knight"]:
		_apply_camera(cam_k)
		var p := out_dir.path_join("v9_s_03_%s_mode_D.png" % cam_k)
		await _save_shot(p)
		report["shots"].append(p)

	# 4. Pixel Density Comparison (24 / 32 / 48 px/m) on CAM B in Mode C (clean lighting, no bloom/fog)
	_apply_camera("camb")
	for dens in ["24", "32", "48"]:
		_cur_density = dens
		_apply_materials()
		_apply_render_mode("C")
		var p := out_dir.path_join("v9_s_04_density_%spxm_mode_C.png" % dens)
		await _save_shot(p)
		report["shots"].append(p)

	# 5. Texture Sampler Comparison (NEAREST / NEAREST_MIPMAP / NEAREST_MIPMAP_ANISO) + horizontal pan shimmer check!
	_cur_density = "native"
	for smp in ["nearest", "nm", "nma"]:
		_cur_sampler = smp
		_apply_materials()
		_apply_render_mode("C")
		_apply_camera("camb")
		var p0 := out_dir.path_join("v9_s_05_sampler_%s_f0.png" % smp)
		await _save_shot(p0)
		# Small 0.18m horizontal camera pan to measure real GPU motion shimmer!
		_cam.position.x += 0.18
		var p1 := out_dir.path_join("v9_s_05_sampler_%s_f1.png" % smp)
		await _save_shot(p1)
		report["shots"].append(p0)
		report["shots"].append(p1)

	var f := FileAccess.open(out_dir.path_join("v9_s_capture_report.json"), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(report, "  "))
		f.close()
	print("[V9-S] Capture suite DONE (%d shots)" % report["shots"].size())
	get_tree().quit(0)


## Automated Gate M1 RTX 4060 Ti GPU Capture Suite (all 11 Deliverables!)
func _run_m1_capture_suite(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var m1_report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"presets": {},
		"shots": [],
	}

	_cur_palette = "B"  # Weathered cathedral stone pairing naturally with moisture-driven moss!
	_cur_density = "native"
	_cur_sampler = "nma"
	_apply_materials()
	_show_knight = true
	_update_knight_visibility()
	_apply_camera("camb")

	# 1. Exact same-camera / same-lighting NO-MOSS baseline (Mode D + Mode A Pure Albedo)
	_apply_moss("NONE", "none")
	_apply_render_mode("D")
	var p_nomoss_d := out_dir.path_join("m1_01_camb_no_moss_mode_D.png")
	await _save_shot(p_nomoss_d)
	m1_report["shots"].append(p_nomoss_d)

	_apply_render_mode("A")
	var p_nomoss_a := out_dir.path_join("m1_02_camb_no_moss_mode_A_albedo.png")
	await _save_shot(p_nomoss_a)
	m1_report["shots"].append(p_nomoss_a)

	# 2. All 3 Structurally Distinct Moss Candidates (A / B-PRIORITY / C) + JSON Serialization + Perf/Coverage Telemetry!
	for pk in ["A", "B", "C"]:
		_apply_render_mode("D")
		_apply_camera("camb")
		_apply_moss(pk, "none")
		var t_frame0 := Time.get_ticks_usec()
		await _wait_frames(8)
		var avg_frame_ms := float(Time.get_ticks_usec() - t_frame0) / 8000.0

		var stats := _moss_gen.get_stats().duplicate(true)
		stats["avg_gpu_frame_ms"] = snappedf(avg_frame_ms, 0.01)
		stats["draw_quads"] = _moss_gen.get_moss_materials().size()
		m1_report["presets"][pk] = stats

		# Serialize layout JSON (Deliverable 10 + Section 10 Serialization Proof)
		var ser := MossDomainModel.serialize_layout(_moss_gen.get_preset(), _moss_gen.get_colonies(), stats)
		var sf := FileAccess.open(out_dir.path_join("m1_layout_candidate_%s.json" % pk), FileAccess.WRITE)
		if sf != null:
			sf.store_string(JSON.stringify(ser, "  "))
			sf.close()

		var p_lit := out_dir.path_join("m1_03_camb_candidate_%s_mode_D.png" % pk)
		await _save_shot(p_lit)
		m1_report["shots"].append(p_lit)

		if pk == "B":
			# Priority Candidate B: Pure Albedo mode check + Stone+Moss Close-ups + Debug Heatmap & Anchors!
			_apply_render_mode("A")
			var p_b_alb := out_dir.path_join("m1_04_camb_candidate_B_mode_A_albedo.png")
			await _save_shot(p_b_alb)
			m1_report["shots"].append(p_b_alb)

			_apply_render_mode("D")
			for ck in ["close_apse_moss", "close_plinth_moss", "close_floor_knight"]:
				_apply_camera(ck)
				var pc := out_dir.path_join("m1_05_cand_B_%s.png" % ck)
				await _save_shot(pc)
				m1_report["shots"].append(pc)

			# In-engine 3D GrowthSuitability Heatmap & 11-Tag Semantic Anchor Distribution Overlays!
			_apply_camera("high_overview")
			_apply_moss("B", "heatmap")
			var p_hm := out_dir.path_join("m1_06_cand_B_3d_heatmap.png")
			await _save_shot(p_hm)
			m1_report["shots"].append(p_hm)

			_apply_moss("B", "anchors")
			var p_an := out_dir.path_join("m1_07_cand_B_3d_anchors.png")
			await _save_shot(p_an)
			m1_report["shots"].append(p_an)

	# Verify artist lock / delete / single-colony regen API works deterministically (unit check inside live run!)
	_apply_moss("B", "none")
	var cols := _moss_gen.get_colonies()
	if cols.size() >= 2:
		var id0: String = cols[0]["id"]
		var id1: String = cols[1]["id"]
		_moss_gen.set_colony_locked(id0, true)
		var locked_del_blocked := not _moss_gen.delete_colony(id0)
		var regen_ok := _moss_gen.regenerate_single_colony(id1, 99901)
		var del_ok := _moss_gen.delete_colony(id1)
		m1_report["artist_override_verification"] = {
			"locked_delete_blocked": locked_del_blocked,
			"single_colony_regen_ok": regen_ok,
			"unlocked_delete_ok": del_ok,
		}

	var rf := FileAccess.open(out_dir.path_join("m1_capture_telemetry.json"), FileAccess.WRITE)
	if rf != null:
		rf.store_string(JSON.stringify(m1_report, "  "))
		rf.close()
	print("[GATE-M1] Capture suite DONE (%d shots)" % m1_report["shots"].size())
	get_tree().quit(0)
