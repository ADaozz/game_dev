extends SceneTree
## Headless GDScript unit test suite for all pure Combat Forging, Vitals, and Boss Phase domain rules.
## Executed automatically by tools/verify_godot.ps1!

var _passed := 0
var _failed := 0


func _assert(cond: bool, msg: String) -> void:
	if cond:
		_passed += 1
		print("[PASS] %s" % msg)
	else:
		_failed += 1
		printerr("[FAIL] %s" % msg)


func _init() -> void:
	_test_roughness_and_blood_attachment()
	_test_attack_blood_consumption_and_buffs()
	_test_perfect_parry_forging_paths()
	_test_hero_candle_vitals()
	_test_boss_phases_and_stained_glass()

	print("[TEST SUMMARY] passed=%d failed=%d" % [_passed, _failed])
	quit(0 if _failed == 0 else 1)


func _test_roughness_and_blood_attachment() -> void:
	var m_low := WeaponForgeModel.new()
	m_low.reset(CombatTypes.RoughnessTier.LOW)
	var g_low := m_low.apply_active_blood_rite()

	var m_high := WeaponForgeModel.new()
	m_high.reset(CombatTypes.RoughnessTier.HIGH)
	var g_high := m_high.apply_active_blood_rite()

	_assert(g_high > g_low * 1.5, "HIGH roughness attaches significantly more blood than LOW")

	# Boss blood ONLY attaches on special attacks (HEAVY / AERIAL), never basic LIGHT swings
	var light_gain := m_high.apply_boss_blood_from_special_attack(CombatTypes.AttackKind.LIGHT_1)
	var heavy_gain := m_high.apply_boss_blood_from_special_attack(CombatTypes.AttackKind.HEAVY)
	_assert(is_equal_approx(light_gain, 0.0), "Light attacks do not harvest Boss blood")
	_assert(heavy_gain > 30.0, "Heavy attack harvests Boss blood")
	_assert(m_high.get_total_blood() <= WeaponForgeModel.MAX_BLOOD_CAPACITY + 0.001, "Total dual blood respects capacity cap")


func _test_attack_blood_consumption_and_buffs() -> void:
	var w := WeaponForgeModel.new()
	w.reset(CombatTypes.RoughnessTier.MEDIUM)
	var base_mult: float = w.compute_combat_multipliers()["damage_mult"]
	w.apply_active_blood_rite()
	var buffed_mult: float = w.compute_combat_multipliers()["damage_mult"]
	_assert(buffed_mult > base_mult, "Coated Player Blood grants temporary damage buff before forging")

	var before := w.get_total_blood()
	w.consume_blood_on_attack(CombatTypes.AttackKind.LIGHT_1)
	_assert(w.get_total_blood() < before, "Normal attacks consume coated blood")


func _test_perfect_parry_forging_paths() -> void:
	# 1. Insufficient blood refuses forging
	var w := WeaponForgeModel.new()
	w.reset(CombatTypes.RoughnessTier.MEDIUM)
	var r0 := w.trigger_perfect_parry_forge()
	_assert(not r0.forged and r0.reason == "insufficient_blood", "Parry without >=30 blood does not forge")

	# 2. Crimson dominant -> CRIMSON path
	w.apply_active_blood_rite()
	var r1 := w.trigger_perfect_parry_forge()
	_assert(r1.forged and r1.path == CombatTypes.ForgePath.CRIMSON and r1.new_tier == 1, "Player blood parry forges Crimson Judgment path")
	_assert(is_equal_approx(w.get_total_blood(), 0.0), "Forging consumes coated blood")
	_assert(w.has_crimson_cleave_unlocked(), "Crimson forge tier 1 unlocks Crimson Cleave")

	# 3. Astral dominant -> ASTRAL path
	w.apply_boss_blood_from_special_attack(CombatTypes.AttackKind.HEAVY)
	var r2 := w.trigger_perfect_parry_forge()
	_assert(r2.forged and r2.path == CombatTypes.ForgePath.ASTRAL and r2.new_tier == 2, "Boss blood parry forges Astral Rift path")
	_assert(w.has_astral_rift_unlocked(), "Astral forge unlocks Astral Rift Slash")

	# 4. Balanced dual blood -> COVENANT path + 2-heavy candle siphon
	w.apply_active_blood_rite()
	w.apply_boss_blood_from_special_attack(CombatTypes.AttackKind.HEAVY)
	var r3 := w.trigger_perfect_parry_forge()
	_assert(r3.forged and r3.path == CombatTypes.ForgePath.COVENANT and r3.new_tier == 3, "Balanced dual blood forges Profane Covenant path")
	var h1 := w.consume_blood_on_attack(CombatTypes.AttackKind.HEAVY)
	var h2 := w.consume_blood_on_attack(CombatTypes.AttackKind.HEAVY)
	_assert(not h1["heal_candle"] and h2["heal_candle"], "Covenant path relights 1 candle every 2 heavy strikes")


func _test_hero_candle_vitals() -> void:
	var v := FighterVitals.new()
	v.reset(6)
	_assert(v.apply_damage(1) == 1 and v.current_candles == 5, "Taking 1 damage snuffs 1 candle")
	_assert(v.apply_damage(1) == 0, "Invulnerability window prevents multi-hit frame shred")
	v.tick(1.0)
	_assert(v.apply_damage(4) == 4 and v.current_candles == 1, "Damage works after invulnerability expires")
	_assert(not v.can_pay_blood_rite() and not v.pay_blood_rite(), "Blood Rite cannot kill hero at 1 candle")
	_assert(v.heal_candles(2) == 2 and v.current_candles == 3, "Healing relights extinguished candles")


func _test_boss_phases_and_stained_glass() -> void:
	var b := BossPhaseModel.new()
	b.reset(1000.0)
	_assert(b.phase == CombatTypes.BossPhase.VEILED and is_equal_approx(b.get_glass_damage_ratio(), 0.0), "Boss starts Phase I with intact glass")
	var h1 := b.apply_hit(350.0, 60.0)
	_assert(h1["phase_changed"] and h1["new_phase"] == CombatTypes.BossPhase.REVEALED, "Dropping below 70% triggers Phase II")
	var g1 := b.get_glass_damage_ratio()
	_assert(g1 > 0.20 and g1 < 0.55, "Phase II cracks/shatters central glass proportionally")
	var h2 := b.apply_hit(350.0, 90.0)
	_assert(h2["phase_changed"] and h2["new_phase"] == CombatTypes.BossPhase.GATE and h2["staggered"], "Dropping below 35% triggers Phase III and stagger")
	var h3 := b.apply_hit(400.0, 50.0)
	_assert(h3["defeated"] and b.get_glass_damage_ratio() >= 1.0, "Boss defeat completely shatters central stained glass")
