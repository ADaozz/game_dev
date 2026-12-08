extends Node3D
## Dedicated Animation & Combat-Forging Shader Lab (anim_lab.tscn).
## Close-up inspection of Hero & Boss normal-mapped sprites under real Forward+ stained-glass
## projector lighting, shadow casting, dual-blood blade forging shader, and 3D Phase II/III rings!

@onready var _sanctuary: CathedralAssembler = $Sanctuary
@onready var _camera: Camera3D = $Camera3D
@onready var _hud_label: Label = $HUD/LabInfo

var _hero_anim: PixelSpriteAnimator
var _boss: BossController
var _hero_anims: Array[String] = []
var _boss_anims: Array[String] = []
var _h_idx: int = 0
var _b_idx: int = 0
var _forge_preset: int = 0
var _boss_phase: int = CombatTypes.BossPhase.VEILED


func _ready() -> void:
	_sanctuary.build_sanctuary()

	# Place Hero & Boss close-up inside the vivid stained-glass light pool on nave flagstones!
	var hero_root := Node3D.new()
	hero_root.position = Vector3(-2.1, 0.0, 0.0)
	add_child(hero_root)
	_hero_anim = PixelSpriteAnimator.new()
	hero_root.add_child(_hero_anim)
	_hero_anim.setup_from_dir("res://assets/sprites/hero", false, 1.15)
	_hero_anims = _hero_anim.get_animation_names()

	_boss = BossController.new()
	add_child(_boss)
	_boss.setup(null, hero_root)
	_boss.set_ai_enabled(false)
	_boss.position = Vector3(2.2, 0.0, 0.0)
	_boss_anims = _boss.animator.get_animation_names()

	var mode := OS.get_environment("CD_MODE")
	if mode == "closeup_forged":
		# Showcase Hero Crimson-Forged Heavy Rend vs Boss Phase III Gate!
		_hero_anim.set_frame_manual("attack_heavy", 5)
		_hero_anim.set_weapon_forge_visuals(2, 0.85, 0.35, 3, CombatTypes.ForgePath.CRIMSON)
		_boss.force_visual_phase(CombatTypes.BossPhase.GATE)
		_boss.animator.set_frame_manual("phase_shift", 5)
		_sanctuary.stained_glass_rig.set_damage_ratio(0.62, false)
		_hud_label.text = "ANIM LAB  |  Hero: attack_heavy #5 (Crimson Forge T3 + Dual Blood)  |  Boss: Phase III Gate"
	else:
		_hero_anim.set_frame_manual("attack_light_1", 3)
		_hero_anim.set_weapon_forge_visuals(1, 0.90, 0.0, 1, CombatTypes.ForgePath.CRIMSON)
		_boss.force_visual_phase(CombatTypes.BossPhase.REVEALED)
		_boss.animator.set_frame_manual("attack_sweep", 5)
		_hud_label.text = "ANIM LAB  |  [1/2] Hero Anim  [3/4] Boss Anim  [F] Cycle Blood/Forge  [P] Boss Phase"

	await _maybe_capture()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1:
				_h_idx = (_h_idx - 1 + _hero_anims.size()) % _hero_anims.size()
				_hero_anim.play(_hero_anims[_h_idx], true)
			KEY_2:
				_h_idx = (_h_idx + 1) % _hero_anims.size()
				_hero_anim.play(_hero_anims[_h_idx], true)
			KEY_3:
				_b_idx = (_b_idx - 1 + _boss_anims.size()) % _boss_anims.size()
				_boss.animator.play(_boss_anims[_b_idx], true)
			KEY_4:
				_b_idx = (_b_idx + 1) % _boss_anims.size()
				_boss.animator.play(_boss_anims[_b_idx], true)
			KEY_F:
				_forge_preset = (_forge_preset + 1) % 5
				_apply_forge_preset()
			KEY_P:
				_boss_phase = (_boss_phase % 3) + 1
				_boss.force_visual_phase(_boss_phase)
		_refresh_label()


func _apply_forge_preset() -> void:
	match _forge_preset:
		0: _hero_anim.set_weapon_forge_visuals(1, 0.0, 0.0, 0, 0)
		1: _hero_anim.set_weapon_forge_visuals(2, 0.95, 0.0, 0, 0)
		2: _hero_anim.set_weapon_forge_visuals(2, 0.0, 0.95, 0, 0)
		3: _hero_anim.set_weapon_forge_visuals(1, 0.6, 0.2, 3, CombatTypes.ForgePath.CRIMSON)
		4: _hero_anim.set_weapon_forge_visuals(0, 0.2, 0.7, 3, CombatTypes.ForgePath.ASTRAL)


func _refresh_label() -> void:
	_hud_label.text = "ANIM LAB | Hero: %s | Boss: %s (Phase %d) | Forge Preset: %d" % [
		_hero_anim.current_anim, _boss.animator.current_anim, _boss_phase, _forge_preset
	]


func _process(delta: float) -> void:
	if _boss:
		_boss.step_simulation(delta)


func _maybe_capture() -> void:
	if DisplayServer.get_name() == "headless":
		get_tree().quit(0)
		return
	var shot_path := OS.get_environment("CD_SHOT_PATH")
	if shot_path == "":
		return
	var warmup := int(OS.get_environment("CD_WARMUP_FRAMES")) if OS.get_environment("CD_WARMUP_FRAMES") != "" else 30
	for _i in range(warmup):
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(shot_path)
	print("[ANIM_LAB] saved %s (%dx%d)" % [shot_path, img.get_width(), img.get_height()])
	if OS.get_environment("CD_AUTOQUIT") == "1":
		get_tree().quit(0)
