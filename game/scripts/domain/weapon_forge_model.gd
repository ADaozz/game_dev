class_name WeaponForgeModel
extends RefCounted
## Pure domain model for 'Combat Forging (战斗内锻造)' as specified in design/09.
## Tracks weapon roughness, dual blood coating (Player + Boss), temporary blood buffs,
## attack blood consumption, and Perfect Parry -> Permanent Combat Forging transformations.

const MAX_BLOOD_CAPACITY: float = 100.0
const MIN_FORGE_BLOOD: float = 30.0
const MAX_FORGE_TIER: int = 3
const ATTACK_BLOOD_COST: float = 10.0

var roughness: int = CombatTypes.RoughnessTier.MEDIUM
var player_blood: float = 0.0
var boss_blood: float = 0.0
var forge_tier: int = 0
var forge_path: int = CombatTypes.ForgePath.NONE
var covenant_heavy_hits: int = 0


func reset(initial_roughness: int = CombatTypes.RoughnessTier.MEDIUM) -> void:
	roughness = initial_roughness
	player_blood = 0.0
	boss_blood = 0.0
	forge_tier = 0
	forge_path = CombatTypes.ForgePath.NONE
	covenant_heavy_hits = 0


func cycle_roughness() -> int:
	roughness = (roughness + 1) % 3
	return roughness


func get_blood_attach_multiplier() -> float:
	match roughness:
		CombatTypes.RoughnessTier.LOW:
			return 0.72
		CombatTypes.RoughnessTier.HIGH:
			return 1.35
		_:
			return 1.00


func get_total_blood() -> float:
	return player_blood + boss_blood


func get_player_blood_ratio() -> float:
	var total := get_total_blood()
	if total <= 0.001:
		return 0.0
	return player_blood / total


func get_boss_blood_ratio() -> float:
	var total := get_total_blood()
	if total <= 0.001:
		return 0.0
	return boss_blood / total


func _add_blood_clamped(add_player: float, add_boss: float) -> void:
	var p_new := maxf(0.0, player_blood + add_player)
	var b_new := maxf(0.0, boss_blood + add_boss)
	var sum := p_new + b_new
	if sum > MAX_BLOOD_CAPACITY:
		# Preserve newly introduced blood ratio by displacing oldest excess proportionally
		var scale := MAX_BLOOD_CAPACITY / sum
		p_new *= scale
		b_new *= scale
	player_blood = p_new
	boss_blood = b_new


func apply_active_blood_rite() -> float:
	## Active Player Blood attachment (Blood Rite action).
	var added := 46.0 * get_blood_attach_multiplier()
	_add_blood_clamped(added, 0.0)
	return added


func apply_passive_hurt_blood(damage_candles: int) -> float:
	## Passive Player Blood attachment scaled by damage taken.
	if damage_candles <= 0:
		return 0.0
	var added := float(damage_candles) * 20.0 * get_blood_attach_multiplier()
	_add_blood_clamped(added, 0.0)
	return added


func apply_boss_blood_from_special_attack(attack_kind: int) -> float:
	## Boss Blood is ONLY acquired via specific special strikes (Heavy Rend or Aerial Cleave),
	## never from basic light attacks!
	if attack_kind != CombatTypes.AttackKind.HEAVY and attack_kind != CombatTypes.AttackKind.AERIAL:
		return 0.0
	var base_gain := 36.0 if attack_kind == CombatTypes.AttackKind.HEAVY else 26.0
	var added := base_gain * get_blood_attach_multiplier()
	_add_blood_clamped(0.0, added)
	return added


func consume_blood_on_attack(attack_kind: int) -> Dictionary:
	## Attacks consume coated blood proportionally to fuel temporary buffs!
	## Returns computed multipliers {damage_mult, poise_mult, speed_mult, heal_candle}.
	var mults := compute_combat_multipliers()
	var total := get_total_blood()
	if total > 0.001:
		var cost := ATTACK_BLOOD_COST * (1.25 if attack_kind == CombatTypes.AttackKind.HEAVY else 1.0)
		var actual := minf(total, cost)
		var p_frac := player_blood / total
		player_blood = maxf(0.0, player_blood - actual * p_frac)
		boss_blood = maxf(0.0, boss_blood - actual * (1.0 - p_frac))

	var heal_candle := false
	if forge_path == CombatTypes.ForgePath.COVENANT and forge_tier >= 1 and attack_kind == CombatTypes.AttackKind.HEAVY:
		covenant_heavy_hits += 1
		if covenant_heavy_hits >= 2:
			covenant_heavy_hits = 0
			heal_candle = true

	mults["heal_candle"] = heal_candle
	return mults


func compute_combat_multipliers() -> Dictionary:
	## Combines Roughness base sharpness + Temporary Blood Buff + Permanent Forged Tier bonuses!
	var base_dmg := 1.08 if roughness == CombatTypes.RoughnessTier.LOW else 1.0
	var temp_dmg := (player_blood / MAX_BLOOD_CAPACITY) * 0.28 + (boss_blood / MAX_BLOOD_CAPACITY) * 0.12
	var temp_poise := (boss_blood / MAX_BLOOD_CAPACITY) * 0.32 + (player_blood / MAX_BLOOD_CAPACITY) * 0.10
	var temp_speed := (boss_blood / MAX_BLOOD_CAPACITY) * 0.10

	var forge_dmg := 0.0
	var forge_poise := 0.0
	var forge_speed := 0.0
	var t := float(forge_tier)
	match forge_path:
		CombatTypes.ForgePath.CRIMSON:
			forge_dmg = 0.18 * t
			forge_poise = 0.08 * t
		CombatTypes.ForgePath.ASTRAL:
			forge_dmg = 0.10 * t
			forge_poise = 0.24 * t
			forge_speed = 0.10 * t
		CombatTypes.ForgePath.COVENANT:
			forge_dmg = 0.14 * t
			forge_poise = 0.16 * t
			forge_speed = 0.05 * t

	return {
		"damage_mult": base_dmg + temp_dmg + forge_dmg,
		"poise_mult": 1.0 + temp_poise + forge_poise,
		"speed_mult": 1.0 + temp_speed + forge_speed,
	}


func trigger_perfect_parry_forge() -> CombatTypes.ForgeResult:
	## Perfect Parry triggers Combat Forging when sufficient blood coats the blade!
	var res := CombatTypes.ForgeResult.new()
	var total := get_total_blood()
	if total < MIN_FORGE_BLOOD:
		res.forged = false
		res.new_tier = forge_tier
		res.path = forge_path
		res.reason = "insufficient_blood"
		return res

	var p_ratio := get_player_blood_ratio()
	var new_path := CombatTypes.ForgePath.COVENANT
	if p_ratio >= 0.62:
		new_path = CombatTypes.ForgePath.CRIMSON
	elif p_ratio <= 0.38:
		new_path = CombatTypes.ForgePath.ASTRAL

	res.consumed_player_blood = player_blood
	res.consumed_boss_blood = boss_blood
	player_blood = 0.0
	boss_blood = 0.0

	forge_tier = mini(MAX_FORGE_TIER, forge_tier + 1)
	forge_path = new_path

	res.forged = true
	res.new_tier = forge_tier
	res.path = forge_path
	res.reason = "forged"
	return res


func has_crimson_cleave_unlocked() -> bool:
	return forge_path == CombatTypes.ForgePath.CRIMSON and forge_tier >= 1


func has_astral_rift_unlocked() -> bool:
	return forge_path == CombatTypes.ForgePath.ASTRAL and forge_tier >= 1
