extends Node3D
## Dedicated Forward+ Lighting, Stained-Glass Floor Projection, Volumetric Fog, and
## Dynamic Shatter Verification Scene (lighting_lab.tscn).

@onready var _sanctuary: CathedralAssembler = $Sanctuary
@onready var _camera: Camera3D = $Camera3D
@onready var _probe: MeshInstance3D = $CharacterLightProbe


func _ready() -> void:
	_sanctuary.build_sanctuary()

	var mode := OS.get_environment("CD_MODE")
	if mode == "still_art":
		_sanctuary.stained_glass_rig.set_damage_ratio(0.0, false)
		_sanctuary.candelabra_rack.set_lit_candles(6)
		_probe.visible = false
	elif mode == "cracked_50":
		_sanctuary.stained_glass_rig.set_damage_ratio(0.48, false)
		_sanctuary.candelabra_rack.set_lit_candles(4)
		_probe.position = Vector3(0.0, 1.0, 0.0)
	elif mode == "shattered_100":
		_sanctuary.stained_glass_rig.set_damage_ratio(1.0, false)
		_sanctuary.candelabra_rack.set_lit_candles(2)
		_probe.position = Vector3(-1.8, 1.0, 0.0)
	else:
		# Default intact monumental sanctuary with 1.92m Hero-scale probe standing left of dais (like concept art!)
		_sanctuary.stained_glass_rig.set_damage_ratio(0.0, false)
		_sanctuary.candelabra_rack.set_lit_candles(6)
		_probe.position = Vector3(-6.8, 0.96, 0.0)

	print("[LIGHTING_LAB] mode=%s renderer=%s" % [mode, RenderingServer.get_current_rendering_method()])
	await _maybe_capture()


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
	print("[LIGHTING_LAB] saved %s (%dx%d)" % [shot_path, img.get_width(), img.get_height()])
	if OS.get_environment("CD_AUTOQUIT") == "1":
		get_tree().quit(0)
