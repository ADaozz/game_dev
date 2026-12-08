class_name CathedralAssembler
extends Node3D
## Instantiates the MONUMENTAL Heretical Sanctuary from modular Blender GLBs,
## applies our custom world-space weathered Gothic stone shader + NEAREST pixel filtering,
## configures open side-aisle daylight, colored stained-glass bounce, armillary motion,
## StainedGlassRig, and 6-candle CandelabraRack!

const SCENE_SHELL := preload("res://assets/models/mod_cathedral_shell.glb")
const SCENE_PIER := preload("res://assets/models/mod_gothic_pier.glb")
const SCENE_LANCET_C := preload("res://assets/models/mod_lancet_center.glb")
const SCENE_LANCET_L := preload("res://assets/models/mod_lancet_left.glb")
const SCENE_LANCET_R := preload("res://assets/models/mod_lancet_right.glb")
const SCENE_ALTAR := preload("res://assets/models/mod_altar_reliquary.glb")
const SCENE_ARMILLARY := preload("res://assets/models/mod_armillary_rings.glb")
const SCENE_CANDELABRA := preload("res://assets/models/mod_candelabra.glb")
const SCENE_BANNER := preload("res://assets/models/mod_banner.glb")

const SHADER_STONE := preload("res://shaders/gothic_stone.gdshader")
const SHADER_BANNER := preload("res://shaders/banner_sway.gdshader")
const SHADER_ASTRAL := preload("res://shaders/astral_void.gdshader")

const TEX_WALL_ALB := preload("res://assets/textures/stone_wall_albedo.png")
const TEX_WALL_NRM := preload("res://assets/textures/stone_wall_normal.png")
const TEX_WALL_RGH := preload("res://assets/textures/stone_wall_roughness.png")

const TEX_FLOOR_ALB := preload("res://assets/textures/stone_floor_albedo.png")
const TEX_FLOOR_NRM := preload("res://assets/textures/stone_floor_normal.png")
const TEX_FLOOR_RGH := preload("res://assets/textures/stone_floor_roughness.png")

const TEX_PILLAR_ALB := preload("res://assets/textures/stone_pillar_albedo.png")
const TEX_PILLAR_NRM := preload("res://assets/textures/stone_pillar_normal.png")
const TEX_PILLAR_RGH := preload("res://assets/textures/stone_pillar_roughness.png")

const TEX_BANNER_ALB := preload("res://assets/textures/banner_heretical_albedo.png")
const TEX_BANNER_NRM := preload("res://assets/textures/banner_heretical_normal.png")
const TEX_BANNER_RGH := preload("res://assets/textures/banner_heretical_roughness.png")

var stained_glass_rig: StainedGlassRig
var candelabra_rack: CandelabraRack

var _mat_stone_wall: ShaderMaterial
var _mat_stone_floor: ShaderMaterial
var _mat_stone_pillar: ShaderMaterial

var _armillary_outer: Node3D
var _armillary_mid: Node3D
var _armillary_inner: Node3D
var _armillary_orb: MeshInstance3D


func build_sanctuary() -> void:
	_create_custom_stone_materials()

	# 1. Monumental Gothic Cathedral Architectural Shell (with open side-aisle cloisters!)
	var shell := SCENE_SHELL.instantiate()
	shell.name = "CathedralShell"
	add_child(shell)
	_style_imported_materials(shell)

	# 2. 12 Colossal Receding Bundled Gothic Piers (sweeping one-point cathedral perspective!)
	var piers_root := Node3D.new()
	piers_root.name = "BundledPiers"
	add_child(piers_root)
	var pier_specs: Array = [
		["Pier_ApseInner_L", Vector3(-3.85, 0.72, -9.55), Vector3(0.96, 0.96, 0.96)],
		["Pier_ApseInner_R", Vector3(3.85, 0.72, -9.55), Vector3(0.96, 0.96, 0.96)],
		["Pier_ApseOuter_L", Vector3(-10.00, 0.00, -9.55), Vector3(1.00, 0.97, 1.00)],
		["Pier_ApseOuter_R", Vector3(10.00, 0.00, -9.55), Vector3(1.00, 0.97, 1.00)],
		["Pier_Cloister_L", Vector3(-16.60, 0.22, -9.55), Vector3(0.95, 0.94, 0.95)],
		["Pier_Cloister_R", Vector3(16.60, 0.22, -9.55), Vector3(0.95, 0.94, 0.95)],
		["Pier_NaveMid_L", Vector3(-12.20, 0.00, -3.20), Vector3(1.08, 1.00, 1.08)],
		["Pier_NaveMid_R", Vector3(12.20, 0.00, -3.20), Vector3(1.08, 1.00, 1.08)],
		["Pier_NaveFore_L", Vector3(-14.20, 0.00, 3.60), Vector3(1.16, 1.03, 1.16)],
		["Pier_NaveFore_R", Vector3(14.20, 0.00, 3.60), Vector3(1.16, 1.03, 1.16)],
		["Pier_Frame_L", Vector3(-16.00, 0.00, 10.20), Vector3(1.22, 1.06, 1.22)],
		["Pier_Frame_R", Vector3(16.00, 0.00, 10.20), Vector3(1.22, 1.06, 1.22)],
	]
	for spec in pier_specs:
		var p := SCENE_PIER.instantiate()
		p.name = spec[0]
		p.position = spec[1]
		p.scale = spec[2]
		piers_root.add_child(p)
		_style_imported_materials(p)

	# 3. Monumental Triptych Gothic Lancet Windows (Center 5.4x11.8m, Side 3.2x8.7m!)
	var win_c := SCENE_LANCET_C.instantiate()
	win_c.name = "LancetWindow_Center"
	win_c.position = Vector3(0.0, 2.80, -10.35)
	add_child(win_c)
	_style_imported_materials(win_c)

	var win_l := SCENE_LANCET_L.instantiate()
	win_l.name = "LancetWindow_Left"
	win_l.position = Vector3(-6.80, 3.10, -10.35)
	add_child(win_l)
	_style_imported_materials(win_l)

	var win_r := SCENE_LANCET_R.instantiate()
	win_r.name = "LancetWindow_Right"
	win_r.position = Vector3(6.80, 3.10, -10.35)
	add_child(win_r)
	_style_imported_materials(win_r)

	# 4. Monumental Central Altar + Rotating Armillary Sphere Reliquary
	var altar := SCENE_ALTAR.instantiate()
	altar.name = "CentralAltar"
	altar.position = Vector3(0.0, 0.72, -6.30)
	altar.scale = Vector3(1.38, 1.38, 1.38)
	add_child(altar)
	_style_imported_materials(altar)

	var armillary := SCENE_ARMILLARY.instantiate()
	armillary.name = "ArmillaryReliquary"
	armillary.position = Vector3(0.0, 4.00, -6.30)
	armillary.scale = Vector3(1.48, 1.48, 1.48)
	add_child(armillary)
	_style_imported_materials(armillary)
	_armillary_outer = _find_node_by_substr(armillary, "ArmillaryOuterRing")
	_armillary_mid = _find_node_by_substr(armillary, "ArmillaryMiddleRing")
	_armillary_inner = _find_node_by_substr(armillary, "ArmillaryInnerRing")
	_armillary_orb = _find_node_by_substr(armillary, "ArmillaryCosmicOrb") as MeshInstance3D
	if _armillary_orb:
		var orb_mat := ShaderMaterial.new()
		orb_mat.shader = SHADER_ASTRAL
		_armillary_orb.material_override = orb_mat

	# 5. Flanking Grand Diegetic Candelabras (Player HP = 6 Candles, scaled to monumental nave!)
	var cand_l := SCENE_CANDELABRA.instantiate()
	cand_l.name = "Candelabra_Left"
	cand_l.position = Vector3(-6.20, 0.36, -4.45)
	cand_l.scale = Vector3(1.32, 1.32, 1.32)
	add_child(cand_l)
	_style_imported_materials(cand_l)

	var cand_r := SCENE_CANDELABRA.instantiate()
	cand_r.name = "Candelabra_Right"
	cand_r.position = Vector3(6.20, 0.36, -4.45)
	cand_r.scale = Vector3(1.32, 1.32, 1.32)
	add_child(cand_r)
	_style_imported_materials(cand_r)

	# 6. Four Tall Hanging Ecclesiastical Banners (with cathedral air draft sway)
	var banner_spots: Array = [
		["Banner_Apse_L", Vector3(-10.00, 10.10, -8.35), 0.0],
		["Banner_Apse_R", Vector3(10.00, 10.10, -8.35), 1.9],
		["Banner_Nave_L", Vector3(-12.20, 10.40, -1.95), 3.4],
		["Banner_Nave_R", Vector3(12.20, 10.40, -1.95), 5.1],
	]
	for bspec in banner_spots:
		var b := SCENE_BANNER.instantiate()
		b.name = bspec[0]
		b.position = bspec[1]
		b.scale = Vector3(1.35, 1.35, 1.35)
		add_child(b)
		_style_imported_materials(b)
		var cloth := _find_node_by_substr(b, "Banner_Cloth") as MeshInstance3D
		if cloth:
			var sm := ShaderMaterial.new()
			sm.shader = SHADER_BANNER
			sm.set_shader_parameter("albedo_tex", TEX_BANNER_ALB)
			sm.set_shader_parameter("normal_tex", TEX_BANNER_NRM)
			sm.set_shader_parameter("rough_tex", TEX_BANNER_RGH)
			sm.set_shader_parameter("phase_offset", bspec[2])
			cloth.material_override = sm

	# 7. Exterior Overcast Twilight Sky Panel behind distant Gothic spires & side cloisters!
	_build_exterior_sky_panel()

	# 8. Cinematic Cathedral Lighting Hierarchy
	_build_sanctuary_lighting()

	# 9. Wire Monumental StainedGlassRig + Scaled CandelabraRack!
	stained_glass_rig = StainedGlassRig.new()
	stained_glass_rig.name = "StainedGlassRig"
	add_child(stained_glass_rig)
	stained_glass_rig.setup(
		_find_node_by_substr(win_c, "StainedGlass") as MeshInstance3D,
		_find_node_by_substr(win_l, "StainedGlass") as MeshInstance3D,
		_find_node_by_substr(win_r, "StainedGlass") as MeshInstance3D
	)

	candelabra_rack = CandelabraRack.new()
	candelabra_rack.name = "CandelabraRack"
	add_child(candelabra_rack)
	candelabra_rack.setup(cand_l, cand_r)


func _create_custom_stone_materials() -> void:
	_mat_stone_wall = ShaderMaterial.new()
	_mat_stone_wall.shader = SHADER_STONE
	_mat_stone_wall.set_shader_parameter("albedo_tex", TEX_WALL_ALB)
	_mat_stone_wall.set_shader_parameter("normal_tex", TEX_WALL_NRM)
	_mat_stone_wall.set_shader_parameter("rough_tex", TEX_WALL_RGH)
	_mat_stone_wall.set_shader_parameter("uv_scale", 1.35)
	_mat_stone_wall.set_shader_parameter("macro_variation", 0.24)
	_mat_stone_wall.set_shader_parameter("base_damp_height", 2.2)
	_mat_stone_wall.set_shader_parameter("moss_strength", 0.14)
	_mat_stone_wall.set_shader_parameter("roughness_bias", 0.04)

	_mat_stone_floor = ShaderMaterial.new()
	_mat_stone_floor.shader = SHADER_STONE
	_mat_stone_floor.set_shader_parameter("albedo_tex", TEX_FLOOR_ALB)
	_mat_stone_floor.set_shader_parameter("normal_tex", TEX_FLOOR_NRM)
	_mat_stone_floor.set_shader_parameter("rough_tex", TEX_FLOOR_RGH)
	_mat_stone_floor.set_shader_parameter("uv_scale", 1.25)
	_mat_stone_floor.set_shader_parameter("macro_variation", 0.22)
	_mat_stone_floor.set_shader_parameter("base_damp_height", 0.45)
	_mat_stone_floor.set_shader_parameter("moss_strength", 0.12)
	_mat_stone_floor.set_shader_parameter("roughness_bias", -0.09)

	_mat_stone_pillar = ShaderMaterial.new()
	_mat_stone_pillar.shader = SHADER_STONE
	_mat_stone_pillar.set_shader_parameter("albedo_tex", TEX_PILLAR_ALB)
	_mat_stone_pillar.set_shader_parameter("normal_tex", TEX_PILLAR_NRM)
	_mat_stone_pillar.set_shader_parameter("rough_tex", TEX_PILLAR_RGH)
	_mat_stone_pillar.set_shader_parameter("uv_scale", 0.65)
	_mat_stone_pillar.set_shader_parameter("macro_variation", 0.18)
	_mat_stone_pillar.set_shader_parameter("base_damp_height", 2.4)
	_mat_stone_pillar.set_shader_parameter("moss_strength", 0.12)
	_mat_stone_pillar.set_shader_parameter("roughness_bias", 0.0)


func _build_exterior_sky_panel() -> void:
	# Wide atmospheric pale lavender-slate cathedral dawn sky behind distant exterior spires & side cloisters!
	var sky_mesh := MeshInstance3D.new()
	sky_mesh.name = "ExteriorSkyBackdrop"
	var quad := QuadMesh.new()
	quad.size = Vector2(78.0, 40.0)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(0.54, 0.58, 0.76)
	quad.material = mat
	sky_mesh.mesh = quad
	sky_mesh.position = Vector3(0.0, 12.0, -32.0)
	sky_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sky_mesh)


func _build_sanctuary_lighting() -> void:
	# 1. Single Restrained Poetic Diagonal Sunbeam from upper-right vault breach (matches 03_scene!)
	var roof_spot := SpotLight3D.new()
	roof_spot.name = "RoofBreach_DaylightShaft"
	roof_spot.position = Vector3(7.4, 20.6, -3.4)
	roof_spot.rotation_degrees = Vector3(-68.0, 26.0, 0.0)
	roof_spot.light_color = Color(0.98, 0.90, 0.88)
	roof_spot.light_energy = 16.0
	roof_spot.light_indirect_energy = 1.6
	roof_spot.light_volumetric_fog_energy = 2.4
	roof_spot.shadow_enabled = true
	roof_spot.shadow_blur = 2.2
	roof_spot.spot_range = 34.0
	roof_spot.spot_angle = 19.0
	roof_spot.spot_attenuation = 1.0
	add_child(roof_spot)

	# 2. Cool Atmospheric Clerestory & Side-Aisle Daylight (sculpts the open side-aisle arches & distant spires!)
	var clerestory := DirectionalLight3D.new()
	clerestory.name = "ClerestoryIndirectLight"
	clerestory.rotation_degrees = Vector3(-42.0, -24.0, 0.0)
	clerestory.light_color = Color(0.62, 0.58, 0.86)
	clerestory.light_energy = 0.46
	clerestory.light_volumetric_fog_energy = 0.06
	clerestory.shadow_enabled = false
	add_child(clerestory)

	# 3. Soft Front Architectural Sculpting Fill (preserves carved stone & gilded capital details without flattening shadows!)
	var nave_fill := DirectionalLight3D.new()
	nave_fill.name = "NaveSculptFill"
	nave_fill.rotation_degrees = Vector3(-16.0, 14.0, 0.0)
	nave_fill.light_color = Color(0.76, 0.72, 0.92)
	nave_fill.light_energy = 0.34
	nave_fill.light_volumetric_fog_energy = 0.0
	nave_fill.shadow_enabled = false
	add_child(nave_fill)

	# 4. Side-Aisle Cool Twilight Glows (so left/right open cloister arches glow softly with atmospheric depth!)
	for sspec in [
		["SideAisle_LeftGlow", Vector3(-14.2, 6.2, -13.2), Color(0.52, 0.54, 0.88), 5.5, 16.0],
		["SideAisle_RightGlow", Vector3(14.2, 6.2, -13.2), Color(0.58, 0.52, 0.86), 5.5, 16.0],
		["Bounce_CenterVioletGold", Vector3(0.0, 1.4, -0.8), Color(0.74, 0.50, 0.98), 2.2, 13.0],
		["Bounce_LeftCobaltAmber", Vector3(-6.8, 1.4, 0.2), Color(0.56, 0.52, 0.98), 1.5, 11.0],
		["Bounce_RightCobaltGold", Vector3(6.8, 1.4, 0.2), Color(0.86, 0.68, 0.54), 1.5, 11.0],
		["AltarReliquaryGlow", Vector3(0.0, 4.1, -5.2), Color(0.86, 0.62, 1.0), 1.6, 8.5],
	]:
		var ol := OmniLight3D.new()
		ol.name = sspec[0]
		ol.position = sspec[1]
		ol.light_color = sspec[2]
		ol.light_energy = sspec[3]
		ol.light_volumetric_fog_energy = 0.16
		ol.omni_range = sspec[4]
		ol.omni_attenuation = 1.4
		ol.shadow_enabled = false
		add_child(ol)

	# 5. Sanctuary ReflectionProbe for rich gilded metal & worn flagstone specular continuity
	var probe := ReflectionProbe.new()
	probe.name = "SanctuaryReflectionProbe"
	probe.position = Vector3(0.0, 7.0, -2.5)
	probe.size = Vector3(44.0, 22.0, 28.0)
	probe.intensity = 0.58
	probe.interior = true
	probe.ambient_mode = ReflectionProbe.AMBIENT_ENVIRONMENT
	add_child(probe)


func _style_imported_materials(node: Node) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		# Skip meshes that receive dedicated ShaderMaterial overrides immediately after import
		if mi.name.contains("StainedGlass") or mi.name.contains("Banner_Cloth") or mi.name.contains("ArmillaryCosmicOrb"):
			pass
		elif mi.mesh:
			for s in range(mi.mesh.get_surface_count()):
				var mat := mi.get_active_material(s)
				if mat == null:
					continue
				var mname := mat.resource_name
				if mname.begins_with("Mat_StoneWall"):
					mi.set_surface_override_material(s, _mat_stone_wall)
				elif mname.begins_with("Mat_StoneFloor"):
					mi.set_surface_override_material(s, _mat_stone_floor)
				elif mname.begins_with("Mat_StonePillar"):
					mi.set_surface_override_material(s, _mat_stone_pillar)
				elif mat is StandardMaterial3D:
					var dup := mat.duplicate() as StandardMaterial3D
					dup.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
					if dup.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA:
						dup.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
						dup.alpha_scissor_threshold = 0.45
						dup.cull_mode = BaseMaterial3D.CULL_DISABLED
					mi.set_surface_override_material(s, dup)
	for child in node.get_children():
		_style_imported_materials(child)


func _find_node_by_substr(root: Node, substr: String) -> Node:
	if root.name.contains(substr):
		return root
	for c in root.get_children():
		var found := _find_node_by_substr(c, substr)
		if found:
			return found
	return null


func _process(delta: float) -> void:
	if _armillary_outer:
		_armillary_outer.rotate_y(delta * 0.22)
	if _armillary_mid:
		_armillary_mid.rotate_x(delta * 0.34)
		_armillary_mid.rotate_z(delta * 0.16)
	if _armillary_inner:
		_armillary_inner.rotate_y(-delta * 0.48)
		_armillary_inner.rotate_x(delta * 0.25)
