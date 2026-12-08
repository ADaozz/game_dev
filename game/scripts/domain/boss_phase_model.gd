class_name BossPhaseModel
extends RefCounted
## Pure domain model for Boss ('门之代行者') HP, 3-phase evolution, poise stagger,
## and Diegetic Central Stained Glass progressive shatter ratio!

const DEFAULT_MAX_HP: float = 1000.0
const PHASE_II_THRESHOLD: float = 0.70
const PHASE_III_THRESHOLD: float = 0.35

var max_hp: float = DEFAULT_MAX_HP
var current_hp: float = DEFAULT_MAX_HP
var max_poise: float = 140.0
var current_poise: float = 140.0
var phase: int = CombatTypes.BossPhase.VEILED


func reset(hp: float = DEFAULT_MAX_HP) -> void:
	max_hp = hp
	current_hp = hp
	current_poise = max_poise
	phase = CombatTypes.BossPhase.VEILED


func is_alive() -> bool:
	return current_hp > 0.0


func get_hp_ratio() -> float:
	return clampf(current_hp / maxf(1.0, max_hp), 0.0, 1.0)


func get_glass_damage_ratio() -> float:
	## Maps Boss missing HP cleanly into Central Stained Glass fracture & shatter progression:
	## 100%..88% HP -> hairline stress cracks only (0.0..0.06)
	## 88%..1% HP   -> progressive jagged glass panes shattering (0.06..0.90)
	## 0% HP        -> complete shatter (1.02) flooding nave with natural daylight!
	if current_hp <= 0.0:
		return 1.02
	var missing := 1.0 - get_hp_ratio()
	if missing < 0.08:
		return missing * 0.5
	return clampf(0.04 + (missing - 0.08) * 0.94, 0.0, 0.92)


func apply_hit(damage: float, poise_damage: float) -> Dictionary:
	## Returns {actual_damage, phase_changed, new_phase, staggered, defeated}.
	if not is_alive():
		return {"actual_damage": 0.0, "phase_changed": false, "new_phase": phase, "staggered": false, "defeated": false}

	var prev_phase := phase
	var actual := minf(current_hp, maxf(0.0, damage))
	current_hp = maxf(0.0, current_hp - actual)

	var ratio := get_hp_ratio()
	if ratio <= PHASE_III_THRESHOLD:
		phase = CombatTypes.BossPhase.GATE
	elif ratio <= PHASE_II_THRESHOLD:
		phase = CombatTypes.BossPhase.REVEALED
	else:
		phase = CombatTypes.BossPhase.VEILED

	var staggered := false
	current_poise -= maxf(0.0, poise_damage)
	if current_poise <= 0.0 and current_hp > 0.0:
		staggered = true
		current_poise = max_poise * (1.15 if phase >= CombatTypes.BossPhase.REVEALED else 1.0)

	return {
		"actual_damage": actual,
		"phase_changed": phase != prev_phase,
		"new_phase": phase,
		"staggered": staggered,
		"defeated": current_hp <= 0.0,
	}
