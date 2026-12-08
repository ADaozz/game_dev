extends Node3D
## 验收测试 6-9 / 11-12 的测试场景驱动脚本。
## 作用：
##  1) 打印渲染器与 GPU 实际信息（证明 Forward+ 生效）
##  2) 打印体积雾 / 阴影视锥 / 最近邻过滤的实际运行时状态
##  3) 在真实 GPU 窗口中渲染若干帧后截图并退出

const DEFAULT_SHOT := "res://../reviews/screenshots/godot_forward_plus.png"

@onready var _env: Environment = $WorldEnvironment.environment
@onready var _label: Label = $HUD/InfoLabel


func _ready() -> void:
	var method := RenderingServer.get_current_rendering_method()
	print("[TEST] rendering_method = %s" % method)
	print("[TEST] adapter = %s" % RenderingServer.get_video_adapter_name())
	print("[TEST] vendor = %s" % RenderingServer.get_video_adapter_vendor())
	print("[TEST] api_version = %s" % RenderingServer.get_video_adapter_api_version())
	print("[TEST] display/headless = %s" % str(DisplayServer.get_name()))
	print("[TEST] volumetric_fog_enabled = %s" % str(_env.volumetric_fog_enabled))
	print("[TEST] volumetric_fog_density = %.4f" % _env.volumetric_fog_density)
	print("[TEST] ssao = %s / glow = %s" % [str(_env.ssao_enabled), str(_env.glow_enabled)])
	print("[TEST] sun_shadow = %s" % str($SunLight.shadow_enabled))
	print("[TEST] spot_shadow = %s / fog_energy = %.2f" % [str($FogSpot.shadow_enabled), $FogSpot.light_volumetric_fog_energy])
	var ground_mat: StandardMaterial3D = $Ground.material_override
	print("[TEST] ground_texture_filter = %d (0 = NEAREST)" % ground_mat.texture_filter)
	print("[TEST] ground_uv1_scale = %s" % str(ground_mat.uv1_scale))
	print("[TEST] glb_model_children = %d" % $TestModel.get_child_count())

	_label.text = "Godot %s  |  %s  |  %s\nForward+ / Vulkan  |  volumetric fog %s  |  ground filter %s" % [
		Engine.get_version_info()["string"],
		RenderingServer.get_video_adapter_vendor(),
		RenderingServer.get_video_adapter_name(),
		"ON" if _env.volumetric_fog_enabled else "OFF",
		"NEAREST" if ground_mat.texture_filter == BaseMaterial3D.TEXTURE_FILTER_NEAREST else "OTHER",
	]

	await _capture_and_maybe_quit()


func _capture_and_maybe_quit() -> void:
	if DisplayServer.get_name() == "headless":
		print("[TEST] headless mode: skip GPU screenshot")
		get_tree().quit(0)
		return

	var frames := int(OS.get_environment("CD_WARMUP_FRAMES")) if OS.get_environment("CD_WARMUP_FRAMES") != "" else 30
	for i in frames:
		await get_tree().process_frame

	await RenderingServer.frame_post_draw

	var shot_path := OS.get_environment("CD_SHOT_PATH")
	if shot_path == "":
		shot_path = DEFAULT_SHOT
	var abs_path := shot_path
	if shot_path.begins_with("res://"):
		abs_path = ProjectSettings.globalize_path(shot_path)

	var img := get_viewport().get_texture().get_image()
	img.save_png(abs_path)
	print("[TEST] screenshot saved = %s (%dx%d)" % [abs_path, img.get_width(), img.get_height()])

	if OS.get_environment("CD_AUTOQUIT") == "1":
		print("[TEST] autoquit")
		get_tree().quit(0)
