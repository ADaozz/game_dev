extends Node3D
## Cathedral HD-2D V7.1 — Isolated Real-Playable Combat Integration Scene (test_chamber_v7_1_integration.tscn)
## Integrates polished V7.1 Cathedral + Locked CAM B (~14.9% Hero) + Default Mode C / Low-FX Mode B +
## REAL playable HeroController + BossController + WeaponForgeModel + V71CombatDirector!
##
## Player Controls:
##   A / D          : Run full cathedral combat axis (-11.4m .. +11.4m)
##   Space / W      : Variable-height Jump (coyote time + jump buffer)
##   J / LMB        : 3-Hit Greatsword Combo & Aerial Cleave
##   K / Shift+LMB  : Heavy Boss-Blood Rend (harvests Boss Astral Blood)
##   L / F / RMB    : Guard / Perfect Parry (0.21s window) / Parry Combat Forge (blood >= 30)
##   E / Q          : Active Blood Rite (sacrifices 1 candle to coat Player Blood)
##   Shift / C      : Dodge Roll (i-frames)
##   Tab            : Cycle Weapon Roughness (HONED / WEATHERED / PITTED)
##   F1             : Toggle Render Mode C (Default) <-> Mode B (Low-FX Art Baseline)
##   F2             : Toggle CAM B Lifted (V7.1 Default) <-> CAM B Original (V7)
##   H              : Toggle Minimal HUD | R : Reset Duel

var _sanctuary: CathedralV71Sanctuary
var _combat_plane: Node3D
var _audio: GothicAudio
var _hero: HeroController
var _boss: BossController
var _director: V71CombatDirector
var _cam: Camera3D

# Minimal non-intrusive gameplay HUD
var _hud_layer: CanvasLayer
var _status_lbl: Label
var _toast_lbl: Label
var _toast_timer: float = 0.0
var _hud_visible: bool = true

var _use_lifted_cam: bool = true
var _time_s: float = 0.0
var _batch_running: bool = false


func _ready() -> void:
	_sanctuary = CathedralV71Sanctuary.new()
	_sanctuary.name = "SanctuaryV7_1"
	add_child(_sanctuary)
	_sanctuary.build_sanctuary()

	_audio = GothicAudio.new()
	_audio.name = "GothicAudio"
	add_child(_audio)

	# Combat Plane anchored squarely across the calmed V7.1 Sun-Eye floor medallion (Z = 8.40m)!
	_combat_plane = Node3D.new()
	_combat_plane.name = "CombatPlaneRoot"
	_combat_plane.position = Vector3(0.0, 0.0, CathedralV71Sanctuary.COMBAT_PLANE_Z)
	add_child(_combat_plane)

	_hero = HeroController.new()
	_hero.name = "Hero"
	_combat_plane.add_child(_hero)
	_hero.setup(_audio)

	_boss = BossController.new()
	_boss.name = "Boss"
	_combat_plane.add_child(_boss)
	_boss.setup(_audio, _hero)

	_director = V71CombatDirector.new()
	_director.name = "V71CombatDirector"
	_combat_plane.add_child(_director)
	_director.setup(_hero, _boss, _sanctuary, _audio)
	_director.combat_event_logged.connect(_show_toast)
	_hero.forge_state_changed.connect(_on_forge_state_changed)
	_hero.vitals_changed.connect(_on_vitals_changed)

	_cam = Camera3D.new()
	_cam.name = "FixedCombatCameraV7_1"
	_cam.near = 0.25
	_cam.far = 220.0
	_cam.current = true
	add_child(_cam)
	_apply_fixed_camera(_use_lifted_cam)

	_build_minimal_hud()
	_reset_duel()

	var batch_dir := OS.get_environment("CD_V7_1_BATCH_DIR")
	if not batch_dir.is_empty():
		_batch_running = true
		call_deferred("_run_v7_1_verification_suite", batch_dir)


func _reset_duel() -> void:
	_director.clear_projectiles()
	_hero.reset_hero(Vector3(-4.4, 0.0, 0.0))
	_boss.reset_boss(Vector3(4.2, 0.0, 0.0))
	_hero.set_input_enabled(true)
	_boss.set_ai_enabled(true)
	_sanctuary.set_lit_candles(6)
	_sanctuary.set_glass_damage_ratio(0.0, 0.0)
	_director._sync_shadows_and_env()
	_update_status_text()


func _apply_fixed_camera(lifted: bool, shake_ox: float = 0.0, shake_oy: float = 0.0) -> void:
	var p: Dictionary = CathedralV71Sanctuary.CAM_B_V7_1_FINAL if lifted else CathedralV71Sanctuary.CAM_B_V7_ORIG
	_cam.fov = float(p["fov"])
	var pos: Vector3 = p["pos"] + Vector3(shake_ox, shake_oy, 0.0)
	var tgt: Vector3 = p["tgt"] + Vector3(shake_ox * 0.3, shake_oy * 0.3, 0.0)
	_cam.look_at_from_position(pos, tgt, Vector3.UP)


func _build_minimal_hud() -> void:
	_hud_layer = CanvasLayer.new()
	add_child(_hud_layer)

	_status_lbl = Label.new()
	_status_lbl.position = Vector2(18, 14)
	_status_lbl.add_theme_font_size_override("font_size", 15)
	_status_lbl.add_theme_color_override("font_color", Color(0.92, 0.90, 0.84, 0.92))
	_status_lbl.add_theme_color_override("font_shadow_color", Color(0.03, 0.03, 0.06, 0.90))
	_status_lbl.add_theme_constant_override("shadow_offset_x", 1)
	_status_lbl.add_theme_constant_override("shadow_offset_y", 1)
	_hud_layer.add_child(_status_lbl)

	_toast_lbl = Label.new()
	_toast_lbl.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_toast_lbl.position = Vector2(-240, 48)
	_toast_lbl.custom_minimum_size = Vector2(480, 32)
	_toast_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast_lbl.add_theme_font_size_override("font_size", 22)
	_toast_lbl.add_theme_color_override("font_shadow_color", Color(0.02, 0.02, 0.05, 0.95))
	_toast_lbl.add_theme_constant_override("shadow_offset_x", 2)
	_toast_lbl.add_theme_constant_override("shadow_offset_y", 2)
	_toast_lbl.visible = false
	_hud_layer.add_child(_toast_lbl)


func _show_toast(msg: String, col: Color) -> void:
	_toast_lbl.text = msg
	_toast_lbl.add_theme_color_override("font_color", col)
	_toast_lbl.modulate.a = 1.0
	_toast_lbl.visible = _hud_visible
	_toast_timer = 1.85


func _on_forge_state_changed(_f: WeaponForgeModel) -> void:
	_update_status_text()


func _on_vitals_changed(_c: int, _m: int) -> void:
	_update_status_text()


func _update_status_text() -> void:
	if _status_lbl == null or _hero == null or _sanctuary == null:
		return
	var r_names := ["HONED", "WEATHERED", "PITTED"]
	var p_names := ["UNFORGED", "BLOODIRON", "STAR-RENDING", "COVENANT"]
	var f := _hero.forge
	var mode_s := "MODE C (Default)" if _sanctuary.render_mode == 2 else "MODE B (Low-FX)"
	var cam_s := "CAM B Lifted" if _use_lifted_cam else "CAM B Orig"
	var tier_s := " T%d" % f.forge_tier if f.forge_tier > 0 else ""
	_status_lbl.text = "V7.1 | %s | %s | Candles: %d/6 | Blood: P%.0f/B%.0f | Blade: %s · %s%s\n[A/D] Move  [Space] Jump  [J] Combo  [K] Heavy  [L] Guard/Parry/Forge  [E] Blood Rite  [Shift] Dodge  [F1] Mode C/B  [R] Reset" % [
		mode_s, cam_s, _hero.vitals.current_candles, f.player_blood, f.boss_blood,
		r_names[f.roughness], p_names[f.forge_path], tier_s
	]


func _unhandled_input(event: InputEvent) -> void:
	if _batch_running:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_F1:
				_sanctuary.set_render_mode(1 if _sanctuary.render_mode == 2 else 2)
				_update_status_text()
				return
			KEY_F2:
				_use_lifted_cam = not _use_lifted_cam
				_apply_fixed_camera(_use_lifted_cam)
				_update_status_text()
				return
			KEY_H:
				_hud_visible = not _hud_visible
				_status_lbl.visible = _hud_visible
				return
			KEY_R:
				_reset_duel()
				return
			KEY_ESCAPE:
				get_tree().quit(0)
				return
	_hero.handle_input_event(event)


func _process(delta: float) -> void:
	if _batch_running:
		return
	_time_s += delta
	_step_toast(delta)
	_director.step(delta)
	_sanctuary.step_ambiance(_time_s, delta)
	_apply_camera_with_trauma()


func _step_toast(delta: float) -> void:
	if _toast_timer > 0.0:
		_toast_timer -= delta
		if _toast_timer < 0.45:
			_toast_lbl.modulate.a = clampf(_toast_timer / 0.45, 0.0, 1.0)
		if _toast_timer <= 0.0:
			_toast_lbl.visible = false


func _apply_camera_with_trauma() -> void:
	var ox := 0.0
	var oy := 0.0
	if _director.camera_trauma > 0.001:
		var mag := _director.camera_trauma * _director.camera_trauma * 0.24
		ox = sin(_time_s * 62.0) * mag
		oy = cos(_time_s * 79.0) * mag * 0.78
	_apply_fixed_camera(_use_lifted_cam, ox, oy)


func _wait_frames(n: int = 5) -> void:
	for _i in range(n):
		await get_tree().process_frame
		await RenderingServer.frame_post_draw


func _save_shot(path: String) -> void:
	get_viewport().get_texture().get_image().save_png(path)


func _measure_hero_screen_metrics() -> Dictionary:
	var hb := _cam.unproject_position(_hero.global_position)
	var ht := _cam.unproject_position(_hero.global_position + Vector3(0.0, 2.24, 0.0))
	var bb := _cam.unproject_position(_boss.global_position)
	var bt := _cam.unproject_position(_boss.global_position + Vector3(0.0, 3.55, 0.0))
	var vp_h := float(get_viewport().get_visible_rect().size.y)
	var hpx := absf(hb.y - ht.y)
	var bpx := absf(bb.y - bt.y)
	return {
		"hero_px": snappedf(hpx, 0.1),
		"hero_pct": snappedf(hpx / vp_h * 100.0, 0.1),
		"boss_px": snappedf(bpx, 0.1),
		"boss_pct": snappedf(bpx / vp_h * 100.0, 0.1),
		"hero_foot_from_bottom_pct": snappedf((vp_h - hb.y) / vp_h * 100.0, 0.1),
	}


# ==============================================================================
# REAL PLAYABLE AI TEST PILOT (Drives ACTUAL HeroController state machine!)
# Exercises: Run across full axis, Jump + Aerial Cleave, 3-Hit Combo, Heavy Rend,
# Blood Rite, Normal Guard, Perfect Parry, Parry Combat Forge & Dodge Roll!
# ==============================================================================
var _pilot_cd: float = 0.0
var _pilot_cycle: int = 0

func _drive_real_hero_pilot(delta: float, allow_blood_rite: bool = true) -> void:
	_pilot_cd = maxf(0.0, _pilot_cd - delta)
	if _hero.state == HeroController.State.DEAD or not _boss.model.is_alive():
		_hero.reset_hero(Vector3(-4.8, 0.0, 0.0))
		_boss.reset_boss(Vector3(4.6, 0.0, 0.0))
		_hero.set_input_enabled(false)
		_boss.set_ai_enabled(true)
		return

	var dx := _boss.position.x - _hero.position.x
	var dist := absf(dx)
	var dir := 1.0 if dx >= 0.0 else -1.0

	# Keep duel energized: if Hero drops to 1 candle during 60s stress run, heal back cleanly so duel continues!
	if _hero.vitals.current_candles <= 1:
		_hero.vitals.heal_candles(4)
		_sanctuary.set_lit_candles(_hero.vitals.current_candles)

	# React authentically to Boss attack telegraph frames -> alternate Normal Guard / Perfect Parry / Parry Forge!
	var boss_attacking := _boss.state in [BossController.State.ATTACK_SWEEP, BossController.State.ATTACK_SLAM, BossController.State.ATTACK_THRUST]
	if boss_attacking and dist < 3.6 and _hero.on_ground and _hero.state in [HeroController.State.IDLE, HeroController.State.RUN, HeroController.State.RUN_START, HeroController.State.RUN_STOP]:
		var f := _boss.animator.current_frame
		if _pilot_cycle % 4 == 0 and f == 1:
			# Early guard so by frame 5 Perfect Parry window expired -> tests REAL Normal Guard!
			_hero._set_facing(dir)
			_hero._start_parry()
			_pilot_cycle += 1
			_pilot_cd = 0.45
			return
		elif f >= 3 and f <= 4:
			# Frame-exact Perfect Parry / Parry Combat Forge!
			_hero._set_facing(dir)
			_hero._start_parry()
			_pilot_cycle += 1
			_pilot_cd = 0.45
			return

	# Approach or combat cadence (actively tests jumps/aerials, Blood Rite, Heavy Rend, 3-hit combos, Normal Guard, Perfect Parry & Combat Forge!)
	if _hero.state in [HeroController.State.IDLE, HeroController.State.RUN, HeroController.State.RUN_START, HeroController.State.RUN_STOP, HeroController.State.LAND]:
		if dist > 2.55:
			_hero._set_facing(dir)
			_hero.velocity.x = move_toward(_hero.velocity.x, dir * HeroController.MOVE_SPEED, HeroController.GROUND_ACCEL * delta)
			if _hero.state != HeroController.State.RUN:
				_hero.state = HeroController.State.RUN
				_hero.animator.play("run_loop", false)
			if _pilot_cd <= 0.0 and dist > 3.1 and (_pilot_cycle % 3 == 0):
				_hero._start_jump()
				_pilot_cycle += 1
				_pilot_cd = 0.65
		elif _pilot_cd <= 0.0:
			_hero._set_facing(dir)
			if (_pilot_cycle % 6 == 1):
				# Jump-in aerial cleave right in duel range -> tests real jump + aerial attack readability!
				_hero._start_jump()
				_pilot_cd = 0.52
			elif allow_blood_rite and _hero.forge.get_total_blood() < 34.0 and _hero.vitals.can_pay_blood_rite() and (_pilot_cycle % 5 == 2):
				_hero._start_blood_rite()
				_pilot_cd = 0.65
			elif _boss.state == BossController.State.STAGGER or (_pilot_cycle % 3 == 0):
				_hero._start_attack(CombatTypes.AttackKind.HEAVY)
				_pilot_cd = 0.56
			else:
				_hero._start_next_light_combo(dir)
				_pilot_cd = 0.34
			_pilot_cycle += 1
	elif _hero.state in [HeroController.State.JUMP_RISE, HeroController.State.JUMP_APEX] and dist < 3.8 and _hero.position.y > 0.72:
		_hero._start_attack(CombatTypes.AttackKind.AERIAL)
		_pilot_cd = 0.42


func _run_continuous_combat_benchmark(label: String, mode: int, duration_sec: float) -> Dictionary:
	_sanctuary.set_render_mode(mode)
	_use_lifted_cam = true
	_apply_fixed_camera(true)
	_reset_duel()
	_hero.set_input_enabled(false)
	_boss.set_ai_enabled(true)
	_status_lbl.visible = false
	_toast_lbl.visible = false
	await _wait_frames(15)

	var dts: Array[float] = []
	var buckets := {}
	var start_us := Time.get_ticks_usec()
	var prev_us := start_us
	var elapsed_s := 0.0
	var sim_t := 0.0

	while elapsed_s < duration_sec:
		var now_us := Time.get_ticks_usec()
		var dt_ms := float(now_us - prev_us) / 1000.0
		prev_us = now_us
		elapsed_s = float(now_us - start_us) / 1000000.0
		var dt_s := clampf(dt_ms / 1000.0, 0.001, 0.05)
		sim_t += dt_s

		_drive_real_hero_pilot(dt_s, true)
		_director.step(dt_s)
		_sanctuary.step_ambiance(sim_t, dt_s)
		_apply_camera_with_trauma()

		await get_tree().process_frame
		await RenderingServer.frame_post_draw

		if dts.size() > 0 or elapsed_s > 0.05:
			dts.append(dt_ms)
			var b_idx := int(floor(elapsed_s / 10.0)) * 10
			var b_key := "%02d-%02ds" % [b_idx, b_idx + 10]
			if not buckets.has(b_key):
				buckets[b_key] = []
			(buckets[b_key] as Array).append(dt_ms)

	var sorted_dts: Array[float] = dts.duplicate()
	sorted_dts.sort()
	var n: int = sorted_dts.size()
	var sum_ms := 0.0
	for v in sorted_dts:
		sum_ms += v
	var avg_ms: float = sum_ms / maxf(1.0, float(n))
	var p50_ms: float = sorted_dts[n / 2]
	var p95_ms: float = sorted_dts[mini(n - 1, int(floor(float(n) * 0.95)))]
	var p99_ms: float = sorted_dts[mini(n - 1, int(floor(float(n) * 0.99)))]
	var p999_ms: float = sorted_dts[mini(n - 1, int(floor(float(n) * 0.999)))]
	var max_ms: float = sorted_dts[n - 1]

	var bucket_summary := {}
	for bk in buckets.keys():
		var arr: Array = buckets[bk]
		arr.sort()
		var bs := 0.0
		for x in arr:
			bs += float(x)
		var b_avg := bs / maxf(1.0, float(arr.size()))
		var b_p99: float = arr[mini(arr.size() - 1, int(floor(float(arr.size()) * 0.99)))]
		bucket_summary[bk] = {
			"frames": arr.size(),
			"avg_ms": snappedf(b_avg, 0.02),
			"p99_ms": snappedf(b_p99, 0.02),
			"avg_fps": snappedf(1000.0 / maxf(b_avg, 0.1), 0.1),
		}

	return {
		"label": label,
		"render_mode": "Mode C" if mode == 2 else "Mode B",
		"duration_wall_sec": snappedf(elapsed_s, 0.2),
		"total_frames": n,
		"avg_frame_ms": snappedf(avg_ms, 0.02),
		"median_frame_ms": snappedf(p50_ms, 0.02),
		"p95_frame_ms": snappedf(p95_ms, 0.02),
		"p99_1pct_low_ms": snappedf(p99_ms, 0.02),
		"p999_01pct_low_ms": snappedf(p999_ms, 0.02),
		"max_spike_ms": snappedf(max_ms, 0.02),
		"avg_fps": snappedf(1000.0 / maxf(avg_ms, 0.1), 0.1),
		"one_pct_low_fps": snappedf(1000.0 / maxf(p99_ms, 0.1), 0.1),
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		"video_mem_mb": snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / (1024.0 * 1024.0), 0.1),
		"per_10s_stability": bucket_summary,
	}


func _run_v7_1_verification_suite(out_dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var win := get_window()
	win.size = Vector2i(1600, 900)
	_status_lbl.visible = false
	_toast_lbl.visible = false
	_hero.set_input_enabled(false)
	_boss.set_ai_enabled(false)
	_sanctuary.set_render_mode(2)
	_sanctuary.step_ambiance(1.8, 0.016)
	await _wait_frames(8)

	# 1. BEFORE vs AFTER EXACT SAME CAM B (Orig CAM B vs Lifted V7.1 CAM B + Mode C vs Mode B!)
	_hero.position = Vector3(-4.2, 0.0, 0.0); _hero._set_facing(1.0); _hero.animator.set_frame_manual("idle", 1)
	_boss.position = Vector3( 4.1, 0.0, 0.0); _boss._set_facing(-1.0); _boss.animator.set_frame_manual("idle", 1)
	_director._sync_shadows_and_env()

	_use_lifted_cam = false; _apply_fixed_camera(false)
	await _wait_frames(6)
	var m_orig := _measure_hero_screen_metrics()
	_save_shot(out_dir.path_join("01a_v7_1_cam_b_orig_mode_c.png"))

	_use_lifted_cam = true; _apply_fixed_camera(true)
	await _wait_frames(6)
	var m_lifted := _measure_hero_screen_metrics()
	_save_shot(out_dir.path_join("01b_v7_1_cam_b_lifted_mode_c.png"))

	# Mode B (Low-FX Art Baseline) exact same lifted CAM B
	_sanctuary.set_render_mode(1)
	await _wait_frames(6)
	_save_shot(out_dir.path_join("01c_v7_1_cam_b_lifted_mode_b.png"))
	_sanctuary.set_render_mode(2)

	# 2. TARGETED P0/P1 CLOSE-UP VERIFICATION SHOTS (Side windows, Fixed Prie-Dieu + Calmed Oak, Pier Rings + Altar Dust, Rear Apse Moss!)
	_hero.visible = false; _boss.visible = false; _director._sync_shadows_and_env()
	# 2a: Left Colonnade Secondary Leaded Grisaille Windows (P0 #1) + Slimmed Pier Shaft (P1 #3)
	_cam.fov = 38.0; _cam.look_at_from_position(Vector3(-5.0, 7.4, 24.5), Vector3(-22.0, 9.2, 4.0), Vector3.UP)
	await _wait_frames(5); _save_shot(out_dir.path_join("02a_p0_side_grisaille_windows.png"))
	# 2b: Fixed Hollow Carved Oak Prie-Dieu (P1 #1 zero cushion clipping + P1 #2 calmed oak!)
	_cam.fov = 30.0; _cam.look_at_from_position(Vector3(-9.2, 2.0, 14.4), Vector3(-12.7, 0.72, 10.6), Vector3.UP)
	await _wait_frames(5); _save_shot(out_dir.path_join("02b_p1_fixed_prie_dieu_oak.png"))
	# 2c: Hero Altar Dust/Wear + Calmed Stairs + Slimmed Pier Shafts (P1 #3/#4/#5)
	_cam.fov = 36.0; _cam.look_at_from_position(Vector3(1.8, 4.4, 9.8), Vector3(0.0, 3.6, -2.2), Vector3.UP)
	await _wait_frames(5); _save_shot(out_dir.path_join("02c_p1_altar_stairs_calmed.png"))
	# 2d: Rear Apse Lower-Mid Multi-Block Moss Colonies + Sculpted Arches (P0 #3 + P1 #7)
	_cam.fov = 40.0; _cam.look_at_from_position(Vector3(-2.8, 7.6, 8.2), Vector3(-4.0, 7.8, -14.2), Vector3.UP)
	await _wait_frames(5); _save_shot(out_dir.path_join("02d_p0_rear_apse_moss_arches.png"))

	# 3. P0 #2 JUMP APEX & MOVEMENT AXIS CLEARANCE + P0 #4 HERO DARK-STEEL INTEGRATION!
	_hero.visible = true; _boss.visible = true
	_use_lifted_cam = true; _apply_fixed_camera(true)
	_hero.position = Vector3(-2.6, 2.05, 0.0); _hero._set_facing(1.0); _hero.animator.set_frame_manual("attack_air", 2)
	_boss.position = Vector3( 3.2, 0.00, 0.0); _boss._set_facing(-1.0); _boss.animator.set_frame_manual("attack_slam", 4)
	_director._sync_shadows_and_env()
	await _wait_frames(6)
	_save_shot(out_dir.path_join("03a_p0_jump_aerial_axis_clearance.png"))

	# Hero Dark-Gunmetal / Silver-Edge / Dark-Crimson Palette Close-up across 2 Lighting Zones (Cool Aisle vs Center Sun-Eye!)
	_boss.visible = false
	_hero.position = Vector3(-1.4, 0.0, 0.0); _hero._set_facing(1.0); _hero.animator.set_frame_manual("idle", 2)
	_director._sync_shadows_and_env()
	_cam.fov = 32.0; _cam.look_at_from_position(_hero.global_position + Vector3(0.0, 1.95, 6.2), _hero.global_position + Vector3(0.0, 1.15, 0.0), Vector3.UP)
	await _wait_frames(5); _save_shot(out_dir.path_join("03b_p0_hero_darksteel_center.png"))

	_hero.position = Vector3(-9.8, 0.0, 0.0); _hero._set_facing(1.0); _hero.animator.set_frame_manual("idle", 2)
	_director._sync_shadows_and_env()
	_cam.fov = 32.0; _cam.look_at_from_position(_hero.global_position + Vector3(1.8, 1.95, 6.2), _hero.global_position + Vector3(0.0, 1.15, 0.0), Vector3.UP)
	await _wait_frames(5); _save_shot(out_dir.path_join("03c_p0_hero_darksteel_aisle.png"))

	# 4. P2 THREE CLEARLY DIFFERENTIATED DEFENSIVE & FORGING FEEDBACK STATES (EXACT SAME CAM B!)
	_boss.visible = true
	_use_lifted_cam = true; _apply_fixed_camera(true)
	_hero.position = Vector3(-1.35, 0.0, 0.0); _hero._set_facing(1.0)
	_boss.position = Vector3( 1.55, 0.0, 0.0); _boss._set_facing(-1.0)
	var clash_pt := Vector3(-0.05, 1.32, 0.28)

	# 4a: NORMAL GUARD / BLOCK (Subdued cool-iron arc, dull sparks, NO boss stagger, blade unforged!)
	_hero.forge.reset(CombatTypes.RoughnessTier.MEDIUM); _hero._sync_weapon_shader()
	_hero.animator.set_frame_manual("parry_guard", 4)
	_boss.animator.set_frame_manual("attack_sweep", 5)
	_director.clear_projectiles()
	_director.execute_normal_guard(clash_pt, -1.0)
	_director._step_vfx(0.04)
	_director._sync_shadows_and_env()
	await _wait_frames(4); _save_shot(out_dir.path_join("04a_p2_vfx_normal_guard.png"))

	# 4b: PURE PERFECT PARRY (Razor-sharp 4-point golden collision starburst, NO forge heat, Boss staggered!)
	_hero.forge.reset(CombatTypes.RoughnessTier.MEDIUM); _hero._sync_weapon_shader()
	_hero.animator.set_frame_manual("parry_guard", 1)
	_boss.animator.set_frame_manual("attack_sweep", 5)
	_director.clear_projectiles()
	_director.execute_perfect_parry(clash_pt, false)
	_director._step_vfx(0.03)
	_director._sync_shadows_and_env()
	await _wait_frames(4); _save_shot(out_dir.path_join("04b_p2_vfx_perfect_parry.png"))

	# 4c: PARRY COMBAT FORGE (Coated blood >= 30 -> Molten incandescent blade edge + weapon-anchored surge + anvil embers!)
	_hero.forge.reset(CombatTypes.RoughnessTier.HIGH)
	_hero.forge.apply_active_blood_rite()
	_hero.animator.set_frame_manual("parry_guard", 2)
	_boss.animator.set_frame_manual("stagger", 1)
	_director.clear_projectiles()
	_director.execute_perfect_parry(clash_pt, false)
	_director._step_vfx(0.05)
	_director._sync_shadows_and_env()
	await _wait_frames(4); _save_shot(out_dir.path_join("04c_p2_vfx_parry_combat_forge.png"))

	# Close-up of Forged Crimson Bloodiron Blade Material State (let surge flash subside so quenched iron, glowing runes, molten edge & wet blood read 100% clearly!)
	_hero.forge.apply_active_blood_rite()  # Fresh arterial blood streak alongside forged molten runes!
	_hero._sync_weapon_shader()
	_hero.animator.set_frame_manual("idle", 2)
	_director._guard_timer = 0.0
	_director._parry_timer = 0.0
	_director._forge_timer = 0.0
	_director._hero_forge_heat = 0.68
	_director._step_vfx(0.02)
	_director._sync_shadows_and_env()
	_cam.fov = 26.0; _cam.look_at_from_position(_hero.global_position + Vector3(0.0, 1.78, 4.9), _hero.global_position + Vector3(-0.08, 1.24, 0.0), Vector3.UP)
	await _wait_frames(4); _save_shot(out_dir.path_join("04d_p2_forged_blade_closeup.png"))

	# 5. REAL PLAYABLE LIVE COMBAT FOOTAGE (150 frames @ 1280x720 30fps = 5.0s continuous live Hero vs Boss!)
	if OS.get_environment("CD_V7_1_CAPTURE_VIDEO") == "1":
		var fdir := out_dir.path_join("frames_real_combat")
		DirAccess.make_dir_recursive_absolute(fdir)
		win.size = Vector2i(1280, 720)
		_sanctuary.set_render_mode(2)
		_use_lifted_cam = true; _apply_fixed_camera(true)
		_reset_duel()
		_hero.set_input_enabled(false)
		_boss.set_ai_enabled(true)
		# Prime initial Blood Rite coat after 0.6s so viewer sees Blood Coating -> Perfect Parry -> Combat Forge -> Combo -> Jump!
		_hero.forge.apply_active_blood_rite()
		_hero._sync_weapon_shader()
		_status_lbl.visible = true
		_hud_visible = true
		_update_status_text()
		await _wait_frames(5)
		var total_f := 150
		var dt_f := 1.0 / 30.0
		for fi in range(total_f):
			var t := float(fi) * dt_f
			_drive_real_hero_pilot(dt_f, true)
			_director.step(dt_f)
			_sanctuary.step_ambiance(t, dt_f)
			_step_toast(dt_f)
			_apply_camera_with_trauma()
			_update_status_text()
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			_save_shot(fdir.path_join("f_%04d.png" % fi))
		print("[cathedral_v7_1] captured %d real playable combat frames!" % total_f)

	# 6. TRUE >= 60-SECOND CONTINUOUS REAL-COMBAT GPU PERFORMANCE SAMPLING (1600x900 Vulkan Forward+, VSync OFF!)
	var perf_sec_c := float(OS.get_environment("CD_V7_1_BENCH_SEC_C")) if OS.get_environment("CD_V7_1_BENCH_SEC_C") != "" else 62.0
	var perf_sec_b := float(OS.get_environment("CD_V7_1_BENCH_SEC_B")) if OS.get_environment("CD_V7_1_BENCH_SEC_B") != "" else 20.0
	win.size = Vector2i(1600, 900)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for k in _director.stats.keys():
		_director.stats[k] = 0

	var res_c := await _run_continuous_combat_benchmark("Mode C (Default HD-2D + Diorama Grade)", 2, perf_sec_c)
	var combat_stats_c := _director.stats.duplicate()
	var res_b := await _run_continuous_combat_benchmark("Mode B (Artistic HD-2D Low-FX Baseline)", 1, perf_sec_b)

	var report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"renderer": "Forward+ (Vulkan)",
		"resolution": [1600, 900],
		"vsync": "DISABLED",
		"camera_metrics": {
			"cam_b_v7_orig": m_orig,
			"cam_b_v7_1_lifted": m_lifted,
		},
		"real_combat_events_during_60s_mode_c": combat_stats_c,
		"benchmarks": {
			"mode_c_60s_plus": res_c,
			"mode_b_baseline": res_b,
		},
	}
	var jf := FileAccess.open(out_dir.path_join("v7_1_real_combat_perf_60s.json"), FileAccess.WRITE)
	jf.store_string(JSON.stringify(report, "\t"))
	jf.close()
	print("[cathedral_v7_1] 60s_perf: ", JSON.stringify(report))
	print("[cathedral_v7_1] ALL V7.1 CAPTURES & 60s+ BENCHMARK COMPLETE -> ", out_dir)
	get_tree().quit(0)
