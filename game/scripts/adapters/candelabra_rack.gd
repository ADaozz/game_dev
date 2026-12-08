class_name CandelabraRack
extends Node3D
## Diegetic Player HP Rack: 6 beeswax candles across two grand gothic candelabras
## (Left: Candles 0, 1, 2 | Right: Candles 3, 4, 5). Extinguish strictly left-to-right!

const TEX_FLAME := preload("res://assets/textures/candle_flame_sheet.png")

# Exact local wick tops on mod_candelabra.glb (matches model_altar_props.py!)
const LOCAL_WICK_POSITIONS: Array[Vector3] = [
	Vector3(-0.38, 2.04, 0.0),
	Vector3(0.00, 2.20, 0.0),
	Vector3(0.38, 2.04, 0.0),
]

var _flames: Array[Sprite3D] = []
var _smoke_puffs: Array[GPUParticles3D] = []
var _side_lights: Array[OmniLight3D] = []
var _lit_states: Array[bool] = [true, true, true, true, true, true]
var _shared_smoke_mesh: QuadMesh
var _time_sec: float = 0.0
var _max_candles: int = 6


func _ensure_shared_smoke_mesh() -> QuadMesh:
	if _shared_smoke_mesh != null:
		return _shared_smoke_mesh
	var img := Image.create(16, 16, false, Image.FORMAT_RGBA8)
	for y in range(16):
		for x in range(16):
			var dx := (float(x) + 0.5 - 8.0) / 7.2
			var dy := (float(y) + 0.5 - 8.0) / 7.2
			var d := clampf(sqrt(dx * dx + dy * dy), 0.0, 1.0)
			var a := pow(1.0 - d, 1.8) * 0.54
			img.set_pixel(x, y, Color(0.60, 0.56, 0.70, a))
	var tex := ImageTexture.create_from_image(img)
	var m := StandardMaterial3D.new()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = tex
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_shared_smoke_mesh = QuadMesh.new()
	_shared_smoke_mesh.size = Vector2(0.14, 0.14)
	_shared_smoke_mesh.material = m
	return _shared_smoke_mesh


func setup(left_candelabra: Node3D, right_candelabra: Node3D) -> void:
	_flames.clear()
	_smoke_puffs.clear()
	_side_lights.clear()
	_lit_states = [true, true, true, true, true, true]

	var holders: Array[Node3D] = [left_candelabra, right_candelabra]
	for h_idx in range(2):
		var holder := holders[h_idx]
		var sc := holder.scale
		for c_idx in range(3):
			var anchor := holder.global_position + LOCAL_WICK_POSITIONS[c_idx] * sc
			var flame := Sprite3D.new()
			flame.name = "CandleFlame_%d" % (h_idx * 3 + c_idx)
			flame.texture = TEX_FLAME
			flame.hframes = 8
			flame.frame = (h_idx * 3 + c_idx) % 8
			flame.pixel_size = 0.0155
			flame.position = anchor + Vector3(0.0, 0.18, 0.0)
			flame.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
			flame.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
			flame.shaded = false
			flame.modulate = Color(1.18, 1.06, 0.92, 1.0)
			add_child(flame)
			_flames.append(flame)

			var smoke := _make_extinguish_smoke(anchor + Vector3(0.0, 0.06, 0.0))
			add_child(smoke)
			_smoke_puffs.append(smoke)

		var light := OmniLight3D.new()
		light.name = "CandelabraLight_%d" % h_idx
		light.position = holder.global_position + Vector3(0.0, 2.85, 0.45)
		light.light_color = Color(1.0, 0.72, 0.38)
		light.light_energy = 4.2
		light.light_volumetric_fog_energy = 0.55
		light.omni_range = 10.5
		light.omni_attenuation = 1.3
		light.shadow_enabled = false
		add_child(light)
		_side_lights.append(light)


func _make_extinguish_smoke(pos: Vector3) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.position = pos
	p.emitting = false
	p.one_shot = true
	p.explosiveness = 0.45
	p.amount = 10
	p.lifetime = 1.35

	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0.0, 1.0, 0.0)
	pm.spread = 16.0
	pm.initial_velocity_min = 0.35
	pm.initial_velocity_max = 0.75
	pm.gravity = Vector3(0.05, 0.25, 0.0)
	pm.scale_min = 0.06
	pm.scale_max = 0.16
	pm.color = Color(0.55, 0.52, 0.62, 0.65)
	p.process_material = pm

	p.draw_pass_1 = _ensure_shared_smoke_mesh()
	return p


func set_lit_candles(lit_count: int) -> void:
	## Candles extinguish strictly left-to-right (0..5):
	## e.g. lit_count=6 -> all lit; lit_count=4 -> candles 0 & 1 snuffed out, 2..5 lit!
	var clamped := clampi(lit_count, 0, _max_candles)
	var snuffed_count := _max_candles - clamped
	for i in range(_flames.size()):
		var should_be_lit := i >= snuffed_count
		if _lit_states[i] and not should_be_lit:
			_smoke_puffs[i].restart()
			_smoke_puffs[i].emitting = true
		_lit_states[i] = should_be_lit
		_flames[i].visible = should_be_lit


func _process(delta: float) -> void:
	_time_sec += delta
	for i in range(_flames.size()):
		if _lit_states[i]:
			var frame_idx := int(floor(_time_sec * 10.0 + float(i) * 1.7)) % 8
			_flames[i].frame = frame_idx
			var scale_flicker := 0.94 + 0.09 * sin(_time_sec * 11.0 + float(i) * 2.3)
			_flames[i].scale = Vector3(scale_flicker, 0.96 + 0.08 * cos(_time_sec * 9.0 + float(i)), 1.0)

	# Update warm flanking candle light energy cleanly from active candles per candelabra!
	for side in range(_side_lights.size()):
		var lit_on_side := 0
		for j in range(3):
			if _lit_states[side * 3 + j]:
				lit_on_side += 1
		var base_e := (float(lit_on_side) / 3.0) * 2.45
		var flicker := 1.0 + 0.07 * sin(_time_sec * 9.5 + float(side) * 2.1) + 0.04 * cos(_time_sec * 16.0)
		_side_lights[side].light_energy = base_e * flicker
