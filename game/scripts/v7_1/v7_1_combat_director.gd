class_name V71CombatDirector
extends Node3D
## Cathedral HD-2D V7.1 — Real Playable Combat Director (P2)
## Orchestrates real HeroController + BossController + WeaponForgeModel + CathedralV71Sanctuary
## with THREE explicitly differentiated defensive & weapon-forging visual feedback states:
##   1) NORMAL GUARD / BLOCK : Subdued cool-iron deflection arc + dull sparks + recoil (NO stagger, NO forge)
##   2) PERFECT PARRY        : Instantaneous razor-sharp 4-point golden-white collision starburst + steel sparks + Boss stagger
##   3) PARRY COMBAT FORGE   : Weapon-anchored molten blade-edge incandescence (`forge_heat` on blade shader) +
##                             diagonal blade tempering surge + anvil ember shower + permanent quenched forged blade!

signal combat_event_logged(message: String, accent_color: Color)

var hero: HeroController
var boss: BossController
var sanctuary: CathedralV71Sanctuary
var audio: GothicAudio

var hitstop_timer: float = 0.0
var camera_trauma: float = 0.0
var _projectiles: Array[Dictionary] = []

# Dynamic grounded contact shadows beneath Hero & Boss (shrink & soften with jump height!)
var _hero_shadow: MeshInstance3D
var _hero_shadow_mat: ShaderMaterial
var _boss_shadow: MeshInstance3D
var _boss_shadow_mat: ShaderMaterial

# Three distinct combat feedback VFX quads + spark/anvil ember emitters
var _guard_quad: MeshInstance3D
var _guard_mat: ShaderMaterial
var _guard_timer: float = 0.0
var _guard_dur: float = 0.24

var _parry_quad: MeshInstance3D
var _parry_mat: ShaderMaterial
var _parry_timer: float = 0.0
var _parry_dur: float = 0.28

var _forge_quad: MeshInstance3D
var _forge_mat: ShaderMaterial
var _forge_timer: float = 0.0
var _forge_dur: float = 0.62

var _hit_sparks: GPUParticles3D
var _parry_sparks: GPUParticles3D
var _forge_embers: GPUParticles3D
var _flash_light: OmniLight3D
var _flash_energy: float = 0.0

# Hero shader reactive feedback decay (driven directly onto hd2d_v7_1_character.gdshader!)
var _hero_guard_flash: float = 0.0
var _hero_forge_heat: float = 0.0
var _time_sec: float = 0.0

# Real combat telemetry counters (verified during 60s+ continuous playtest!)
var stats := {
	"hero_hits": 0,
	"normal_guards": 0,
	"perfect_parries": 0,
	"combat_forges": 0,
	"hero_hurts": 0,
	"jumps": 0,
	"boss_phase_shifts": 0,
}


func setup(p_hero: HeroController, p_boss: BossController, p_sanctuary: CathedralV71Sanctuary, p_audio: GothicAudio) -> void:
	hero = p_hero
	boss = p_boss
	sanctuary = p_sanctuary
	audio = p_audio

	hero.attack_hitbox_triggered.connect(_on_hero_attack_hitbox)
	hero.spawn_wave_requested.connect(_on_hero_spawn_wave)
	hero.vitals_changed.connect(_on_hero_vitals_changed)
	hero.forge_state_changed.connect(_on_hero_forge_changed)

	boss.boss_melee_triggered.connect(_on_boss_melee)
	boss.boss_orb_fired.connect(_on_boss_orb_fired)
	boss.boss_damaged.connect(_on_boss_damaged)
	boss.boss_phase_changed.connect(_on_boss_phase_changed)

	_upgrade_character_shaders()
	_build_combat_vfx_and_shadows()


func _upgrade_character_shaders() -> void:
	# Swap Hero & Boss materials onto hd2d_v7_1_character.gdshader (dark gunmetal + silver edge + dark crimson cloak + molten blade!)
	var v7_1_sh := load("res://shaders/hd2d_v7_1_character.gdshader") as Shader
	if hero and hero.animator and hero.animator.material_override is ShaderMaterial:
		var hm := hero.animator.material_override as ShaderMaterial
		hm.shader = v7_1_sh
		hm.set_shader_parameter("is_hero", true)
		hm.set_shader_parameter("rim_strength", 0.44)
		hm.set_shader_parameter("forge_heat", 0.0)
		hm.set_shader_parameter("guard_flash", 0.0)
	if boss and boss.animator and boss.animator.material_override is ShaderMaterial:
		var bm := boss.animator.material_override as ShaderMaterial
		bm.shader = v7_1_sh
		bm.set_shader_parameter("is_hero", false)
		bm.set_shader_parameter("rim_tint", Color(0.76, 0.60, 0.96))
		bm.set_shader_parameter("rim_strength", 0.36)
		bm.set_shader_parameter("phase_emissive_boost", 0.65)


func clear_projectiles() -> void:
	for p in _projectiles:
		if is_instance_valid(p["node"]):
			p["node"].queue_free()
	_projectiles.clear()
	hitstop_timer = 0.0
	_guard_timer = 0.0
	_parry_timer = 0.0
	_forge_timer = 0.0
	_hero_guard_flash = 0.0
	_hero_forge_heat = 0.0


func step(delta: float) -> void:
	_time_sec += delta
	_step_vfx(delta)

	if camera_trauma > 0.001:
		camera_trauma = maxf(0.0, camera_trauma - delta * 2.6)

	if hitstop_timer > 0.0:
		hitstop_timer = maxf(0.0, hitstop_timer - delta)
		_sync_shadows_and_env()
		return

	var prev_state := hero.state
	hero.step_simulation(delta)
	if prev_state != HeroController.State.JUMP_RISE and hero.state == HeroController.State.JUMP_RISE:
		stats["jumps"] = int(stats["jumps"]) + 1
	boss.step_simulation(delta)
	_step_projectiles(delta)
	_sync_shadows_and_env()


func _sync_shadows_and_env() -> void:
	if sanctuary != null:
		sanctuary.sync_fighters(hero.global_position, boss.global_position, hero.visible, boss.visible)
		if hero.animator and hero.animator.material_override is ShaderMaterial:
			var hm := hero.animator.material_override as ShaderMaterial
			var sample := sanctuary.sample_environment_at(hero.global_position)
			hm.set_shader_parameter("rim_tint", sample["rim_tint"])
			hm.set_shader_parameter("stain_bounce", sample["stain_bounce"])
			hm.set_shader_parameter("guard_flash", _hero_guard_flash)
			hm.set_shader_parameter("forge_heat", _hero_forge_heat)

	if _hero_shadow != null:
		var alt := maxf(0.0, hero.position.y)
		var sc := clampf(1.0 - alt * 0.14, 0.42, 1.0)
		_hero_shadow.visible = hero.visible
		_hero_shadow.position = Vector3(hero.position.x, 0.022, 0.02)
		_hero_shadow.scale = Vector3(sc, sc, 1.0)
		_hero_shadow_mat.set_shader_parameter("intensity", clampf(0.62 - alt * 0.11, 0.18, 0.62))
	if _boss_shadow != null:
		_boss_shadow.position = Vector3(boss.position.x, 0.022, 0.02)
		_boss_shadow.visible = boss.visible and boss.model.is_alive()


func _step_vfx(delta: float) -> void:
	if _flash_energy > 0.04:
		_flash_energy = maxf(0.0, _flash_energy - delta * 26.0)
		_flash_light.light_energy = _flash_energy
	else:
		_flash_light.light_energy = 0.0

	if _hero_guard_flash > 0.001:
		_hero_guard_flash = maxf(0.0, _hero_guard_flash - delta * 5.2)
	if _hero_forge_heat > 0.001:
		_hero_forge_heat = maxf(0.0, _hero_forge_heat - delta * 0.72)

	if _guard_timer > 0.0:
		_guard_timer = maxf(0.0, _guard_timer - delta)
		var u := 1.0 - (_guard_timer / _guard_dur)
		_guard_quad.visible = _guard_timer > 0.0
		_guard_quad.scale = Vector3.ONE * (0.85 + u * 0.30)
		_guard_mat.set_shader_parameter("progress", u)
		_guard_mat.set_shader_parameter("time_sec", _time_sec)
	else:
		_guard_quad.visible = false

	if _parry_timer > 0.0:
		_parry_timer = maxf(0.0, _parry_timer - delta)
		var u := 1.0 - (_parry_timer / _parry_dur)
		_parry_quad.visible = _parry_timer > 0.0
		_parry_quad.scale = Vector3.ONE * (0.72 + u * 0.55)
		_parry_mat.set_shader_parameter("progress", u)
		_parry_mat.set_shader_parameter("time_sec", _time_sec)
	else:
		_parry_quad.visible = false

	if _forge_timer > 0.0:
		_forge_timer = maxf(0.0, _forge_timer - delta)
		var u := 1.0 - (_forge_timer / _forge_dur)
		_forge_quad.visible = _forge_timer > 0.0
		# Anchor directly onto Hero's raised greatsword position!
		_forge_quad.position = Vector3(hero.position.x + hero.facing * 0.42, hero.position.y + 1.52, 0.24)
		_forge_quad.scale = Vector3.ONE * (0.90 + sin(u * PI) * 0.24)
		_forge_mat.set_shader_parameter("facing", hero.facing)
		_forge_mat.set_shader_parameter("progress", u)
		_forge_mat.set_shader_parameter("time_sec", _time_sec)
	else:
		_forge_quad.visible = false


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

	stats["hero_hits"] = int(stats["hero_hits"]) + 1
	hero.on_hit_boss_confirmed(attack_kind)
	var is_heavy := attack_kind in [CombatTypes.AttackKind.HEAVY, CombatTypes.AttackKind.LIGHT_3]
	hitstop_timer = 0.068 if is_heavy else 0.038
	camera_trauma = clampf(camera_trauma + (0.42 if is_heavy else 0.20), 0.0, 1.0)

	var impact_pt := Vector3((center.x + boss.position.x) * 0.5, center.y, 0.24)
	var spark_col := Color(0.76, 0.42, 0.96) if attack_kind == CombatTypes.AttackKind.HEAVY else Color(1.0, 0.86, 0.62)
	if hero.forge.forge_tier > 0:
		if hero.forge.forge_path == CombatTypes.ForgePath.CRIMSON:
			spark_col = Color(1.0, 0.30, 0.16)
		elif hero.forge.forge_path == CombatTypes.ForgePath.ASTRAL:
			spark_col = Color(0.68, 0.44, 1.0)
	_spawn_hit_sparks(impact_pt, spark_col)
	if audio:
		audio.play_sfx("hit", -2.0 if is_heavy else -4.0, 0.07)


func _on_boss_melee(center: Vector3, half_ext: Vector2, damage_candles: int, parryable: bool, facing: float) -> void:
	if not hero.vitals.is_alive():
		return
	if not _aabb_overlap(center, half_ext, hero.get_hurtbox_center(), Vector2(0.50, 0.94)):
		return

	var clash_pt := Vector3(hero.position.x + hero.facing * 0.62, hero.position.y + 1.26, 0.28)
	# 1. Tight Perfect Parry Window (0..0.21s) -> Pure Perfect Parry OR Parry Combat Forge!
	if parryable and hero.is_parry_window_active():
		execute_perfect_parry(clash_pt, true)
		return

	# 2. Normal Guard / Late Block (Hero holding guard or late parry recovery > 0.21s -> Normal Guard!)
	if parryable and (hero.state == HeroController.State.PARRY or Input.is_key_pressed(KEY_L) or Input.is_key_pressed(KEY_F)):
		execute_normal_guard(clash_pt, facing)
		return

	# 3. Direct Unblocked Hit
	var dealt := hero.take_damage(damage_candles, facing)
	if dealt > 0:
		stats["hero_hurts"] = int(stats["hero_hurts"]) + 1
		hitstop_timer = 0.065
		camera_trauma = clampf(camera_trauma + 0.50, 0.0, 1.0)
		_spawn_hit_sparks(hero.get_hurtbox_center() + Vector3(0, 0, 0.25), Color(0.88, 0.14, 0.20))


func execute_normal_guard(guard_pos: Vector3, push_dir: float) -> void:
	## FEEDBACK TIER 1 — NORMAL GUARD: Subdued cool-iron deflection arc, muted sparks, knockback, NO Boss stagger, NO forge!
	stats["normal_guards"] = int(stats["normal_guards"]) + 1
	hitstop_timer = 0.042
	camera_trauma = clampf(camera_trauma + 0.16, 0.0, 1.0)
	hero.velocity.x = push_dir * 3.4
	_hero_guard_flash = 1.0

	_guard_quad.position = guard_pos
	_guard_mat.set_shader_parameter("facing", hero.facing)
	_guard_mat.set_shader_parameter("intensity", 1.55)
	_guard_timer = _guard_dur
	_guard_quad.visible = true

	_spawn_hit_sparks(guard_pos, Color(0.62, 0.72, 0.86))
	_flash_light.position = guard_pos + Vector3(0, 0, 0.5)
	_flash_light.light_color = Color(0.58, 0.70, 0.92)
	_flash_energy = 4.2
	combat_event_logged.emit("GUARD BLOCK", Color(0.68, 0.78, 0.92))
	if audio:
		audio.play_sfx("hit", -5.5, 0.10)


func execute_perfect_parry(spark_pos: Vector3, stagger_boss: bool) -> CombatTypes.ForgeResult:
	## FEEDBACK TIER 2 & TIER 3 — Distinguishes Pure Perfect Parry vs Weapon-Anchored Parry Combat Forge!
	var forge_res := hero.on_parry_success()
	if stagger_boss:
		boss.trigger_stagger()

	# Crisp instantaneous 4-point collision starburst at sword-vs-staff impact point
	_parry_quad.position = spark_pos
	_parry_mat.set_shader_parameter("facing", hero.facing)
	_parry_timer = _parry_dur
	_parry_quad.visible = true

	if forge_res.forged:
		# FEEDBACK TIER 3 — PARRY COMBAT FORGE: Molten blade incandescence + blade surge + anvil embers!
		stats["combat_forges"] = int(stats["combat_forges"]) + 1
		hitstop_timer = 0.140
		camera_trauma = clampf(camera_trauma + 0.62, 0.0, 1.0)
		_hero_forge_heat = 1.0

		var core_c := Color(1.0, 0.94, 0.72)
		var outer_c := Color(1.0, 0.24, 0.08)
		match forge_res.path:
			CombatTypes.ForgePath.CRIMSON:
				outer_c = Color(1.0, 0.22, 0.08)
				combat_event_logged.emit("COMBAT FORGE · JUDGMENT BLOODIRON [T%d]" % forge_res.new_tier, outer_c)
			CombatTypes.ForgePath.ASTRAL:
				core_c = Color(0.92, 0.86, 1.0)
				outer_c = Color(0.58, 0.30, 1.0)
				combat_event_logged.emit("COMBAT FORGE · STAR-RENDING EDGE [T%d]" % forge_res.new_tier, outer_c)
			CombatTypes.ForgePath.COVENANT:
				outer_c = Color(1.0, 0.62, 0.14)
				combat_event_logged.emit("COMBAT FORGE · PROFANE COVENANT [T%d]" % forge_res.new_tier, outer_c)

		_parry_mat.set_shader_parameter("core_color", core_c)
		_parry_mat.set_shader_parameter("outer_color", outer_c)
		_parry_mat.set_shader_parameter("intensity", 2.8)

		# Weapon-anchored molten tempering flare hugging Hero's raised blade!
		_forge_mat.set_shader_parameter("core_color", core_c)
		_forge_mat.set_shader_parameter("outer_color", outer_c)
		_forge_mat.set_shader_parameter("intensity", 1.75)
		_forge_mat.set_shader_parameter("facing", hero.facing)
		_forge_quad.position = Vector3(hero.position.x + hero.facing * 0.36, hero.position.y + 1.56, 0.22)
		_forge_timer = _forge_dur
		_forge_quad.visible = true

		# Heavy forging anvil ember shower!
		_forge_embers.position = _forge_quad.position
		(_forge_embers.process_material as ParticleProcessMaterial).color = outer_c
		_forge_embers.restart()
		_forge_embers.emitting = true

		_parry_sparks.position = spark_pos
		(_parry_sparks.process_material as ParticleProcessMaterial).color = core_c
		_parry_sparks.restart()
		_parry_sparks.emitting = true

		_flash_light.position = spark_pos + Vector3(0, 0, 0.6)
		_flash_light.light_color = outer_c
		_flash_energy = 13.5
		if audio:
			audio.play_sfx("parry_forge", -0.5, 0.04)
	else:
		# FEEDBACK TIER 2 — PURE PERFECT PARRY: Crisp instantaneous golden-white steel collision starburst ONLY!
		stats["perfect_parries"] = int(stats["perfect_parries"]) + 1
		hitstop_timer = 0.095
		camera_trauma = clampf(camera_trauma + 0.38, 0.0, 1.0)
		_parry_mat.set_shader_parameter("core_color", Color(1.0, 0.99, 0.90))
		_parry_mat.set_shader_parameter("outer_color", Color(1.0, 0.78, 0.26))
		_parry_mat.set_shader_parameter("intensity", 2.7)

		_parry_sparks.position = spark_pos
		(_parry_sparks.process_material as ParticleProcessMaterial).color = Color(1.0, 0.88, 0.46)
		_parry_sparks.restart()
		_parry_sparks.emitting = true

		_flash_light.position = spark_pos + Vector3(0, 0, 0.6)
		_flash_light.light_color = Color(1.0, 0.86, 0.42)
		_flash_energy = 8.5
		combat_event_logged.emit("PERFECT PARRY", Color(1.0, 0.88, 0.48))
		if audio:
			audio.play_sfx("parry_forge", -3.5, 0.05)

	return forge_res


func _on_hero_spawn_wave(wave_type: String, pos: Vector3, dir_x: float, damage: float) -> void:
	var node := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.45, 1.45, 0.14) if wave_type == "astral" else Vector3(0.85, 0.58, 0.18)
	var m := StandardMaterial3D.new()
	var col := Color(0.72, 0.44, 1.0) if wave_type == "astral" else Color(0.95, 0.22, 0.18)
	m.albedo_color = col
	m.emission_enabled = true
	m.emission = col
	m.emission_energy_multiplier = 2.4
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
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

		var remove := float(p["life"]) <= 0.0 or absf(n.position.x) > 12.6 or n.position.y < -0.2
		if not remove and String(p["owner"]) == "hero" and boss.model.is_alive():
			if _aabb_overlap(n.position, p["radius"], boss.get_hurtbox_center(), boss.get_hurtbox_half_extents()):
				boss.receive_hit(float(p["damage"]), 22.0, signf(v.x))
				_spawn_hit_sparks(n.position, Color(0.95, 0.55, 0.95))
				remove = true
		elif not remove and String(p["owner"]) == "boss" and hero.vitals.is_alive():
			if _aabb_overlap(n.position, p["radius"], hero.get_hurtbox_center(), Vector2(0.45, 0.88)):
				if hero.is_parry_window_active():
					p["owner"] = "hero"
					p["vel"] = -v * 1.65
					p["damage"] = 85.0
					execute_perfect_parry(n.position, false)
				elif hero.state == HeroController.State.PARRY:
					execute_normal_guard(n.position, signf(v.x))
					remove = true
				else:
					var dealt := hero.take_damage(1, signf(v.x))
					if dealt > 0:
						stats["hero_hurts"] = int(stats["hero_hurts"]) + 1
						camera_trauma = clampf(camera_trauma + 0.38, 0.0, 1.0)
						remove = true
		if remove:
			n.queue_free()
			_projectiles.remove_at(i)


func _on_hero_vitals_changed(candles_left: int, _max_candles: int) -> void:
	if sanctuary:
		sanctuary.set_lit_candles(candles_left)


func _on_hero_forge_changed(_f: WeaponForgeModel) -> void:
	pass


func _on_boss_damaged(_hp_ratio: float, glass_damage_ratio: float, intensity: float) -> void:
	if sanctuary:
		sanctuary.set_glass_damage_ratio(glass_damage_ratio, intensity)


func _on_boss_phase_changed(new_phase: int) -> void:
	stats["boss_phase_shifts"] = int(stats["boss_phase_shifts"]) + 1
	camera_trauma = clampf(camera_trauma + 0.65, 0.0, 1.0)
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
	_flash_energy = 5.0


func _build_combat_vfx_and_shadows() -> void:
	var vfx_sh := load("res://shaders/hd2d_v7_1_combat_vfx.gdshader") as Shader

	# Grounded Dynamic Contact Shadows
	_hero_shadow = MeshInstance3D.new()
	var hs_q := QuadMesh.new(); hs_q.size = Vector2(2.05, 1.18)
	_hero_shadow.mesh = hs_q
	_hero_shadow.rotation_degrees.x = -90.0
	_hero_shadow_mat = ShaderMaterial.new()
	_hero_shadow_mat.shader = vfx_sh
	_hero_shadow_mat.set_shader_parameter("vfx_mode", 3)
	_hero_shadow_mat.set_shader_parameter("intensity", 0.62)
	_hero_shadow.material_override = _hero_shadow_mat
	_hero_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_hero_shadow)

	_boss_shadow = MeshInstance3D.new()
	var bs_q := QuadMesh.new(); bs_q.size = Vector2(2.68, 1.48)
	_boss_shadow.mesh = bs_q
	_boss_shadow.rotation_degrees.x = -90.0
	_boss_shadow_mat = ShaderMaterial.new()
	_boss_shadow_mat.shader = vfx_sh
	_boss_shadow_mat.set_shader_parameter("vfx_mode", 3)
	_boss_shadow_mat.set_shader_parameter("intensity", 0.64)
	_boss_shadow.material_override = _boss_shadow_mat
	_boss_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_boss_shadow)

	# 1. Normal Guard Deflection Arc Quad
	_guard_quad = MeshInstance3D.new()
	var gq := QuadMesh.new(); gq.size = Vector2(1.90, 2.10)
	_guard_quad.mesh = gq
	_guard_mat = ShaderMaterial.new()
	_guard_mat.shader = vfx_sh
	_guard_mat.set_shader_parameter("vfx_mode", 0)
	_guard_quad.material_override = _guard_mat
	_guard_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_guard_quad.visible = false
	add_child(_guard_quad)

	# 2. Perfect Parry Razor-Sharp 4-Point Starburst Quad
	_parry_quad = MeshInstance3D.new()
	var pq := QuadMesh.new(); pq.size = Vector2(2.25, 2.25)
	_parry_quad.mesh = pq
	_parry_mat = ShaderMaterial.new()
	_parry_mat.shader = vfx_sh
	_parry_mat.set_shader_parameter("vfx_mode", 1)
	_parry_quad.material_override = _parry_mat
	_parry_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_parry_quad.visible = false
	add_child(_parry_quad)

	# 3. Weapon-Anchored Molten Forge Tempering Surge Quad (aligned along blade!)
	_forge_quad = MeshInstance3D.new()
	var fq := QuadMesh.new(); fq.size = Vector2(2.60, 2.85)
	_forge_quad.mesh = fq
	_forge_mat = ShaderMaterial.new()
	_forge_mat.shader = vfx_sh
	_forge_mat.set_shader_parameter("vfx_mode", 2)
	_forge_quad.material_override = _forge_mat
	_forge_quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_forge_quad.visible = false
	add_child(_forge_quad)

	_flash_light = OmniLight3D.new()
	_flash_light.light_energy = 0.0
	_flash_light.omni_range = 7.2
	add_child(_flash_light)

	_hit_sparks = _make_spark_emitter(14, 0.30, 5.4, 0.08, -14.0)
	add_child(_hit_sparks)
	_parry_sparks = _make_spark_emitter(26, 0.42, 8.6, 0.09, -12.0)
	add_child(_parry_sparks)
	_forge_embers = _make_spark_emitter(30, 0.85, 5.8, 0.065, -4.5)  # Fine crisp hot anvil embers!
	add_child(_forge_embers)


func _make_spark_emitter(amount: int, life: float, vel: float, sz: float, grav_y: float) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.emitting = false
	p.one_shot = true
	p.explosiveness = 0.92
	p.amount = amount
	p.lifetime = life
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0.0, 0.45, 0.15)
	pm.spread = 155.0
	pm.initial_velocity_min = vel * 0.4
	pm.initial_velocity_max = vel
	pm.gravity = Vector3(0.0, grav_y, 0.0)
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
