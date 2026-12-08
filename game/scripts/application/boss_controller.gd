class_name BossController
extends Node3D
## Boss AI & 3-Phase Evolution Controller ('门之代行者' / Servant of the Gate)
## Phase I (100..70%): Veiled Hierarch — solemn scepter sweeps, judgment slams, astral thrusts.
## Phase II (70..35%): Revealed — 3D golden astrolabe rings + 2 orbiting cosmic eye-spheres emerge!
## Phase III (35..0%): Avatar of the Gate — full 3-ring cosmic void portal + 3 orbiting eye-orbs!

signal boss_melee_triggered(world_center: Vector3, half_extents: Vector2, damage_candles: int, parryable: bool, facing: float)
signal boss_orb_fired(spawn_pos: Vector3, target_pos: Vector3)
signal boss_damaged(hp_ratio: float, glass_damage_ratio: float, intensity: float)
signal boss_phase_changed(new_phase: int)
signal boss_defeated()

const SCENE_RINGS := preload("res://assets/models/mod_boss_astral_rings.glb")
const SCENE_ORB := preload("res://assets/models/mod_boss_eye_orb.glb")
const SHADER_ASTRAL := preload("res://shaders/astral_void.gdshader")
const SHADER_PORTAL := preload("res://shaders/astral_portal.gdshader")

const ARENA_MIN_X: float = -10.8
const ARENA_MAX_X: float = 10.8

enum State {
	IDLE,
	GLIDE,
	ATTACK_SWEEP,
	ATTACK_SLAM,
	ATTACK_THRUST,
	CAST_RIFT,
	PHASE_SHIFT,
	STAGGER,
	HURT,
	DEAD,
}

var model := BossPhaseModel.new()
var animator: PixelSpriteAnimator
var audio: GothicAudio

var state: int = State.IDLE
var facing: float = -1.0  # Starts facing left toward Hero
var _decision_timer: float = 1.15
var _ai_enabled: bool = true
var _time_sec: float = 0.0
var _attack_fired: bool = false
var _last_attack: int = -1
var _hero_ref: Node3D

# 3D Phase II / III Escalation Nodes orbiting in genuine 3D cathedral depth behind the pixel sprite!
var _rings_root: Node3D
var _ring_nodes: Array[Node3D] = []
var _void_gate_disc: MeshInstance3D
var _eye_orbs: Array[Node3D] = []
var _telegraph_light: OmniLight3D
var _telegraph_sprite: Sprite3D
var _telegraph_timer: float = 0.0
var _ring_scale_cur: float = 0.0
var _ring_scale_tgt: float = 0.0


func setup(audio_mgr: GothicAudio, hero_node: Node3D = null) -> void:
	audio = audio_mgr
	_hero_ref = hero_node

	animator = PixelSpriteAnimator.new()
	animator.name = "BossSprite"
	add_child(animator)
	animator.setup_from_dir("res://assets/sprites/boss", true, 1.08)
	animator.animation_finished.connect(_on_anim_finished)
	animator.frame_changed.connect(_on_frame_changed)

	_build_3d_astral_artifacts()
	_build_parry_telegraph_glint()
	reset_boss(Vector3(5.6, 0.0, 0.0))


func reset_boss(spawn_pos: Vector3) -> void:
	position = spawn_pos
	facing = -1.0
	state = State.IDLE
	_decision_timer = 1.25
	_attack_fired = false
	_telegraph_timer = 0.0
	model.reset(1000.0)
	_ring_scale_cur = 0.0
	_ring_scale_tgt = 0.0
	_update_phase_visuals(CombatTypes.BossPhase.VEILED, true)
	if animator:
		animator.set_facing_right(false)
		animator.play("idle", true)
	boss_damaged.emit(1.0, 0.0, 0.0)


func force_visual_phase(phase: int) -> void:
	## Useful for anim_lab / automated visual verification shots!
	model.phase = phase
	_update_phase_visuals(phase, true)


func set_ai_enabled(enabled: bool) -> void:
	_ai_enabled = enabled


func get_hurtbox_center() -> Vector3:
	return Vector3(position.x, position.y + 1.48, 0.0)


func get_hurtbox_half_extents() -> Vector2:
	return Vector2(0.72, 1.42)


func step_simulation(delta: float) -> void:
	_time_sec += delta
	_animate_3d_artifacts(delta)

	if _telegraph_timer > 0.0:
		_telegraph_timer = maxf(0.0, _telegraph_timer - delta)
		var f := clampf(_telegraph_timer / 0.28, 0.0, 1.0)
		_telegraph_light.light_energy = f * 7.5
		_telegraph_sprite.visible = f > 0.05
		_telegraph_sprite.scale = Vector3.ONE * (0.4 + (1.0 - f) * 1.1)
		_telegraph_sprite.position = Vector3(facing * 0.65, 2.35, 0.22)
	else:
		_telegraph_light.light_energy = 0.0
		_telegraph_sprite.visible = false

	if state == State.DEAD or not _ai_enabled or _hero_ref == null:
		return

	var dx := _hero_ref.position.x - position.x
	var dist := absf(dx)
	var dir_to_hero := 1.0 if dx >= 0.0 else -1.0

	match state:
		State.IDLE:
			_set_facing(dir_to_hero)
			_decision_timer -= delta
			if _decision_timer <= 0.0:
				_choose_next_action(dist)

		State.GLIDE:
			_set_facing(dir_to_hero)
			var glide_speed := 3.6 + float(model.phase - 1) * 0.75
			if dist > 2.9:
				position.x = clampf(position.x + dir_to_hero * glide_speed * delta, ARENA_MIN_X, ARENA_MAX_X)
			else:
				_choose_next_action(dist)
			_decision_timer -= delta
			if _decision_timer <= 0.0:
				_choose_next_action(dist)

		State.ATTACK_THRUST:
			# Smooth forward astral lunge during strike frames 3..5
			if animator.current_frame >= 3 and animator.current_frame <= 5:
				position.x = clampf(position.x + facing * 8.8 * delta, ARENA_MIN_X, ARENA_MAX_X)

		State.ATTACK_SWEEP:
			if animator.current_frame == 4 or animator.current_frame == 5:
				position.x = clampf(position.x + facing * 4.2 * delta, ARENA_MIN_X, ARENA_MAX_X)

		State.STAGGER, State.HURT, State.PHASE_SHIFT, State.ATTACK_SLAM, State.CAST_RIFT:
			pass


func _choose_next_action(dist: float) -> void:
	var spd := 1.0 + float(model.phase - 1) * 0.11
	_attack_fired = false

	if dist > 6.8:
		if model.phase >= CombatTypes.BossPhase.REVEALED and randf() < 0.55 and _last_attack != State.CAST_RIFT:
			_start_state(State.CAST_RIFT, "cast_rift", spd)
		else:
			state = State.GLIDE
			_decision_timer = 1.05
			animator.play("glide", false, spd)
		return

	if dist > 4.0:
		var r := randf()
		if r < 0.45 and _last_attack != State.ATTACK_THRUST:
			_start_state(State.ATTACK_THRUST, "attack_thrust", spd)
		elif model.phase >= CombatTypes.BossPhase.REVEALED and r < 0.75 and _last_attack != State.CAST_RIFT:
			_start_state(State.CAST_RIFT, "cast_rift", spd)
		else:
			state = State.GLIDE
			_decision_timer = 0.75
			animator.play("glide", false, spd)
		return

	# Close-to-mid duel range: clear, fair, parryable liturgical melee attacks!
	var pool: Array[int] = [State.ATTACK_SWEEP, State.ATTACK_SLAM, State.ATTACK_THRUST]
	if model.phase >= CombatTypes.BossPhase.GATE:
		pool.append(State.CAST_RIFT)
	var pick: int = pool[randi() % pool.size()]
	if pick == _last_attack:
		pick = pool[(pool.find(pick) + 1) % pool.size()]
	match pick:
		State.ATTACK_SWEEP:
			_start_state(State.ATTACK_SWEEP, "attack_sweep", spd)
		State.ATTACK_SLAM:
			_start_state(State.ATTACK_SLAM, "attack_slam", spd)
		State.ATTACK_THRUST:
			_start_state(State.ATTACK_THRUST, "attack_thrust", spd)
		State.CAST_RIFT:
			_start_state(State.CAST_RIFT, "cast_rift", spd)


func _start_state(st: int, anim: String, spd: float = 1.0) -> void:
	state = st
	_last_attack = st
	_attack_fired = false
	animator.play(anim, true, spd)


func receive_hit(damage: float, poise_damage: float, hit_dir: float) -> Dictionary:
	if state == State.DEAD:
		return {"actual_damage": 0.0, "defeated": false}
	var res := model.apply_hit(damage, poise_damage)
	animator.trigger_hit_flash(1.0)
	position.x = clampf(position.x + hit_dir * 0.22, ARENA_MIN_X, ARENA_MAX_X)

	var glass_dmg := model.get_glass_damage_ratio()
	var tremor := clampf(damage / 95.0, 0.35, 1.0)
	boss_damaged.emit(model.get_hp_ratio(), glass_dmg, tremor)

	if bool(res["defeated"]):
		state = State.DEAD
		_ring_scale_tgt = 0.0
		animator.play("death", true)
		if audio:
			audio.play_sfx("glass_shatter", 0.0, 0.02)
		boss_defeated.emit()
	elif bool(res["phase_changed"]):
		var np: int = int(res["new_phase"])
		state = State.PHASE_SHIFT
		_update_phase_visuals(np, false)
		animator.play("phase_shift", true)
		if audio:
			audio.play_sfx("glass_shatter", -2.5, 0.06)
			audio.play_sfx("boss_cast", -1.0, 0.04)
		boss_phase_changed.emit(np)
	elif bool(res["staggered"]):
		trigger_stagger()
	elif state in [State.IDLE, State.GLIDE]:
		state = State.HURT
		animator.play("hurt", true)
	return res


func trigger_stagger() -> void:
	## Called on poise break OR when Hero lands a Perfect Parry! Opens juicy Heavy Attack window!
	if state == State.DEAD:
		return
	state = State.STAGGER
	_attack_fired = true
	_telegraph_timer = 0.0
	animator.play("stagger", true, 0.72)


func _set_facing(dir_x: float) -> void:
	facing = 1.0 if dir_x >= 0.0 else -1.0
	if animator:
		animator.set_facing_right(facing > 0.0)


func _on_frame_changed(anim_name: String, frame_idx: int) -> void:
	# Subtle golden antique eye-glint parry cue strictly 2 frames before strike impact!
	if (anim_name == "attack_sweep" and frame_idx == 2) \
	or (anim_name == "attack_slam" and frame_idx == 2) \
	or (anim_name == "attack_thrust" and frame_idx == 1):
		_telegraph_timer = 0.28
		if audio:
			audio.play_sfx("boss_cast", -9.0, 0.14)

	if _attack_fired:
		return
	if anim_name == "attack_sweep" and frame_idx == 5:
		_attack_fired = true
		if audio:
			audio.play_sfx("swing_heavy", -3.0, 0.08)
		boss_melee_triggered.emit(Vector3(position.x + facing * 1.95, 1.32, 0.0), Vector2(1.55, 1.15), 1, true, facing)
	elif anim_name == "attack_slam" and frame_idx == 5:
		_attack_fired = true
		if audio:
			audio.play_sfx("swing_heavy", -1.5, 0.05)
		boss_melee_triggered.emit(Vector3(position.x + facing * 1.85, 1.00, 0.0), Vector2(1.65, 1.45), 1, true, facing)
	elif anim_name == "attack_thrust" and frame_idx == 4:
		_attack_fired = true
		if audio:
			audio.play_sfx("swing_light", -2.0, 0.06)
		boss_melee_triggered.emit(Vector3(position.x + facing * 2.15, 1.40, 0.0), Vector2(1.68, 0.85), 1, true, facing)
	elif anim_name == "cast_rift" and frame_idx == 6:
		_attack_fired = true
		if audio:
			audio.play_sfx("boss_cast", -2.5, 0.06)
		if _hero_ref:
			var count := 2 if model.phase == CombatTypes.BossPhase.REVEALED else 3
			for i in range(count):
				var off_y := 1.1 + float(i) * 0.72
				var sp := Vector3(position.x + facing * 0.8, off_y, 0.0)
				boss_orb_fired.emit(sp, Vector3(_hero_ref.position.x, 1.05, 0.0))


func _on_anim_finished(anim_name: String) -> void:
	if state == State.DEAD:
		return
	state = State.IDLE
	animator.play("idle", true)
	# Fair recovery pause rewarding careful positioning & heavy greatsword punishes!
	var base_cd := 0.95 - float(model.phase - 1) * 0.16
	if anim_name == "attack_slam":
		_decision_timer = base_cd + 0.42
	elif anim_name == "stagger":
		_decision_timer = 0.65
	else:
		_decision_timer = base_cd + randf_range(0.05, 0.35)


func _build_3d_astral_artifacts() -> void:
	_rings_root = Node3D.new()
	_rings_root.name = "BossAstralGate"
	_rings_root.position = Vector3(0.0, 2.34, -0.58)  # Raised cleanly above nave stone floor with real 3D depth!
	_rings_root.scale = Vector3.ZERO
	add_child(_rings_root)

	var rings_inst := SCENE_RINGS.instantiate()
	_rings_root.add_child(rings_inst)
	for i in range(3):
		var rn := _find_substr(rings_inst, "BossGateRing_%d" % i)
		if rn:
			_ring_nodes.append(rn)

	# Deep cosmic starry void portal quad emerging in Phase III (polar-UV pixel-art abyss)!
	_void_gate_disc = MeshInstance3D.new()
	_void_gate_disc.name = "VoidGatePortal"
	var quad := QuadMesh.new()
	quad.size = Vector2(3.75, 3.75)
	_void_gate_disc.mesh = quad
	_void_gate_disc.position = Vector3(0.0, 0.0, -0.22)
	var vmat := ShaderMaterial.new()
	vmat.shader = SHADER_PORTAL
	vmat.set_shader_parameter("intensity", 1.18)
	_void_gate_disc.material_override = vmat
	_void_gate_disc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_void_gate_disc.visible = false
	_rings_root.add_child(_void_gate_disc)

	# Shared cosmic starry material & golden iris for all 3 orbiting eye-spheres
	var orb_core_mat := ShaderMaterial.new()
	orb_core_mat.shader = SHADER_ASTRAL
	orb_core_mat.set_shader_parameter("intensity", 1.25)

	var orb_iris_mat := StandardMaterial3D.new()
	orb_iris_mat.albedo_color = Color(1.0, 0.80, 0.30)
	orb_iris_mat.emission_enabled = true
	orb_iris_mat.emission = Color(1.0, 0.74, 0.24)
	orb_iris_mat.emission_energy_multiplier = 2.2
	orb_iris_mat.roughness = 0.20

	# 3 Floating 3D Sculpted Cosmic Eye-Spheres (Phase II unlocks 2, Phase III unlocks all 3!)
	for i in range(3):
		var orb := SCENE_ORB.instantiate()
		orb.name = "BossEyeOrb_%d" % i
		var core_mi := _find_substr(orb, "EyeOrb_Core") as MeshInstance3D
		if core_mi:
			core_mi.material_override = orb_core_mat
		var iris_mi := _find_substr(orb, "EyeOrb_Iris") as MeshInstance3D
		if iris_mi:
			iris_mi.material_override = orb_iris_mat
		orb.visible = false
		add_child(orb)
		_eye_orbs.append(orb)


func _build_parry_telegraph_glint() -> void:
	_telegraph_light = OmniLight3D.new()
	_telegraph_light.light_color = Color(1.0, 0.82, 0.36)
	_telegraph_light.light_energy = 0.0
	_telegraph_light.omni_range = 4.2
	add_child(_telegraph_light)

	_telegraph_sprite = Sprite3D.new()
	var img := Image.create(24, 24, false, Image.FORMAT_RGBA8)
	for y in range(24):
		for x in range(24):
			var dx := (float(x) + 0.5 - 12.0) / 11.0
			var dy := (float(y) + 0.5 - 12.0) / 11.0
			var d := sqrt(dx * dx + dy * dy)
			var cross := maxf(exp(-absf(dx) * 8.0) * exp(-absf(dy) * 2.2), exp(-absf(dy) * 8.0) * exp(-absf(dx) * 2.2))
			var core := clampf(1.0 - d, 0.0, 1.0)
			var a := clampf(pow(core, 1.8) + cross * 0.75 * clampf(1.0 - d * 0.85, 0.0, 1.0), 0.0, 1.0)
			var c := Color(1.0, 0.96, 0.78, a).lerp(Color(1.0, 0.72, 0.24, a), clampf(d * 1.1, 0.0, 1.0))
			img.set_pixel(x, y, c)
	_telegraph_sprite.texture = ImageTexture.create_from_image(img)
	_telegraph_sprite.pixel_size = 0.025
	_telegraph_sprite.shaded = false
	_telegraph_sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_telegraph_sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_telegraph_sprite.visible = false
	add_child(_telegraph_sprite)


func _update_phase_visuals(phase: int, instant: bool) -> void:
	if phase == CombatTypes.BossPhase.VEILED:
		_ring_scale_tgt = 0.0
		if animator:
			animator.set_boss_emissive_boost(0.55)
		if _void_gate_disc:
			_void_gate_disc.visible = false
		for i in range(_eye_orbs.size()):
			_eye_orbs[i].visible = false
	elif phase == CombatTypes.BossPhase.REVEALED:
		_ring_scale_tgt = 0.86
		if animator:
			animator.set_boss_emissive_boost(1.05)
		if _ring_nodes.size() >= 3:
			_ring_nodes[2].visible = false
		if _void_gate_disc:
			_void_gate_disc.visible = false
		for i in range(_eye_orbs.size()):
			_eye_orbs[i].visible = (i < 2)
	else:
		_ring_scale_tgt = 1.08
		if animator:
			animator.set_boss_emissive_boost(1.45)
		for rn in _ring_nodes:
			rn.visible = true
		if _void_gate_disc:
			_void_gate_disc.visible = true
		for orb in _eye_orbs:
			orb.visible = true

	if instant and _rings_root:
		_ring_scale_cur = _ring_scale_tgt
		_rings_root.scale = Vector3.ONE * _ring_scale_cur
		_rings_root.visible = _ring_scale_cur > 0.02


func animate_artifacts_only(delta: float) -> void:
	_time_sec += delta
	_animate_3d_artifacts(delta)


func _animate_3d_artifacts(delta: float) -> void:
	if _rings_root == null:
		return
	_ring_scale_cur = lerpf(_ring_scale_cur, _ring_scale_tgt, minf(1.0, delta * 3.2))
	_rings_root.visible = _ring_scale_cur > 0.015
	_rings_root.scale = Vector3.ONE * _ring_scale_cur
	if _ring_nodes.size() >= 1:
		_ring_nodes[0].rotate_z(delta * 0.55)
		_ring_nodes[0].rotate_x(delta * 0.22)
	if _ring_nodes.size() >= 2:
		_ring_nodes[1].rotate_z(-delta * 0.38)
		_ring_nodes[1].rotate_y(delta * 0.30)
	if _ring_nodes.size() >= 3:
		_ring_nodes[2].rotate_z(delta * 0.24)

	for i in range(_eye_orbs.size()):
		var orb := _eye_orbs[i]
		if not orb.visible:
			continue
		var ang := _time_sec * (0.95 + float(i) * 0.22) + float(i) * (TAU / 3.0)
		var ox := cos(ang) * (1.55 + float(i % 2) * 0.32)
		var oy := 2.22 + sin(ang * 1.4) * 0.62
		var oz := -0.25 + sin(ang) * 0.52
		orb.position = Vector3(ox, oy, oz)
		if _hero_ref:
			# EyeOrb_Iris faces +Z in local space, so pass use_model_front=true to gaze directly at Hero!
			var target := _hero_ref.global_position.lerp(global_position + Vector3(0.0, 2.0, 6.0), 0.35) + Vector3(0.0, 1.1, 0.0)
			orb.look_at(target, Vector3.UP, true)


func _find_substr(root: Node, sub: String) -> Node:
	if root.name.contains(sub):
		return root
	for c in root.get_children():
		var f := _find_substr(c, sub)
		if f:
			return f
	return null
