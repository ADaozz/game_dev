class_name PixelSpriteAnimator
extends MeshInstance3D
## Drives an HD-2D 3D-to-2D normal-mapped pixel character quad with exact frame timing,
## world-space foot-baseline alignment, horizontal facing flip (with tangent normal flip!),
## real shadow casting, hit/parry flash, and dynamic Combat Forging blade shader uniforms!

signal animation_finished(anim_name: String)
signal frame_changed(anim_name: String, frame_index: int)

const SHADER_CHAR := preload("res://shaders/pixel_character.gdshader")

var _mat: ShaderMaterial
var _meta: Dictionary = {}
var _anims: Dictionary = {}

var current_anim: String = "idle"
var current_frame: int = 0
var _frame_timer: float = 0.0
var _speed_scale: float = 1.0
var _playing: bool = true
var facing_right: bool = true

var _hit_flash: float = 0.0
var _parry_flash: float = 0.0
var _time_sec: float = 0.0


func setup_from_dir(sprite_dir: String, is_boss: bool = false, visual_scale: float = 1.0) -> void:
	var meta_path := sprite_dir.path_join("animations.json")
	var txt := FileAccess.get_file_as_string(meta_path)
	var parsed = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		push_error("[PixelSpriteAnimator] Failed to parse %s" % meta_path)
		return
	_meta = parsed
	_anims = _meta.get("animations", {})

	var fw := float(_meta.get("frame_width", 160))
	var fh := float(_meta.get("frame_height", 128))
	var px_size := float(_meta.get("pixel_size", 0.025)) * visual_scale
	var world_w := fw * px_size
	var world_h := fh * px_size
	var foot_px := float(_meta.get("foot_baseline_y", fh - 14.0))
	# Shift quad upward so exact foot_baseline_y rests strictly at parent's Y = 0.0!
	var foot_offset_from_bottom := (fh - foot_px) * px_size
	position.y = world_h * 0.5 - foot_offset_from_bottom

	var quad := QuadMesh.new()
	quad.size = Vector2(world_w, world_h)
	mesh = quad
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

	var alb_tex: Texture2D = load(sprite_dir.path_join(String(_meta["albedo_sheet"])))
	var nrm_tex: Texture2D = load(sprite_dir.path_join(String(_meta["normal_sheet"])))
	var mat_tex: Texture2D = load(sprite_dir.path_join(String(_meta["material_sheet"])))

	_mat = ShaderMaterial.new()
	_mat.shader = SHADER_CHAR
	_mat.set_shader_parameter("albedo_sheet", alb_tex)
	_mat.set_shader_parameter("normal_sheet", nrm_tex)
	_mat.set_shader_parameter("material_sheet", mat_tex)
	_mat.set_shader_parameter("sheet_grid", Vector2(float(_meta["cols"]), float(_meta["rows"])))
	_mat.set_shader_parameter("frame_coord", Vector2(0.0, 0.0))
	_mat.set_shader_parameter("flip_x", 0.0)
	_mat.set_shader_parameter("phase_emissive_boost", 0.65 if is_boss else 0.0)
	_mat.set_shader_parameter("rim_tint", Color(0.58, 0.44, 0.88) if is_boss else Color(0.46, 0.38, 0.66))
	_mat.set_shader_parameter("rim_strength", 0.28 if is_boss else 0.22)
	material_override = _mat

	play("idle", true)


func play(anim_name: String, force_restart: bool = false, speed_scale: float = 1.0) -> void:
	if not _anims.has(anim_name):
		return
	if anim_name == current_anim and not force_restart and _playing:
		_speed_scale = speed_scale
		return
	current_anim = anim_name
	current_frame = 0
	_frame_timer = 0.0
	_speed_scale = speed_scale
	_playing = true
	_push_frame_uniform()
	frame_changed.emit(current_anim, current_frame)


func set_frame_manual(anim_name: String, frame_idx: int) -> void:
	if not _anims.has(anim_name):
		return
	var info: Dictionary = _anims[anim_name]
	current_anim = anim_name
	current_frame = clampi(frame_idx, 0, int(info["frames"]) - 1)
	_playing = false
	_push_frame_uniform()


func set_facing_right(is_right: bool) -> void:
	facing_right = is_right
	if _mat:
		_mat.set_shader_parameter("flip_x", 0.0 if facing_right else 1.0)


func trigger_hit_flash(amount: float = 1.0) -> void:
	_hit_flash = maxf(_hit_flash, amount)


func trigger_parry_flash(amount: float = 1.0) -> void:
	_parry_flash = maxf(_parry_flash, amount)


func set_weapon_forge_visuals(roughness_tier: int, player_blood_norm: float, boss_blood_norm: float, forge_tier: int, forge_path: int) -> void:
	if _mat == null:
		return
	_mat.set_shader_parameter("weapon_roughness_tier", float(roughness_tier))
	_mat.set_shader_parameter("player_blood", clampf(player_blood_norm, 0.0, 1.0))
	_mat.set_shader_parameter("boss_blood", clampf(boss_blood_norm, 0.0, 1.0))
	_mat.set_shader_parameter("forge_tier", forge_tier)
	_mat.set_shader_parameter("forge_path", forge_path)


func set_boss_emissive_boost(boost: float) -> void:
	if _mat:
		_mat.set_shader_parameter("phase_emissive_boost", boost)


func get_animation_names() -> Array[String]:
	var out: Array[String] = []
	for k in _anims.keys():
		out.append(String(k))
	return out


func get_frame_count(anim_name: String) -> int:
	if not _anims.has(anim_name):
		return 0
	return int(_anims[anim_name]["frames"])


func _push_frame_uniform() -> void:
	if _mat == null or not _anims.has(current_anim):
		return
	var row := int(_anims[current_anim]["row"])
	_mat.set_shader_parameter("frame_coord", Vector2(float(current_frame), float(row)))


func _process(delta: float) -> void:
	_time_sec += delta
	if _hit_flash > 0.001:
		_hit_flash = maxf(0.0, _hit_flash - delta * 6.5)
	if _parry_flash > 0.001:
		_parry_flash = maxf(0.0, _parry_flash - delta * 4.2)
	if _mat:
		_mat.set_shader_parameter("hit_flash", _hit_flash)
		_mat.set_shader_parameter("parry_flash", _parry_flash)
		_mat.set_shader_parameter("time_sec", _time_sec)

	if not _playing or not _anims.has(current_anim):
		return
	var info: Dictionary = _anims[current_anim]
	var fps := float(info.get("fps", 12.0)) * _speed_scale
	if fps <= 0.01:
		return
	var step := 1.0 / fps
	_frame_timer += delta
	while _frame_timer >= step:
		_frame_timer -= step
		var total := int(info["frames"])
		if current_frame + 1 < total:
			current_frame += 1
			_push_frame_uniform()
			frame_changed.emit(current_anim, current_frame)
		else:
			if bool(info.get("loop", false)):
				current_frame = 0
				_push_frame_uniform()
				frame_changed.emit(current_anim, current_frame)
			else:
				_playing = false
				animation_finished.emit(current_anim)
				break
