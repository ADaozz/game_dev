extends SceneTree
## Automated TDD Verification Suite for Gate M1 Procedural Moisture-Driven Moss System.
## Run via: godot --headless --path D:\GameDev\game_dev\game -s res://scripts/v9/test_moss_m1_domain.gd

var _passed := 0
var _failed := 0


func _assert(cond: bool, msg: String) -> void:
	if cond:
		_passed += 1
		print("[PASS] " + msg)
	else:
		_failed += 1
		printerr("[FAIL] " + msg)


func _initialize() -> void:
	# 1. Exact Section 8.2 GrowthSuitability formula verification
	var env_full := {
		"moisture": 1.0, "cavity": 1.0, "water_retention": 1.0,
		"shade": 1.0, "weathering": 1.0, "surface_fitness": 1.0,
		"traffic": 0.0, "drying_exposure": 0.0,
		"art_direction_mask": 1.0, "allowed_surface_mask": 1.0,
	}
	var s_full := MossDomainModel.compute_growth_suitability(env_full)
	_assert(absf(s_full - 1.0) < 0.0001, "GrowthSuitability weights sum exactly to 1.0")

	var env_sample := {
		"moisture": 0.80, "cavity": 0.60, "water_retention": 0.50,
		"shade": 0.70, "weathering": 0.40, "surface_fitness": 0.90,
		"traffic": 0.20, "drying_exposure": 0.25,
		"art_direction_mask": 0.80, "allowed_surface_mask": 1.0,
	}
	var expected_s := 0.80 * 0.35 + 0.60 * 0.20 + 0.50 * 0.15 + 0.70 * 0.10 + 0.40 * 0.10 + 0.90 * 0.10
	var got_s := MossDomainModel.compute_growth_suitability(env_sample)
	_assert(absf(got_s - expected_s) < 0.0001, "GrowthSuitability matches exact weighted formula")
	var expected_w := expected_s * 0.80 * 0.75 * 0.80 * 1.0
	var got_w := MossDomainModel.compute_growth_weight(got_s, env_sample)
	_assert(absf(got_w - expected_w) < 0.0001, "GrowthWeight matches exact multiplicative formula")

	# 2. Clamping strictly within [0, 1]
	var s_over := MossDomainModel.compute_growth_suitability({"moisture": 5.0, "cavity": -2.0})
	_assert(s_over >= 0.0 and s_over <= 1.0, "GrowthSuitability clamps out-of-range inputs cleanly to [0, 1]")

	# 3. Verify all 11 semantic anchor tags are present in generated scene anchor set
	var gen := MossProceduralGenerator.new()
	var preset_b := MossDomainModel.build_candidate_preset("B")
	var anchors := gen.build_semantic_anchors(preset_b)
	var seen_types := {}
	for a in anchors:
		seen_types[a["anchor_type"]] = true
	var all_11 := true
	for req_t in MossDomainModel.ALL_ANCHOR_TYPES:
		if not seen_types.has(req_t):
			all_11 = false
	_assert(all_11, "All 11 mandatory architectural semantic anchor types are represented")

	# 4. Deterministic fixed-seed reproducibility + hard <= 2.00m cap + P3 clean combat/altar across A/B/C
	for pk in ["A", "B", "C"]:
		var p := MossDomainModel.build_candidate_preset(pk)
		var g1 := MossProceduralGenerator.new()
		var st1 := g1.generate_layout(p)
		var g2 := MossProceduralGenerator.new()
		var st2 := g2.generate_layout(p)
		_assert(
			st1["colony_count"] == st2["colony_count"] and absf(float(st1["total_actual_moss_m2"]) - float(st2["total_actual_moss_m2"])) < 0.0001,
			"Candidate %s deterministic fixed-seed reproducibility (colonies=%d)" % [pk, st1["colony_count"]]
		)
		_assert(float(st1["max_single_decal_m"]) <= 2.001, "Candidate %s strictly enforces <= 2.00m single-colony cap (got %.2fm)" % [pk, float(st1["max_single_decal_m"])])
		var cov: Dictionary = st1["regional_coverage_pct"]
		_assert(float(cov.get("combat_center", 99.0)) <= 1.0, "Candidate %s protects central combat lane (%.2f%% <= 1.0%%)" % [pk, float(cov.get("combat_center", 0.0))])
		_assert(float(cov.get("altar_ornament", 99.0)) <= 0.5, "Candidate %s protects Hero Altar & key ornament (%.2f%% ~ 0%%)" % [pk, float(cov.get("altar_ornament", 0.0))])

	# 5. Anti-mirroring left/right asymmetry check on Candidate B
	var gen_b := MossProceduralGenerator.new()
	gen_b.generate_layout(preset_b)
	var left_area := 0.0
	var right_area := 0.0
	for c in gen_b.get_colonies():
		var px: float = c["pos"].x
		if px < -1.0:
			left_area += float(c["opaque_area_m2"])
		elif px > 1.0:
			right_area += float(c["opaque_area_m2"])
	_assert(absf(left_area - right_area) > 0.5, "Candidate B enforces genuine left/right architectural asymmetry (L=%.2fm2 vs R=%.2fm2)" % [left_area, right_area])

	# 6. Artist manual controls (lock / delete / single-colony regenerate / serialization)
	var cols := gen_b.get_colonies()
	_assert(cols.size() >= 3, "Candidate B spawns multi-scale colonies")
	var unique_ids := {}
	for c in cols:
		unique_ids[c["id"]] = true
	_assert(unique_ids.size() == cols.size(), "All spawned colonies have strictly unique IDs (%d/%d)" % [unique_ids.size(), cols.size()])
	var id0: String = cols[0]["id"]
	var id1: String = cols[1]["id"]
	gen_b.set_colony_locked(id0, true)
	_assert(not gen_b.delete_colony(id0), "Locked colony cannot be deleted")
	_assert(gen_b.regenerate_single_colony(id1, 777123), "Unlocked colony supports single-colony regeneration")
	_assert(gen_b.delete_colony(id1), "Unlocked colony supports deletion")
	var ser := MossDomainModel.serialize_layout(gen_b.get_preset(), gen_b.get_colonies(), gen_b.get_stats())
	_assert(ser.has("colonies") and ser["seed"] == 20907 and ser["schema"] == "cathedral_moss_m1_v1", "Layout serialization contains seed, schema, stats, and colonies")

	print("[GATE-M1 DOMAIN TESTS] passed=%d failed=%d" % [_passed, _failed])
	quit(0 if _failed == 0 else 1)
