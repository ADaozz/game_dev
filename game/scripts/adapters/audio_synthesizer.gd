class_name GothicAudio
extends Node
## Lightweight WAV SFX & seamless cathedral drone ambience manager with pooled voices.

const SFX_FILES := {
	"footstep": "res://assets/audio/footstep_stone.wav",
	"swing_light": "res://assets/audio/sword_swing_light.wav",
	"swing_heavy": "res://assets/audio/sword_swing_heavy.wav",
	"hit": "res://assets/audio/hit_impact.wav",
	"parry_forge": "res://assets/audio/parry_forge_clang.wav",
	"blood_rite": "res://assets/audio/blood_rite_draw.wav",
	"glass_crack": "res://assets/audio/glass_crack.wav",
	"glass_shatter": "res://assets/audio/glass_shatter.wav",
	"candle_snuff": "res://assets/audio/candle_snuff.wav",
	"boss_cast": "res://assets/audio/boss_cast.wav",
	"dodge": "res://assets/audio/dodge_roll.wav",
}

var _streams: Dictionary = {}
var _pool: Array[AudioStreamPlayer] = []
var _pool_idx: int = 0
var _ambience: AudioStreamPlayer


func _ready() -> void:
	for k in SFX_FILES.keys():
		var path: String = SFX_FILES[k]
		if ResourceLoader.exists(path):
			_streams[k] = load(path)
	for i in range(10):
		var p := AudioStreamPlayer.new()
		add_child(p)
		_pool.append(p)

	var amb_path := "res://assets/audio/ambience_sanctuary.wav"
	if ResourceLoader.exists(amb_path) and DisplayServer.get_name() != "headless":
		_ambience = AudioStreamPlayer.new()
		var s := load(amb_path)
		if s is AudioStreamWAV:
			s.loop_mode = AudioStreamWAV.LOOP_FORWARD
			s.loop_end = int(s.get_length() * s.mix_rate)
		_ambience.stream = s
		_ambience.volume_db = -14.0
		add_child(_ambience)
		_ambience.play()


func play_sfx(key: String, volume_db: float = -4.0, pitch_jitter: float = 0.06) -> void:
	if DisplayServer.get_name() == "headless" or not _streams.has(key) or _pool.is_empty():
		return
	var p := _pool[_pool_idx]
	_pool_idx = (_pool_idx + 1) % _pool.size()
	p.stream = _streams[key]
	p.volume_db = volume_db
	p.pitch_scale = randf_range(1.0 - pitch_jitter, 1.0 + pitch_jitter)
	p.play()
