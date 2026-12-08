class_name CombatDirector
extends Node3D
## Orchestrates real-time combat resolution between Hero & Boss:
## AABB hitbox/hurtbox intersection, Perfect Parry -> Combat Forging trigger,
## visceral hit-stop freeze frames, forging anvil spark showers, forged blade wave projectiles,
## Boss cosmic eye projectiles, and diegetic sanctuary feedback!

signal combat_event_logged(message: String, accent_color: Color)

var hero: HeroController
var boss: BossController
var sanctuary: CathedralAssembler
var camera: CameraRig
var audio: GothicAudio

var hitstop_timer: float = 0.0
var _projectiles: Array[Dictionary] = []
var _forge_sparks: GPUParticles3D
var _hit_sparks: GPUParticles3D
var _flash_light: OmniLight3D
var _flash_energy: float = 0.0


func setup(p_hero: HeroController, p_boss: BossController, p_sanctuary: CathedralAssembler, p_camera: CameraRig, p_audio: GothicAudio) -> void:
	hero = p_hero
	boss = p_boss
	sanctuary = p_sanctuary
	camera = p_camera
	audio = p_audio

	hero.attack_hitbox_triggered.connect(_on_hero_attack_hitbox)
	hero.spawn_wave_requested.connect(_on_hero_spawn_wave)
	hero.vitals_changed.connect(_on_hero_vitals_changed)

	boss.boss_melee_triggered.connect(_on_boss_melee)
	boss.boss_orb_fired.connect(_on_boss_orb_fired)
	boss.boss_damaged.connect(_on_boss_damaged)
	boss.boss_phase_changed.connect(_on_boss_phase_changed)

	_build_vfx()


func clear_projectiles() -> void:
	for p in _projectiles:
		if is_instance_valid(p["node"]):
			p["node"].queue_free()
	_projectiles.clear()
	hitstop_timer = 0.0


func step(delta: float) -> void:
	if _flash_energy > 0.05:
		_flash_energy = maxf(0.0, _flash_energy - delta * 28.0)
		_flash_light.light_energy = _flash_energy
	else:
		_flash_light.light_energy = 0.0

	if hitstop_timer > 0.0:
		hitstop_timer = maxf(0.0, hitstop_timer - delta)
		# Still let camera settle subtly during hit-stop!
		camera.track_fighters(hero.position, boss.position, hero.facing, boss.model.is_alive(), delta * 0.25)
		return

	hero.step_simulation(delta)
	boss.step_simulation(delta)
	_step_projectiles(delta)
	camera.track_fighters(hero.position, boss.position, hero.facing, boss.model.is_alive(), delta)


func _aabb_overlap(c1: Vector3, e1: Vector2, c2: Vector3, e2: Vector2) -> bool:
	return absf(c1.x - c2.x) <= (e1.x + e2.x) and absf(c1.y - c2.y) <= (e1.y + e2.y)


func _on_hero_attack_hitbox(attack_kind: int, center: Vector3, half_ext: Vector2, damage: float, poise: float, facing: float) -> void:
	if not boss.model.is_alive():
		return
	if not _aabb_overlap(center, half_ext, boss.get_hurtbox_center(), boss.get_hurtbox_half_extents()):
		return

	var res := boss.receive_hit(damage, poise, facing)
	if float(res["actual_damage"]) <= 0.0:
		return

	hero.on_hit_boss_confirmed(attack_kind)
	var is_heavy := attack_kind in [CombatTypes.AttackKind.HEAVY, CombatTypes.AttackKind.LIGHT_3]
	hitstop_timer = 0.072 if is_heavy else 0.042
	camera.add_trauma(0.46 if is_heavy else 0.24)

	var impact_pt := Vector3((center.x + boss.position.x) * 0.5, center.y, 0.25)
	_spawn_hit_sparks(impact_pt, Color(0.76, 0.42, 0.96) if attack_kind == CombatTypes.AttackKind.HEAVY else Color(1.0, 0.86, 0.62))
	if audio:
		audio.play_sfx("hit", -1.5 if is_heavy else -3.5, 0.07)
		if randf() < 0.55 or is_heavy:
			audio.play_sfx("glass_crack", -8.0, 0.14)


func _on_boss_melee(center: Vector3, half_ext: Vector2, damage_candles: int, parryable: bool, facing: float) -> void:
	if not hero.vitals.is_alive():
		return
	if not _aabb_overlap(center, half_ext, hero.get_hurtbox_center(), Vector2(0.48, 0.92)):
		return

	# Check Hero's crisp Perfect Parry window FIRST -> Combat Forging!!
	if parryable and hero.is_parry_window_active():
		_execute_perfect_parry(Vector3(hero.position.x + hero.facing * 0.62, hero.position.y + 1.18, 0.28), true)
		return

	var dealt := hero.take_damage(damage_candles, facing)
	if dealt > 0:
		hitstop_timer = 0.068
		camera.add_trauma(0.55)
		_spawn_hit_sparks(hero.get_hurtbox_center() + Vector3(0, 0, 0.25), Color(0.85, 0.14, 0.20))


func _execute_perfect_parry(spark_pos: Vector3, stagger_boss: bool) -> void:
	var forge_res := hero.on_parry_success()
	if stagger_boss:
		boss.trigger_stagger()
	hitstop_timer = 0.135 if forge_res.forged else 0.095
	camera.add_trauma(0.68 if forge_res.forged else 0.40)

	var col := Color(1.0, 0.84, 0.42)
	if forge_res.forged:
		match forge_res.path:
			CombatTypes.ForgePath.CRIMSON:
				col = Color(1.0, 0.26, 0.22)
				combat_event_logged.emit("FORGED · JUDGMENT BLOODIRON [T%d]" % forge_res.new_tier, col)
			CombatTypes.ForgePath.ASTRAL:
				col = Color(0.76, 0.54, 1.0)
				combat_event_logged.emit("FORGED · STAR-RENDING EDGE [T%d]" % forge_res.new_tier, col)
			CombatTypes.ForgePath.COVENANT:
				col = Color(1.0, 0.78, 0.36)
				combat_event_logged.emit("FORGED · PROFANE COVENANT [T%d]" % forge_res.new_tier, col)
	else:
		combat_event_logged.emit("PERFECT PARRY", col)

	_forge_sparks.position = spark_pos
	(_forge_sparks.process_material as ParticleProcessMaterial).color = col
	_forge_sparks.restart()
	_forge_sparks.emitting = true

	_flash_light.position = spark_pos + Vector3(0, 0, 0.6)
	_flash_light.light_color = col
	_flash_energy = 14.0 if forge_res.forged else 8.5
	if audio:
		audio.play_sfx("parry_forge", -0.5 if forge_res.forged else -3.5, 0.04)


func _on_hero_spawn_wave(wave_type: String, pos: Vector3, dir_x: float, damage: float) -> void:
	var node := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.45, 1.45, 0.14) if wave_type == "astral" else Vector3(0.85, 0.58, 0.18)
	var m := StandardMaterial3D.new()
	var col := Color(0.76, 0.50, 1.0) if wave_type == "astral" else Color(0.95, 0.18, 0.22)
	m.albedo_color = col
	m.emission_enabled = true
	m.emission = col
	m.emission_energy_multiplier = 2.6
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	box.material = m
	node.mesh = box
	node.material_override = m
	node.position = pos
	add_child(node)
	_projectiles.append({
		"node": node, "owner": "hero", "vel": Vector2(dir_x * 14.5, 0.0),
		"life": 0.95, "damage": damage, "radius": Vector2(0.55, 0.85),
	})


func _on_boss_orb_fired(spawn_pos: Vector3, target_pos: Vector3) -> void:
	var node := MeshInstance3D.new()
	var sph := SphereMesh.new()
	sph.radius = 0.22; sph.height = 0.44; sph.radial_segments = 12; sph.rings = 8
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.72, 0.42, 1.0)
	m.emission_enabled = true
	m.emission = Color(0.86, 0.58, 1.0)
	m.emission_energy_multiplier = 2.4
	sph.material = m
	node.mesh = sph
	node.material_override = m
	node.position = spawn_pos
	add_child(node)

	var dir := Vector2(target_pos.x - spawn_pos.x, target_pos.y - spawn_pos.y).normalized()
	_projectiles.append({
		"node": node, "owner": "boss", "vel": dir * 8.2,
		"life": 2.8, "damage": 1.0, "radius": Vector2(0.28, 0.28),
	})


func _step_projectiles(delta: float) -> void:
	for i in range(_projectiles.size() - 1, -1, -1):
		var p: Dictionary = _projectiles[i]
		var n: Node3D = p["node"]
		p["life"] = float(p["life"]) - delta
		var v: Vector2 = p["vel"]
		n.position.x += v.x * delta
		n.position.y += v.y * delta

		var remove := float(p["life"]) <= 0.0 or absf(n.position.x) > 13.0 or n.position.y < -0.2
		if not remove and String(p["owner"]) == "hero" and boss.model.is_alive():
			if _aabb_overlap(n.position, p["radius"], boss.get_hurtbox_center(), boss.get_hurtbox_half_extents()):
				boss.receive_hit(float(p["damage"]), 22.0, signf(v.x))
				_spawn_hit_sparks(n.position, Color(0.95, 0.55, 0.95))
				remove = true
		elif not remove and String(p["owner"]) == "boss" and hero.vitals.is_alive():
			if _aabb_overlap(n.position, p["radius"], hero.get_hurtbox_center(), Vector2(0.45, 0.88)):
				if hero.is_parry_window_active():
					# Reflect cosmic orb & trigger Combat Forging!!
					p["owner"] = "hero"
					p["vel"] = -v * 1.65
					p["damage"] = 85.0
					_execute_perfect_parry(n.position, false)
				else:
					var dealt := hero.take_damage(1, signf(v.x))
					if dealt > 0:
						camera.add_trauma(0.42)
						remove = true

		if remove:
			n.queue_free()
			_projectiles.remove_at(i)


func _on_hero_vitals_changed(candles_left: int, _max_candles: int) -> void:
	if sanctuary and sanctuary.candelabra_rack:
		sanctuary.candelabra_rack.set_lit_candles(candles_left)


func _on_boss_damaged(_hp_ratio: float, glass_damage_ratio: float, intensity: float) -> void:
	if sanctuary and sanctuary.stained_glass_rig:
		if intensity > 0.01:
			sanctuary.stained_glass_rig.trigger_hit_tremor(intensity)
		sanctuary.stained_glass_rig.set_damage_ratio(glass_damage_ratio, intensity > 0.01)


func _on_boss_phase_changed(new_phase: int) -> void:
	camera.add_trauma(0.75)
	if new_phase == CombatTypes.BossPhase.REVEALED:
		combat_event_logged.emit("II · THE VEIL RENDS", Color(0.84, 0.68, 1.0))
	elif new_phase == CombatTypes.BossPhase.GATE:
		combat_event_logged.emit("III · THE GATE OPENS", Color(1.0, 0.78, 0.42))


func _spawn_hit_sparks(pos: Vector3, col: Color) -> void:
	_hit_sparks.position = pos
	(_hit_sparks.process_material as ParticleProcessMaterial).color = col
	_hit_sparks.restart()
	_hit_sparks.emitting = true
	_flash_light.position = pos + Vector3(0, 0, 0.5)
	_flash_light.light_color = col
	_flash_energy = 5.5


func _build_vfx() -> void:
	_flash_light = OmniLight3D.new()
	_flash_light.light_energy = 0.0
	_flash_light.omni_range = 6.5
	add_child(_flash_light)

	_forge_sparks = _make_spark_emitter(28, 0.52, 7.5, 0.11)
	add_child(_forge_sparks)
	_hit_sparks = _make_spark_emitter(12, 0.30, 5.0, 0.08)
	add_child(_hit_sparks)


func _make_spark_emitter(amount: int, life: float, vel: float, sz: float) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.emitting = false
	p.one_shot = true
	p.explosiveness = 0.94
	p.amount = amount
	p.lifetime = life
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0.0, 0.35, 0.2)
	pm.spread = 180.0
	pm.initial_velocity_min = vel * 0.4
	pm.initial_velocity_max = vel
	pm.gravity = Vector3(0.0, -14.0, 0.0)
	pm.scale_min = sz * 0.6
	pm.scale_max = sz * 1.4
	p.process_material = pm
	var q := QuadMesh.new()
	q.size = Vector2(sz, sz)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.vertex_color_use_as_albedo = true
	q.material = m
	p.draw_pass_1 = q
	return p
