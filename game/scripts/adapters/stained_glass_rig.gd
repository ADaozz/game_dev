class_name StainedGlassRig
extends Node3D
## Drives the triptych Gothic stained glass shaders, real-time SpotLight3D colored floor
## projections (via dynamic ImageTexture cookie compositing — zero ViewportTexture errors!),
## Boss-HP progressive cracking/shattering, and natural daylight reveal.

const SHADER_GLASS := preload("res://shaders/stained_glass.gdshader")
const TEX_GLASS_CENTER := preload("res://assets/textures/stained_glass_center.png")
const TEX_GLASS_LEFT := preload("res://assets/textures/stained_glass_left.png")
const TEX_GLASS_RIGHT := preload("res://assets/textures/stained_glass_right.png")
const TEX_COOKIE_CENTER := preload("res://assets/textures/stained_glass_center_cookie.png")
const TEX_COOKIE_LEFT := preload("res://assets/textures/stained_glass_left_cookie.png")
const TEX_COOKIE_RIGHT := preload("res://assets/textures/stained_glass_right_cookie.png")
const TEX_FRACTURE := preload("res://assets/textures/stained_glass_fracture.png")

var _mat_center: ShaderMaterial
var _mat_left: ShaderMaterial
var _mat_right: ShaderMaterial

var _spot_center: SpotLight3D
var _spot_left: SpotLight3D
var _spot_right: SpotLight3D
var _daylight_reveal_spot: SpotLight3D
var _shard_particles: GPUParticles3D

var _base_cookie_img: Image
var _fracture_img: Image
var _dynamic_cookie_tex: ImageTexture
var _last_cookie_bucket: int = -1

var _damage_amount: float = 0.0
var _tremor_amount: float = 0.0
var _time_sec: float = 0.0
var _last_shatter_stage: int = 0


func setup(center_mesh: MeshInstance3D, left_mesh: MeshInstance3D, right_mesh: MeshInstance3D) -> void:
	_mat_center = _make_glass_mat(TEX_GLASS_CENTER, 1.32)
	_mat_left = _make_glass_mat(TEX_GLASS_LEFT, 1.18)
	_mat_right = _make_glass_mat(TEX_GLASS_RIGHT, 1.18)

	for pair in [[center_mesh, _mat_center], [left_mesh, _mat_left], [right_mesh, _mat_right]]:
		var m: MeshInstance3D = pair[0]
		if m:
			m.material_override = pair[1]
			# Allow external projector lights to pass cleanly through glass while stone tracery & piers cast shadows
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	_prepare_dynamic_cookie_images()
	_build_projectors()
	_build_shard_burst_particles()
	set_damage_ratio(0.0, false)


func _make_glass_mat(tex: Texture2D, strength: float) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = SHADER_GLASS
	mat.set_shader_parameter("glass_albedo", tex)
	mat.set_shader_parameter("fracture_map", TEX_FRACTURE)
	mat.set_shader_parameter("backlight_strength", strength)
	mat.set_shader_parameter("damage_amount", 0.0)
	mat.set_shader_parameter("tremor_amount", 0.0)
	return mat


func _prepare_dynamic_cookie_images() -> void:
	# Work at 256x256 for crisp floor projection and instantaneous real-time shatter recompositing (~2ms!)
	_base_cookie_img = TEX_COOKIE_CENTER.get_image().duplicate()
	if _base_cookie_img.is_compressed():
		_base_cookie_img.decompress()
	_base_cookie_img.resize(256, 256, Image.INTERPOLATE_BILINEAR)
	_base_cookie_img.convert(Image.FORMAT_RGB8)

	_fracture_img = TEX_FRACTURE.get_image().duplicate()
	if _fracture_img.is_compressed():
		_fracture_img.decompress()
	_fracture_img.resize(128, 256, Image.INTERPOLATE_NEAREST)
	_fracture_img.convert(Image.FORMAT_RGB8)

	_dynamic_cookie_tex = ImageTexture.create_from_image(_base_cookie_img)


func _rebuild_center_cookie_for_damage(damage: float) -> void:
	if _base_cookie_img == null or _fracture_img == null:
		return
	var bucket := int(round(clampf(damage, 0.0, 1.0) * 16.0))
	if bucket == _last_cookie_bucket:
		return
	_last_cookie_bucket = bucket

	var out_img: Image = _base_cookie_img.duplicate()
	if damage > 0.01:
		var daylight := Color(0.95, 0.98, 1.0)
		for y in range(256):
			for x in range(64, 192):
				var base_c := _base_cookie_img.get_pixel(x, y)
				var lum := maxf(base_c.r, maxf(base_c.g, base_c.b))
				if lum < 0.03:
					continue
				var frac_c := _fracture_img.get_pixel(x - 64, y)
				var cell_order := frac_c.r
				var crack_dist := frac_c.g
				if cell_order < damage:
					# Broken glass pane -> pure natural pale daylight hits the floor!
					var mask := clampf((lum - 0.03) * 8.0, 0.0, 1.0)
					out_img.set_pixel(x, y, base_c.lerp(daylight, mask))
				elif cell_order < damage + 0.24 and crack_dist < 0.14:
					# Hairline daylight leak along cracked seams
					out_img.set_pixel(x, y, base_c.lerp(daylight, 0.55))

	_dynamic_cookie_tex.update(out_img)


func _build_projectors() -> void:
	# Monumental Center Stained Glass Projector — casts vast jewel-toned mosaic across the cathedral nave!
	_spot_center = SpotLight3D.new()
	_spot_center.name = "Projector_CenterGlass"
	_spot_center.position = Vector3(0.0, 10.6, -16.8)
	_spot_center.rotation_degrees = Vector3(-31.0, 180.0, 0.0)
	_spot_center.light_color = Color(1.0, 0.96, 0.94)
	_spot_center.light_energy = 26.0
	_spot_center.light_indirect_energy = 2.0
	_spot_center.light_volumetric_fog_energy = 0.34
	_spot_center.light_projector = _dynamic_cookie_tex
	_spot_center.shadow_enabled = true
	_spot_center.shadow_bias = 0.06
	_spot_center.shadow_blur = 1.4
	_spot_center.spot_range = 38.0
	_spot_center.spot_angle = 32.0
	_spot_center.spot_attenuation = 0.62
	add_child(_spot_center)

	# Monumental Left Lancet Projector
	_spot_left = SpotLight3D.new()
	_spot_left.name = "Projector_LeftGlass"
	_spot_left.position = Vector3(-6.80, 9.0, -16.4)
	_spot_left.rotation_degrees = Vector3(-29.5, 180.0, 0.0)
	_spot_left.light_color = Color(0.98, 0.95, 1.0)
	_spot_left.light_energy = 21.0
	_spot_left.light_indirect_energy = 1.6
	_spot_left.light_volumetric_fog_energy = 0.28
	_spot_left.light_projector = TEX_COOKIE_LEFT
	_spot_left.shadow_enabled = true
	_spot_left.shadow_bias = 0.06
	_spot_left.shadow_blur = 1.4
	_spot_left.spot_range = 35.0
	_spot_left.spot_angle = 26.0
	_spot_left.spot_attenuation = 0.66
	add_child(_spot_left)

	# Monumental Right Lancet Projector
	_spot_right = SpotLight3D.new()
	_spot_right.name = "Projector_RightGlass"
	_spot_right.position = Vector3(6.80, 9.0, -16.4)
	_spot_right.rotation_degrees = Vector3(-29.5, 180.0, 0.0)
	_spot_right.light_color = Color(0.98, 0.95, 1.0)
	_spot_right.light_energy = 21.0
	_spot_right.light_indirect_energy = 1.6
	_spot_right.light_volumetric_fog_energy = 0.28
	_spot_right.light_projector = TEX_COOKIE_RIGHT
	_spot_right.shadow_enabled = true
	_spot_right.shadow_bias = 0.06
	_spot_right.shadow_blur = 1.4
	_spot_right.spot_range = 35.0
	_spot_right.spot_angle = 26.0
	_spot_right.spot_attenuation = 0.66
	add_child(_spot_right)

	# Restrained cool daylight shaft entering ONLY as central stained glass shatters!
	_daylight_reveal_spot = SpotLight3D.new()
	_daylight_reveal_spot.name = "Projector_DaylightReveal"
	_daylight_reveal_spot.position = Vector3(0.0, 11.2, -16.0)
	_daylight_reveal_spot.rotation_degrees = Vector3(-32.5, 180.0, 0.0)
	_daylight_reveal_spot.light_color = Color(0.88, 0.92, 1.0)
	_daylight_reveal_spot.light_energy = 0.0
	_daylight_reveal_spot.light_volumetric_fog_energy = 1.25
	_daylight_reveal_spot.shadow_enabled = true
	_daylight_reveal_spot.spot_range = 36.0
	_daylight_reveal_spot.spot_angle = 24.0
	_daylight_reveal_spot.spot_attenuation = 0.80
	add_child(_daylight_reveal_spot)


func _build_shard_burst_particles() -> void:
	_shard_particles = GPUParticles3D.new()
	_shard_particles.name = "GlassShardParticles"
	_shard_particles.position = Vector3(0.0, 8.6, -10.4)
	_shard_particles.emitting = false
	_shard_particles.one_shot = true
	_shard_particles.explosiveness = 0.88
	_shard_particles.amount = 56
	_shard_particles.lifetime = 1.95

	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(2.4, 4.4, 0.20)
	pm.direction = Vector3(0.0, -0.2, 1.0)
	pm.spread = 38.0
	pm.initial_velocity_min = 1.4
	pm.initial_velocity_max = 4.2
	pm.gravity = Vector3(0.0, -9.8, 0.0)
	pm.angular_velocity_min = -180.0
	pm.angular_velocity_max = 180.0
	pm.scale_min = 0.08
	pm.scale_max = 0.22
	pm.color = Color(0.75, 0.52, 0.98, 0.95)
	_shard_particles.process_material = pm

	var shard_mesh := PrismMesh.new()
	shard_mesh.size = Vector3(0.24, 0.34, 0.04)
	var smat := StandardMaterial3D.new()
	smat.albedo_color = Color(0.72, 0.56, 0.98)
	smat.emission_enabled = true
	smat.emission = Color(0.82, 0.65, 1.0)
	smat.emission_energy_multiplier = 1.0
	smat.roughness = 0.15
	shard_mesh.material = smat
	_shard_particles.draw_pass_1 = shard_mesh
	add_child(_shard_particles)


func trigger_hit_tremor(intensity: float = 0.85) -> void:
	_tremor_amount = clampf(maxf(_tremor_amount, intensity), 0.0, 1.0)


func set_damage_ratio(ratio: float, emit_burst: bool = true) -> void:
	_damage_amount = clampf(ratio, 0.0, 1.02)
	if _mat_center:
		_mat_center.set_shader_parameter("damage_amount", _damage_amount)
	_rebuild_center_cookie_for_damage(_damage_amount)

	if _daylight_reveal_spot:
		_daylight_reveal_spot.light_energy = lerpf(0.0, 14.0, pow(clampf(_damage_amount, 0.0, 1.0), 1.35))
	if _spot_center:
		_spot_center.light_energy = lerpf(26.0, 30.0, clampf(_damage_amount, 0.0, 1.0))

	var stage := int(floor(_damage_amount * 5.0))
	if emit_burst and stage > _last_shatter_stage and _shard_particles:
		_shard_particles.restart()
		_shard_particles.emitting = true
	_last_shatter_stage = stage


func _process(delta: float) -> void:
	_time_sec += delta
	if _tremor_amount > 0.001:
		_tremor_amount = maxf(0.0, _tremor_amount - delta * 3.2)
	if _mat_center:
		_mat_center.set_shader_parameter("tremor_amount", _tremor_amount)
		_mat_center.set_shader_parameter("time_sec", _time_sec)
