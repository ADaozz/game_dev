class_name FighterVitals
extends RefCounted
## Pure domain model for Hero 6-candle vitals & Boss HP/Poise rules.

var max_candles: int = 6
var current_candles: int = 6
var invuln_timer: float = 0.0


func reset(candles: int = 6) -> void:
	max_candles = candles
	current_candles = candles
	invuln_timer = 0.0


func is_alive() -> bool:
	return current_candles > 0


func can_pay_blood_rite() -> bool:
	## Blood Rite requires > 1 candle so player cannot accidentally suicide via self-coating.
	return current_candles > 1


func pay_blood_rite() -> bool:
	if not can_pay_blood_rite():
		return false
	current_candles -= 1
	return true


func apply_damage(candles: int, invuln_duration: float = 0.85) -> int:
	if candles <= 0 or not is_alive() or invuln_timer > 0.0:
		return 0
	var actual := mini(current_candles, candles)
	current_candles -= actual
	invuln_timer = invuln_duration
	return actual


func heal_candles(candles: int) -> int:
	if candles <= 0 or not is_alive():
		return 0
	var before := current_candles
	current_candles = mini(max_candles, current_candles + candles)
	return current_candles - before


func tick(delta: float) -> void:
	if invuln_timer > 0.0:
		invuln_timer = maxf(0.0, invuln_timer - delta)
