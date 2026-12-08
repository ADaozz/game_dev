class_name HeroController
extends Node3D
## Player Controller ('放逐的断罪者' / The Exiled Executioner)
## Dead-Cells-inspired ultra-responsive 2.5D side-scrolling combat feel:
## coyote time, jump buffer, variable jump height, input buffering, dodge/parry cancel,
## 3-hit heavy greatsword combo, Heavy Boss-Blood Rend, Active Blood Rite, and Combat Forging!

signal attack_hitbox_triggered(attack_kind: int, world_center: Vector3, half_extents: Vector2, damage: float, poise: float, facing: float)
signal blood_rite_performed(candles_left: int)
signal vitals_changed(candles_left: int, max_candles: int)
signal forge_state_changed(forge_model: WeaponForgeModel)
signal hero_died()
signal spawn_wave_requested(wave_type: String, pos: Vector3, dir_x: float, damage: float)

enum State {
	IDLE,
	RUN_START,
	RUN,
	RUN_STOP,
	TURN,
	JUMP_RISE,
	JUMP_APEX,
	JUMP_FALL,
	LAND,
	DODGE,
	ATTACK,
	PARRY,
	BLOOD_RITE,
	HURT,
	DEAD,
}

# Arena bounds (matches monumental cathedral nave interior!)
const ARENA_MIN_X: float = -11.4
const ARENA_MAX_X: float = 11.4

# Crisp Dead Cells movement tuning (world units = meters)
const MOVE_SPEED: float = 7.4
const GROUND_ACCEL: float = 52.0
const GROUND_DECEL: float = 48.0
const AIR_ACCEL: float = 34.0
const AIR_DECEL: float = 16.0
const JUMP_VELOCITY: float = 10.6
const GRAVITY: float = 28.5
const FALL_GRAVITY_MULT: float = 1.32
const DODGE_SPEED: float = 11.8
const DODGE_DURATION: float = 0.42
const DODGE_IFRAMES: float = 0.34
const PARRY_WINDOW: float = 0.21
const COYOTE_TIME: float = 0.11
const JUMP_BUFFER_TIME: float = 0.13
const ACTION_BUFFER_TIME: float = 0.18

var vitals := FighterVitals.new()
var forge := WeaponForgeModel.new()
var animator: PixelSpriteAnimator
var audio: GothicAudio

var state: int = State.IDLE
var velocity: Vector2 = Vector2.ZERO
var facing: float = 1.0  # +1 right, -1 left
var on_ground: bool = true

var _coyote_timer: float = 0.0
var _jump_buffer: float = 0.0
var _buffered_action: String = ""
var _action_buffer_timer: float = 0.0

var _state_timer: float = 0.0
var _dodge_cooldown: float = 0.0
var _parry_active_timer: float = 0.0
var _parry_cooldown: float = 0.0
var _combo_step: int = 0
var _combo_reset_timer: float = 0.0
var _current_attack_kind: int = CombatTypes.AttackKind.LIGHT_1
var _hitbox_fired_this_swing: bool = false
var _dust_particles: GPUParticles3D
var _input_enabled: bool = true


func setup(audio_mgr: GothicAudio) -> void:
	audio = audio_mgr
	animator = PixelSpriteAnimator.new()
	animator.name = "HeroSprite"
	add_child(animator)
	animator.setup_from_dir("res://assets/sprites/hero", false, 1.05)
	animator.animation_finished.connect(_on_anim_finished)
	animator.frame_changed.connect(_on_frame_changed)

	_build_dust_particles()
	reset_hero(Vector3(-5.8, 0.0, 0.0))


func reset_hero(spawn_pos: Vector3) -> void:
	position = spawn_pos
	velocity = Vector2.ZERO
	facing = 1.0
	on_ground = true
	state = State.IDLE
	_combo_step = 0
	_combo_reset_timer = 0.0
	_dodge_cooldown = 0.0
	_parry_active_timer = 0.0
	_parry_cooldown = 0.0
	_buffered_action = ""
	_action_buffer_timer = 0.0
	vitals.reset(6)
	forge.reset(CombatTypes.RoughnessTier.MEDIUM)
	if animator:
		animator.set_facing_right(true)
		animator.play("idle", true)
	_sync_weapon_shader()
	vitals_changed.emit(vitals.current_candles, vitals.max_candles)
	forge_state_changed.emit(forge)


func set_input_enabled(enabled: bool) -> void:
	_input_enabled = enabled


func is_dodging_invuln() -> bool:
	return state == State.DODGE and _state_timer <= DODGE_IFRAMES


func is_parry_window_active() -> bool:
	return state == State.PARRY and _parry_active_timer > 0.0


func get_hurtbox_center() -> Vector3:
	return Vector3(position.x, position.y + 0.96, 0.0)


func step_simulation(delta: float) -> void:
	vitals.tick(delta)
	if _dodge_cooldown > 0.0:
		_dodge_cooldown = maxf(0.0, _dodge_cooldown - delta)
	if _parry_cooldown > 0.0:
		_parry_cooldown = maxf(0.0, _parry_cooldown - delta)
	if _parry_active_timer > 0.0:
		_parry_active_timer = maxf(0.0, _parry_active_timer - delta)
	if _combo_reset_timer > 0.0:
		_combo_reset_timer = maxf(0.0, _combo_reset_timer - delta)
		if _combo_reset_timer <= 0.0:
			_combo_step = 0
	if _jump_buffer > 0.0:
		_jump_buffer = maxf(0.0, _jump_buffer - delta)
	if _action_buffer_timer > 0.0:
		_action_buffer_timer = maxf(0.0, _action_buffer_timer - delta)
		if _action_buffer_timer <= 0.0:
			_buffered_action = ""

	if state == State.DEAD:
		_apply_gravity_and_move(delta)
		return

	var move_dir := _read_move_axis()
	_poll_action_buffers()
	_state_timer += delta

	# Coyote time tracking
	if on_ground:
		_coyote_timer = COYOTE_TIME
	else:
		_coyote_timer = maxf(0.0, _coyote_timer - delta)

	# State behavior & transitions
	match state:
		State.IDLE, State.RUN_START, State.RUN, State.RUN_STOP, State.TURN, State.LAND:
			if _try_consume_combat_action(move_dir):
				pass
			elif _jump_buffer > 0.0 and _coyote_timer > 0.0:
				_start_jump()
			else:
				_update_ground_locomotion(move_dir, delta)

		State.JUMP_RISE, State.JUMP_APEX, State.JUMP_FALL:
			if _buffered_action == "light" or _buffered_action == "heavy":
				_buffered_action = ""
				_start_attack(CombatTypes.AttackKind.AERIAL)
			elif _buffered_action == "dodge" and _dodge_cooldown <= 0.0:
				_buffered_action = ""
				_start_dodge(move_dir)
			else:
				_update_air_locomotion(move_dir, delta)

		State.DODGE:
			var speed_curve := 1.0 - smoothstep(0.55, 1.0, _state_timer / DODGE_DURATION) * 0.65
			velocity.x = facing * DODGE_SPEED * speed_curve
			if _state_timer >= DODGE_DURATION:
				_return_to_locomotion(move_dir)

		State.ATTACK:
			# Crisp friction during grounded attack lunge; air attacks retain horizontal drift
			if on_ground:
				velocity.x = move_toward(velocity.x, 0.0, 26.0 * delta)
			else:
				velocity.x = move_toward(velocity.x, move_dir * MOVE_SPEED * 0.72, AIR_ACCEL * delta)
			# Dead-Cells signature: allow dodge/parry cancel out of late attack recovery frames!
			var anim_total := animator.get_frame_count(animator.current_anim)
			var cancel_ready := animator.current_frame >= maxi(4, anim_total - 3)
			if cancel_ready and _buffered_action != "":
				if _buffered_action == "dodge" and _dodge_cooldown <= 0.0:
					_buffered_action = ""
					_start_dodge(move_dir)
				elif _buffered_action == "parry" and _parry_cooldown <= 0.0 and on_ground:
					_buffered_action = ""
					_start_parry()
				elif _buffered_action == "light" and on_ground:
					_buffered_action = ""
					_start_next_light_combo(move_dir)
				elif _buffered_action == "heavy" and on_ground:
					_buffered_action = ""
					_start_attack(CombatTypes.AttackKind.HEAVY)

		State.PARRY, State.BLOOD_RITE:
			velocity.x = move_toward(velocity.x, 0.0, 38.0 * delta)

		State.HURT:
			velocity.x = move_toward(velocity.x, 0.0, 22.0 * delta)

	# Variable jump height cut on early release
	if _input_enabled and not _is_jump_held() and velocity.y > 4.2 and state == State.JUMP_RISE:
		velocity.y *= 0.68

	var was_grounded := on_ground
	_apply_gravity_and_move(delta)

	if not was_grounded and on_ground and state in [State.JUMP_RISE, State.JUMP_APEX, State.JUMP_FALL, State.ATTACK]:
		_spawn_dust(0.85)
		if audio:
			audio.play_sfx("footstep", -5.0, 0.08)
		if state != State.ATTACK:
			state = State.LAND
			_state_timer = 0.0
			animator.play("land", true)


func _read_move_axis() -> float:
	if not _input_enabled:
		return 0.0
	var dir := 0.0
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
		dir -= 1.0
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
		dir += 1.0
	return dir


func _is_jump_held() -> bool:
	return Input.is_key_pressed(KEY_SPACE) or Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)


func handle_input_event(event: InputEvent) -> void:
	if not _input_enabled or state == State.DEAD:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_SPACE, KEY_W, KEY_UP:
				_jump_buffer = JUMP_BUFFER_TIME
			KEY_J, KEY_Z:
				_queue_action("light")
			KEY_K, KEY_X, KEY_U:
				_queue_action("heavy")
			KEY_SHIFT, KEY_C:
				_queue_action("dodge")
			KEY_L, KEY_F:
				_queue_action("parry")
			KEY_E, KEY_Q:
				_queue_action("blood_rite")
			KEY_TAB, KEY_T:
				forge.cycle_roughness()
				_sync_weapon_shader()
				forge_state_changed.emit(forge)
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			if Input.is_key_pressed(KEY_SHIFT):
				_queue_action("heavy")
			else:
				_queue_action("light")
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			_queue_action("parry")


func _queue_action(act: String) -> void:
	_buffered_action = act
	_action_buffer_timer = ACTION_BUFFER_TIME


func _poll_action_buffers() -> void:
	pass


func _try_consume_combat_action(move_dir: float) -> bool:
	if _buffered_action == "":
		return false
	match _buffered_action:
		"dodge":
			if _dodge_cooldown <= 0.0:
				_buffered_action = ""
				_start_dodge(move_dir)
				return true
		"parry":
			if _parry_cooldown <= 0.0:
				_buffered_action = ""
				_start_parry()
				return true
		"blood_rite":
			if vitals.can_pay_blood_rite():
				_buffered_action = ""
				_start_blood_rite()
				return true
			else:
				_buffered_action = ""
		"light":
			_buffered_action = ""
			_start_next_light_combo(move_dir)
			return true
		"heavy":
			_buffered_action = ""
			if absf(move_dir) > 0.1:
				_set_facing(signf(move_dir))
			_start_attack(CombatTypes.AttackKind.HEAVY)
			return true
	return false


func _update_ground_locomotion(move_dir: float, delta: float) -> void:
	if absf(move_dir) > 0.1:
		var want_dir := signf(move_dir)
		if want_dir != facing:
			_set_facing(want_dir)
			if absf(velocity.x) > 3.2:
				state = State.TURN
				_state_timer = 0.0
				animator.play("turnaround", true)
				_spawn_dust(0.55)
		velocity.x = move_toward(velocity.x, want_dir * MOVE_SPEED, GROUND_ACCEL * delta)
		if state in [State.IDLE, State.RUN_STOP, State.LAND]:
			state = State.RUN_START
			_state_timer = 0.0
			animator.play("run_start", true)
	else:
		velocity.x = move_toward(velocity.x, 0.0, GROUND_DECEL * delta)
		if state in [State.RUN, State.RUN_START] and absf(velocity.x) < MOVE_SPEED * 0.6:
			state = State.RUN_STOP
			_state_timer = 0.0
			animator.play("run_stop", true)
			_spawn_dust(0.45)
		elif state == State.IDLE:
			animator.play("idle", false)


func _update_air_locomotion(move_dir: float, delta: float) -> void:
	if absf(move_dir) > 0.1:
		_set_facing(signf(move_dir))
		velocity.x = move_toward(velocity.x, move_dir * MOVE_SPEED, AIR_ACCEL * delta)
	else:
		velocity.x = move_toward(velocity.x, 0.0, AIR_DECEL * delta)

	if velocity.y > 2.2:
		if state != State.JUMP_RISE:
			state = State.JUMP_RISE
			animator.play("jump_rise", false)
	elif absf(velocity.y) <= 2.2:
		if state != State.JUMP_APEX:
			state = State.JUMP_APEX
			animator.play("jump_apex", false)
	else:
		if state != State.JUMP_FALL:
			state = State.JUMP_FALL
			animator.play("jump_fall", false)


func _start_jump() -> void:
	_jump_buffer = 0.0
	_coyote_timer = 0.0
	on_ground = false
	velocity.y = JUMP_VELOCITY
	state = State.JUMP_RISE
	_state_timer = 0.0
	animator.play("jump_rise", true)
	_spawn_dust(0.75)
	if audio:
		audio.play_sfx("footstep", -6.0, 0.12)


func _start_dodge(move_dir: float) -> void:
	if absf(move_dir) > 0.1:
		_set_facing(signf(move_dir))
	state = State.DODGE
	_state_timer = 0.0
	_dodge_cooldown = 0.56
	velocity.x = facing * DODGE_SPEED
	animator.play("dodge_roll", true)
	_spawn_dust(0.95)
	if audio:
		audio.play_sfx("dodge", -4.0, 0.08)


func _start_parry() -> void:
	state = State.PARRY
	_state_timer = 0.0
	_parry_active_timer = PARRY_WINDOW
	_parry_cooldown = 0.42
	animator.play("parry_guard", true)
	if audio:
		audio.play_sfx("swing_light", -9.0, 0.15)


func _start_blood_rite() -> void:
	if not vitals.pay_blood_rite():
		return
	state = State.BLOOD_RITE
	_state_timer = 0.0
	forge.apply_active_blood_rite()
	animator.play("blood_rite", true)
	_sync_weapon_shader()
	vitals_changed.emit(vitals.current_candles, vitals.max_candles)
	forge_state_changed.emit(forge)
	blood_rite_performed.emit(vitals.current_candles)
	if audio:
		audio.play_sfx("blood_rite", -2.5, 0.04)
		audio.play_sfx("candle_snuff", -6.0, 0.05)


func _start_next_light_combo(move_dir: float) -> void:
	if absf(move_dir) > 0.1:
		_set_facing(signf(move_dir))
	var kind := CombatTypes.AttackKind.LIGHT_1
	if _combo_step == 1:
		kind = CombatTypes.AttackKind.LIGHT_2
	elif _combo_step >= 2:
		kind = CombatTypes.AttackKind.LIGHT_3
	_combo_step = (_combo_step + 1) % 3
	_combo_reset_timer = 0.92
	_start_attack(kind)


func _start_attack(kind: int) -> void:
	state = State.ATTACK
	_state_timer = 0.0
	_current_attack_kind = kind
	_hitbox_fired_this_swing = false
	var speed_mult: float = forge.compute_combat_multipliers()["speed_mult"]

	match kind:
		CombatTypes.AttackKind.LIGHT_1:
			velocity.x = facing * 3.8
			animator.play("attack_light_1", true, speed_mult)
			if audio:
				audio.play_sfx("swing_light", -3.0, 0.06)
		CombatTypes.AttackKind.LIGHT_2:
			velocity.x = facing * 4.4
			animator.play("attack_light_2", true, speed_mult)
			if audio:
				audio.play_sfx("swing_light", -2.5, 0.08)
		CombatTypes.AttackKind.LIGHT_3:
			velocity.x = facing * 5.2
			animator.play("attack_light_3", true, speed_mult)
			if audio:
				audio.play_sfx("swing_heavy", -2.0, 0.05)
		CombatTypes.AttackKind.HEAVY:
			velocity.x = facing * 6.4
			animator.play("attack_heavy", true, speed_mult)
			if audio:
				audio.play_sfx("swing_heavy", -1.2, 0.04)
		CombatTypes.AttackKind.AERIAL:
			animator.play("attack_air", true, speed_mult)
			if audio:
				audio.play_sfx("swing_light", -2.8, 0.10)


func on_parry_success() -> CombatTypes.ForgeResult:
	## Called by CombatDirector when a Boss strike intersects Hero's crisp parry window!
	_parry_active_timer = 0.0
	_parry_cooldown = 0.10
	animator.trigger_parry_flash(1.0)
	var result := forge.trigger_perfect_parry_forge()
	_sync_weapon_shader()
	forge_state_changed.emit(forge)
	return result


func on_hit_boss_confirmed(attack_kind: int) -> void:
	## Harvest Boss astral blood ONLY on special strikes (Heavy Rend / Aerial Cleave)!
	var gained := forge.apply_boss_blood_from_special_attack(attack_kind)
	if gained > 0.0:
		_sync_weapon_shader()
		forge_state_changed.emit(forge)


func take_damage(candles: int, knockback_dir: float) -> int:
	if state == State.DEAD or is_dodging_invuln():
		return 0
	var actual := vitals.apply_damage(candles, 0.92)
	if actual <= 0:
		return 0
	# Passive Player Blood attaches to greatsword on taking damage!
	forge.apply_passive_hurt_blood(actual)
	_sync_weapon_shader()
	animator.trigger_hit_flash(1.0)
	vitals_changed.emit(vitals.current_candles, vitals.max_candles)
	forge_state_changed.emit(forge)
	if audio:
		audio.play_sfx("hit", -1.5, 0.06)
		audio.play_sfx("candle_snuff", -3.0, 0.05)

	velocity.x = knockback_dir * 6.2
	velocity.y = 2.4
	on_ground = false

	if not vitals.is_alive():
		state = State.DEAD
		animator.play("death", true)
		hero_died.emit()
	else:
		state = State.HURT
		_state_timer = 0.0
		animator.play("hurt", true)
	return actual


func _apply_gravity_and_move(delta: float) -> void:
	var g := GRAVITY * (FALL_GRAVITY_MULT if velocity.y < 0.0 else 1.0)
	velocity.y -= g * delta
	position.x = clampf(position.x + velocity.x * delta, ARENA_MIN_X, ARENA_MAX_X)
	position.y += velocity.y * delta
	if position.y <= 0.0:
		position.y = 0.0
		velocity.y = 0.0
		on_ground = true
	else:
		on_ground = false


func _set_facing(dir_x: float) -> void:
	facing = 1.0 if dir_x >= 0.0 else -1.0
	if animator:
		animator.set_facing_right(facing > 0.0)


func _return_to_locomotion(move_dir: float) -> void:
	if not on_ground:
		state = State.JUMP_FALL
		animator.play("jump_fall", true)
	elif absf(move_dir) > 0.1:
		_set_facing(signf(move_dir))
		state = State.RUN
		animator.play("run_loop", true)
	else:
		state = State.IDLE
		animator.play("idle", true)


func _on_frame_changed(anim_name: String, frame_idx: int) -> void:
	# Grounded stone footsteps strictly on real foot-contact frames (#0 and #4 of run_loop!)
	if anim_name == "run_loop" and (frame_idx == 0 or frame_idx == 4) and on_ground:
		_spawn_dust(0.32)
		if audio:
			audio.play_sfx("footstep", -10.5, 0.12)

	# Frame-exact greatsword active hitboxes synchronized to peak swing animations!
	if state == State.ATTACK and not _hitbox_fired_this_swing:
		var fire := false
		var base_dmg := 55.0
		var base_poise := 24.0
		var reach_x := 1.45
		var half_ext := Vector2(1.25, 1.05)

		if anim_name == "attack_light_1" and frame_idx == 3:
			fire = true; base_dmg = 58.0; base_poise = 24.0; reach_x = 1.40; half_ext = Vector2(1.22, 1.15)
		elif anim_name == "attack_light_2" and frame_idx == 3:
			fire = true; base_dmg = 64.0; base_poise = 28.0; reach_x = 1.50; half_ext = Vector2(1.30, 1.05)
		elif anim_name == "attack_light_3" and frame_idx == 4:
			fire = true; base_dmg = 98.0; base_poise = 48.0; reach_x = 1.65; half_ext = Vector2(1.42, 1.25)
			_spawn_dust(1.1)
		elif anim_name == "attack_heavy" and frame_idx == 5:
			fire = true; base_dmg = 122.0; base_poise = 62.0; reach_x = 1.85; half_ext = Vector2(1.52, 1.10)
			_spawn_dust(0.9)
		elif anim_name == "attack_air" and frame_idx == 2:
			fire = true; base_dmg = 74.0; base_poise = 34.0; reach_x = 1.42; half_ext = Vector2(1.32, 1.28)

		if fire:
			_hitbox_fired_this_swing = true
			var mults := forge.consume_blood_on_attack(_current_attack_kind)
			if bool(mults["heal_candle"]):
				var healed := vitals.heal_candles(1)
				if healed > 0:
					vitals_changed.emit(vitals.current_candles, vitals.max_candles)
			_sync_weapon_shader()
			forge_state_changed.emit(forge)

			var dmg := base_dmg * float(mults["damage_mult"])
			var poise := base_poise * float(mults["poise_mult"])
			var center := Vector3(position.x + facing * reach_x, position.y + 1.05, 0.0)
			attack_hitbox_triggered.emit(_current_attack_kind, center, half_ext, dmg, poise, facing)

			# Trigger permanent Combat Forging signature wave attacks!
			if anim_name == "attack_light_3" and forge.has_crimson_cleave_unlocked():
				spawn_wave_requested.emit("crimson", Vector3(position.x + facing * 1.4, 0.65, 0.0), facing, dmg * 0.48)
			elif anim_name == "attack_heavy" and forge.has_astral_rift_unlocked():
				spawn_wave_requested.emit("astral", Vector3(position.x + facing * 1.5, 1.05, 0.0), facing, dmg * 0.52)


func _on_anim_finished(anim_name: String) -> void:
	if state == State.DEAD:
		return
	var move_dir := _read_move_axis()
	match anim_name:
		"run_start", "turnaround":
			if absf(move_dir) > 0.1:
				state = State.RUN
				animator.play("run_loop", true)
			else:
				state = State.IDLE
				animator.play("idle", true)
		"run_stop", "land", "hurt", "parry_guard", "blood_rite", \
		"attack_light_1", "attack_light_2", "attack_light_3", "attack_heavy", "attack_air":
			_return_to_locomotion(move_dir)


func _sync_weapon_shader() -> void:
	if animator == null:
		return
	animator.set_weapon_forge_visuals(
		forge.roughness,
		forge.player_blood / WeaponForgeModel.MAX_BLOOD_CAPACITY,
		forge.boss_blood / WeaponForgeModel.MAX_BLOOD_CAPACITY,
		forge.forge_tier,
		forge.forge_path
	)


func _build_dust_particles() -> void:
	_dust_particles = GPUParticles3D.new()
	_dust_particles.emitting = false
	_dust_particles.one_shot = true
	_dust_particles.explosiveness = 0.85
	_dust_particles.amount = 8
	_dust_particles.lifetime = 0.42

	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0.0, 0.6, 0.0)
	pm.spread = 52.0
	pm.initial_velocity_min = 0.8
	pm.initial_velocity_max = 2.0
	pm.gravity = Vector3(0.0, -1.2, 0.0)
	pm.scale_min = 0.08
	pm.scale_max = 0.18
	pm.color = Color(0.62, 0.58, 0.72, 0.45)
	_dust_particles.process_material = pm

	var quad := QuadMesh.new()
	quad.size = Vector2(0.18, 0.18)
	var m := StandardMaterial3D.new()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.vertex_color_use_as_albedo = true
	var gt := GradientTexture2D.new()
	gt.width = 16; gt.height = 16
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(0.95, 0.5)
	var g := Gradient.new()
	g.set_color(0, Color(0.68, 0.64, 0.78, 0.55))
	g.set_color(1, Color(0.50, 0.46, 0.62, 0.0))
	gt.gradient = g
	m.albedo_texture = gt
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	quad.material = m
	_dust_particles.draw_pass_1 = quad
	_dust_particles.material_override = m
	add_child(_dust_particles)


func _spawn_dust(intensity: float) -> void:
	if _dust_particles == null:
		return
	_dust_particles.position = Vector3(-facing * 0.18, 0.08, 0.05)
	_dust_particles.scale = Vector3.ONE * clampf(intensity, 0.4, 1.3)
	_dust_particles.restart()
	_dust_particles.emitting = true
