class_name CameraRig
extends Camera3D
## Monumental HD-2D side-scrolling cathedral camera.
## Preserves majestic symmetry of the triptych stained glass & 6 diegetic candelabras
## while gently tracking combat center-of-gravity with subtle deadzone & crisp hit-shake!

@export var base_y: float = 5.10
@export var base_z: float = 22.8
@export var min_x: float = -3.8
@export var max_x: float = 3.8
@export var follow_smooth: float = 3.8
@export var base_pitch_deg: float = 2.4

var _trauma: float = 0.0
var _shake_time: float = 0.0
var _target_x: float = 0.0
var _target_z: float = 22.8


func _ready() -> void:
	fov = 40.0
	near = 0.1
	far = 160.0
	position = Vector3(0.0, base_y, base_z)
	rotation_degrees = Vector3(base_pitch_deg, 0.0, 0.0)


func add_trauma(amount: float) -> void:
	_trauma = clampf(_trauma + amount, 0.0, 1.0)


func track_fighters(hero_pos: Vector3, boss_pos: Vector3, hero_facing: float, boss_alive: bool, delta: float) -> void:
	var focus_x := hero_pos.x * 0.42
	if boss_alive:
		var mid_x := (hero_pos.x * 0.58 + boss_pos.x * 0.42)
		focus_x = mid_x * 0.40 + hero_facing * 0.35
		var sep := absf(hero_pos.x - boss_pos.x)
		# Gently pull slightly back during wide duel exchanges, subtly tighten in close quarters
		_target_z = clampf(base_z - 1.2 + sep * 0.14, base_z - 1.5, base_z + 1.4)
	else:
		_target_z = base_z

	_target_x = clampf(focus_x, min_x, max_x)
	position.x = lerpf(position.x, _target_x, minf(1.0, delta * follow_smooth))
	position.z = lerpf(position.z, _target_z, minf(1.0, delta * 2.4))

	# Restrained quadratic impact shake (never nauseating!)
	var ox := 0.0
	var oy := 0.0
	if _trauma > 0.001:
		_shake_time += delta * 58.0
		var mag := _trauma * _trauma * 0.28
		ox = sin(_shake_time * 1.3) * mag
		oy = cos(_shake_time * 1.9) * mag * 0.8
		_trauma = maxf(0.0, _trauma - delta * 2.8)

	position.y = base_y + oy
	rotation_degrees = Vector3(base_pitch_deg, -position.x * 0.28, ox * 0.8)
