extends Node3D
## Main Playable Single-Scene Demo: THE HERETICAL SANCTUARY (异神圣堂)
## Diegetic-First UI:
##   - Hero HP  -> 6 Flickering Candles on Flanking Cathedral Candelabras (left-to-right snuff)
##   - Boss HP  -> Central Triptych Stained Glass (vibrates, cracks, shatters into natural daylight)
##   - Forging  -> Visible directly on the Greatsword blade (roughness, wet crimson/astral blood, forged runes)
## Zero permanent arcade health bars or numerical clutter during battle!

@onready var _sanctuary: CathedralAssembler = $Sanctuary
@onready var _camera: CameraRig = $CameraRig
@onready var _title_panel: Control = $OverlayUI/TitleOverlay
@onready var _ending_panel: Control = $OverlayUI/EndingOverlay
@onready var _ending_title: Label = $OverlayUI/EndingOverlay/VBox/EndingTitle
@onready var _ending_sub: Label = $OverlayUI/EndingOverlay/VBox/EndingSub
@onready var _controls_scrim: ColorRect = $OverlayUI/ControlsScrim
@onready var _controls_bar: Label = $OverlayUI/ControlsHint
@onready var _toast_label: Label = $OverlayUI/DiegeticToast
@onready var _blade_whisper: Label = $OverlayUI/BladeStateWhisper

var _audio: GothicAudio
var _hero: HeroController
var _boss: BossController
var _director: CombatDirector

enum GameFlow { TITLE, PLAYING, VICTORY, DEFEAT }
var _flow: int = GameFlow.TITLE
var _toast_timer: float = 0.0
var _hints_visible: bool = true
var _qa_pose_frozen: bool = false
var _frame_count: int = 0
var _fps_accum: float = 0.0


func _ready() -> void:
	_sanctuary.build_sanctuary()

	_audio = GothicAudio.new()
	_audio.name = "GothicAudio"
	add_child(_audio)

	_hero = HeroController.new()
	_hero.name = "Hero"
	add_child(_hero)
	_hero.setup(_audio)

	_boss = BossController.new()
	_boss.name = "Boss"
	add_child(_boss)
	_boss.setup(_audio, _hero)

	_director = CombatDirector.new()
	_director.name = "CombatDirector"
	add_child(_director)
	_director.setup(_hero, _boss, _sanctuary, _camera, _audio)

	_hero.hero_died.connect(_on_hero_died)
	_hero.forge_state_changed.connect(_on_forge_state_changed)
	_boss.boss_defeated.connect(_on_boss_defeated)
	_director.combat_event_logged.connect(_show_toast)

	_enter_title_state()
	_on_forge_state_changed(_hero.forge)

	var mode := OS.get_environment("CD_MODE")
	if mode != "":
		_apply_automated_qa_mode(mode)
		await _capture_and_quit()


func _enter_title_state() -> void:
	_flow = GameFlow.TITLE
	_qa_pose_frozen = false
	_hero.set_input_enabled(false)
	_boss.set_ai_enabled(false)
	_title_panel.visible = true
	_ending_panel.visible = false
	_controls_scrim.visible = false
	_controls_bar.visible = false
	_blade_whisper.visible = false
	_toast_label.visible = false


func _start_battle() -> void:
	_flow = GameFlow.PLAYING
	_qa_pose_frozen = false
	_director.clear_projectiles()
	_hero.reset_hero(Vector3(-6.2, 0.0, 0.0))
	_boss.reset_boss(Vector3(5.8, 0.0, 0.0))
	_hero.set_input_enabled(true)
	_boss.set_ai_enabled(true)
	_title_panel.visible = false
	_ending_panel.visible = false
	_controls_scrim.visible = _hints_visible
	_controls_bar.visible = _hints_visible
	_blade_whisper.visible = _hints_visible


func _on_hero_died() -> void:
	if _flow != GameFlow.PLAYING:
		return
	_flow = GameFlow.DEFEAT
	_boss.set_ai_enabled(false)
	_ending_title.text = "THE LAST FLAME FADES"
	_ending_title.add_theme_color_override("font_color", Color(0.86, 0.34, 0.36))
	_ending_sub.text = "All six sanctuary candles have extinguished.   [R] Rise Again"
	_ending_panel.visible = true


func _on_boss_defeated() -> void:
	if _flow != GameFlow.PLAYING:
		return
	_flow = GameFlow.VICTORY
	_hero.set_input_enabled(true)  # Let player walk freely through the sunlit shattered sanctuary!
	_director.clear_projectiles()
	_ending_title.text = "THE GLASS BREAKS"
	_ending_title.add_theme_color_override("font_color", Color(0.95, 0.88, 0.72))
	_ending_sub.text = "Daylight enters the Heretical Sanctuary.   [R] Duel Again"
	_ending_panel.visible = true


func _show_toast(msg: String, col: Color) -> void:
	_toast_label.text = msg
	_toast_label.add_theme_color_override("font_color", col)
	_toast_label.modulate.a = 1.0
	_toast_label.visible = true
	_toast_timer = 2.4


func _on_forge_state_changed(f: WeaponForgeModel) -> void:
	var r_names := ["HONED", "WEATHERED", "PITTED"]
	var p_names := ["UNFORGED", "BLOODIRON", "STAR-RENDING", "COVENANT"]
	var tier_str := " T%d" % f.forge_tier if f.forge_tier > 0 else ""
	_blade_whisper.text = "BLADE: %s · %s%s" % [r_names[f.roughness], p_names[f.forge_path], tier_str]


func _unhandled_input(event: InputEvent) -> void:
	if _flow == GameFlow.TITLE:
		if (event is InputEventKey and event.pressed and not event.echo) or (event is InputEventMouseButton and event.pressed):
			_start_battle()
			return

	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_R:
			_start_battle()
			return
		elif event.keycode == KEY_H:
			_hints_visible = not _hints_visible
			var show_hints := _hints_visible and _flow == GameFlow.PLAYING
			_controls_scrim.visible = show_hints
			_controls_bar.visible = show_hints
			_blade_whisper.visible = show_hints
			return
		elif event.keycode == KEY_ESCAPE:
			get_tree().quit(0)
			return

	if _flow in [GameFlow.PLAYING, GameFlow.VICTORY]:
		_hero.handle_input_event(event)


func _process(delta: float) -> void:
	_frame_count += 1
	_fps_accum += delta
	if _toast_timer > 0.0:
		_toast_timer -= delta
		if _toast_timer < 0.6:
			_toast_label.modulate.a = clampf(_toast_timer / 0.6, 0.0, 1.0)
		if _toast_timer <= 0.0:
			_toast_label.visible = false

	if _qa_pose_frozen:
		# Hold deterministic attack/parry animation keyframes while living cathedral ambiance & 3D rings tick!
		_boss.animate_artifacts_only(delta)
		_camera.track_fighters(_hero.position, _boss.position, _hero.facing, _boss.model.is_alive(), delta)
	elif _flow == GameFlow.PLAYING or _flow == GameFlow.VICTORY or _flow == GameFlow.DEFEAT:
		_director.step(delta)
	else:
		# Title screen gentle idle cathedral living ambiance
		_camera.track_fighters(_hero.position, _boss.position, 1.0, true, delta)


func _apply_automated_qa_mode(mode: String) -> void:
	## Deterministic gameplay states for real GPU visual QA & performance profiling!
	match mode:
		"title":
			_enter_title_state()
			_hero.position = Vector3(-6.4, 0.0, 0.0)
			_boss.position = Vector3(5.8, 0.0, 0.0)
		"combat_phase1":
			_start_battle()
			_qa_pose_frozen = true
			_boss.set_ai_enabled(false)
			_hero.set_input_enabled(false)
			_hero.position = Vector3(-2.4, 0.0, 0.0)
			_boss.position = Vector3(1.8, 0.0, 0.0)
			_hero.animator.set_frame_manual("attack_light_1", 3)
			_boss.animator.set_frame_manual("attack_sweep", 2)
		"combat_phase2_forged":
			_start_battle()
			_qa_pose_frozen = true
			_boss.set_ai_enabled(false)
			_hero.set_input_enabled(false)
			_hero.position = Vector3(-1.8, 0.0, 0.0)
			_boss.position = Vector3(2.4, 0.0, 0.0)
			_hero.vitals.current_candles = 4
			_sanctuary.candelabra_rack.set_lit_candles(4)
			_hero.forge.apply_active_blood_rite()
			_hero.forge.trigger_perfect_parry_forge()
			_hero.forge.apply_active_blood_rite()
			_hero._sync_weapon_shader()
			_on_forge_state_changed(_hero.forge)
			_hero.animator.set_frame_manual("attack_heavy", 5)
			_boss.force_visual_phase(CombatTypes.BossPhase.REVEALED)
			_boss.animator.set_frame_manual("attack_slam", 5)
			_sanctuary.stained_glass_rig.set_damage_ratio(0.45, false)
			_show_toast("FORGED · JUDGMENT BLOODIRON [T1]", Color(1.0, 0.28, 0.22))
		"combat_phase3_gate":
			_start_battle()
			_qa_pose_frozen = true
			_boss.set_ai_enabled(false)
			_hero.set_input_enabled(false)
			_hero.position = Vector3(-2.7, 0.0, 0.0)
			_boss.position = Vector3(1.8, 0.0, 0.0)
			_hero.vitals.current_candles = 2
			_sanctuary.candelabra_rack.set_lit_candles(2)
			_hero.forge.apply_boss_blood_from_special_attack(CombatTypes.AttackKind.HEAVY)
			_hero.forge.trigger_perfect_parry_forge()
			_hero.forge.apply_boss_blood_from_special_attack(CombatTypes.AttackKind.HEAVY)
			_hero._sync_weapon_shader()
			_on_forge_state_changed(_hero.forge)
			_hero.animator.set_frame_manual("parry_guard", 2)
			_boss.force_visual_phase(CombatTypes.BossPhase.GATE)
			_boss.animator.set_frame_manual("phase_shift", 5)
			_sanctuary.stained_glass_rig.set_damage_ratio(0.78, false)
			_show_toast("III · THE GATE OPENS", Color(1.0, 0.78, 0.42))
		"victory_daylight":
			_start_battle()
			_qa_pose_frozen = true
			_boss.set_ai_enabled(false)
			_hero.set_input_enabled(false)
			_hero.position = Vector3(-3.8, 0.0, 0.0)
			_boss.position = Vector3(3.4, 0.0, 0.0)
			_hero.vitals.current_candles = 3
			_sanctuary.candelabra_rack.set_lit_candles(3)
			_boss.animator.set_frame_manual("death", 11)
			_sanctuary.stained_glass_rig.set_damage_ratio(1.02, false)
			_on_boss_defeated()


func _capture_and_quit() -> void:
	if DisplayServer.get_name() == "headless":
		get_tree().quit(0)
		return
	var shot_path := OS.get_environment("CD_SHOT_PATH")
	var warmup := int(OS.get_environment("CD_WARMUP_FRAMES")) if OS.get_environment("CD_WARMUP_FRAMES") != "" else 35
	_frame_count = 0
	_fps_accum = 0.0
	for _i in range(warmup):
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var avg_fps := float(_frame_count) / maxf(0.001, _fps_accum)
	print("[MAIN_QA] mode=%s renderer=%s avg_fps=%.1f" % [
		OS.get_environment("CD_MODE"), RenderingServer.get_current_rendering_method(), avg_fps
	])
	if shot_path != "":
		var img := get_viewport().get_texture().get_image()
		img.save_png(shot_path)
		print("[MAIN_QA] saved %s (%dx%d)" % [shot_path, img.get_width(), img.get_height()])
	if OS.get_environment("CD_AUTOQUIT") == "1":
		get_tree().quit(0)
