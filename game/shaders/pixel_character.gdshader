shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

// HD-2D 3D-to-2D Normal-Mapped Pixel Character Shader
// Supports Forward+ dynamic stained-glass & candlelight shading, shadow casting,
// hit-flash, and real-time Combat Forging weapon roughness / dual blood / forged runes!

uniform sampler2D albedo_sheet : source_color, filter_nearest, repeat_disable;
uniform sampler2D normal_sheet : filter_nearest, repeat_disable;
uniform sampler2D material_sheet : filter_nearest, repeat_disable; // R=roughness, G=metallic, B=blade_mask, A=blade_len(0..1)

uniform vec2 sheet_grid = vec2(12.0, 16.0);  // (cols, rows)
uniform vec2 frame_coord = vec2(0.0, 0.0);   // (col_idx, row_idx)
uniform float flip_x = 0.0;                  // 0.0 = facing right, 1.0 = facing left

// Combat Forging dynamic weapon state uniforms
uniform float weapon_roughness_tier = 1.0;   // 0=LOW, 1=MEDIUM, 2=HIGH
uniform float player_blood : hint_range(0.0, 1.0) = 0.0;
uniform float boss_blood : hint_range(0.0, 1.0) = 0.0;
uniform int forge_tier = 0;                  // 0..3
uniform int forge_path = 0;                  // 0=NONE, 1=CRIMSON, 2=ASTRAL, 3=COVENANT

// Reactive combat feedback
uniform float hit_flash : hint_range(0.0, 1.0) = 0.0;
uniform float parry_flash : hint_range(0.0, 1.0) = 0.0;
uniform float phase_emissive_boost : hint_range(0.0, 2.5) = 0.0;
uniform vec3 rim_tint : source_color = vec3(0.45, 0.36, 0.68);
uniform float rim_strength : hint_range(0.0, 1.0) = 0.20;
uniform float time_sec = 0.0;

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

void fragment() {
	vec2 local_uv = UV;
	if (flip_x > 0.5) {
		local_uv.x = 1.0 - local_uv.x;
	}
	vec2 cell_uv = (frame_coord + local_uv) / sheet_grid;

	vec4 alb = texture(albedo_sheet, cell_uv);
	if (alb.a < 0.5) {
		discard;
	}

	vec3 n_raw = texture(normal_sheet, cell_uv).rgb;
	vec4 mat_p = texture(material_sheet, cell_uv);

	float rough = clamp(mat_p.r, 0.14, 0.96);
	float metal = clamp(mat_p.g, 0.0, 0.95);
	float blade_mask = mat_p.b;       // >0.5 on Hero's greatsword blade (or Boss emissive trim!)
	float blade_len = mat_p.a;        // 0 at hilt -> 1 at blade tip

	vec3 col = alb.rgb;
	vec3 emis = vec3(0.0);

	// Real-time Combat Forging surface rendering on greatsword blade pixels!
	if (blade_mask > 0.45 && phase_emissive_boost < 0.01) {
		// Preserve crisp 1px dark silhouette outline & original metallic bevel shading!
		float src_lum = max(alb.r, max(alb.g, alb.b));
		float interior = smoothstep(0.11, 0.26, src_lum);
		float bevel_shade = clamp(src_lum * 1.55, 0.40, 1.15);

		// Pixel-grid deterministic grit & coarser organic blood blotch breakup
		vec2 px_id = floor(local_uv * vec2(160.0, 128.0));
		float grit = hash21(px_id);
		vec2 blotch_id = floor(px_id * 0.5);
		float blotch = hash21(blotch_id + vec2(11.0, 5.0));

		// Roughness tier visual pitting & specular contrast (keeps dark, heavy iron identity!)
		if (weapon_roughness_tier > 1.5) {
			// HIGH roughness: raw dark chipped/pitted iron
			col *= mix(0.62, 0.90, step(0.44, grit));
			rough = max(rough, 0.76);
			metal = min(metal, 0.62);
		} else if (weapon_roughness_tier < 0.5) {
			// LOW roughness: honed cool bright steel
			col *= 1.08;
			rough = min(rough, 0.22);
			metal = max(metal, 0.90);
		} else {
			// MEDIUM roughness: weathered battle-worn steel
			col *= mix(0.78, 0.96, grit);
		}

		// Forged blades become darker quenched iron so etched glowing veins pop cleanly!
		float tier_f = float(forge_tier) / 3.0;
		if (forge_tier > 0) {
			col = mix(col, col * vec3(0.44, 0.40, 0.46), 0.58 * tier_f * interior);
		}

		// Dual Blood Coating (deep wet arterial crimson + royal astral violet clinging to tip/streaks)
		float total_b = clamp(player_blood + boss_blood, 0.0, 1.0);
		if (total_b > 0.02 && interior > 0.05) {
			// Creep organically from blade tip (blade_len=1) toward hilt while letting dark steel show through
			float streak = blotch * 0.65 + grit * 0.35;
			float coat_reach = 1.0 - total_b * 0.78;
			float coat_mask = step(coat_reach, blade_len + (streak - 0.52) * 0.30) * step(0.24, streak + blade_len * 0.28);
			if (coat_mask > 0.5) {
				float p_ratio = player_blood / max(player_blood + boss_blood, 0.001);
				// Deep dark arterial blood (never salmon-pink under ACES tonemapping!)
				vec3 crimson_blood = vec3(0.26, 0.012, 0.020) * bevel_shade * mix(0.78, 1.22, grit);
				vec3 astral_blood = vec3(0.24, 0.075, 0.52) * bevel_shade * mix(0.80, 1.25, grit);
				float dual_blend = step(p_ratio, blotch);
				float use_astral = dual_blend * (1.0 - step(0.95, p_ratio)) + step(0.95, 1.0 - p_ratio);
				vec3 blood_col = mix(crimson_blood, astral_blood, use_astral);
				col = mix(col, blood_col, 0.84 * interior);
				rough = mix(rough, 0.14, interior); // Wet glossy sheen catches cathedral stained-glass light!
				metal = mix(metal, 0.16, interior);
				// Subtle restrained luminescence ONLY on astral ichor veins
				emis += vec3(0.32, 0.13, 0.72) * use_astral * 0.24 * boss_blood * interior;
			}
		}

		// Forged Tier Runic Etching (permanent quenched-iron sigil veins after Perfect Parry Forging!)
		if (forge_tier > 0 && interior > 0.25) {
			float pulse = 0.78 + 0.22 * sin(time_sec * 3.8 - blade_len * 9.0);
			// Structured repeating sigil ticks along the blade length (instead of noisy full-blade confetti)
			float band_pos = fract(blade_len * 6.5);
			float band_gate = step(0.30, band_pos) * step(band_pos, 0.68);
			float glyph_hash = hash21(px_id + vec2(3.0, 7.0));
			float glyph_thresh = mix(0.82, 0.68, tier_f);
			// Add a thin glowing edge-temper ember trace along the upper quarter of the blade
			float rune_vein = band_gate * step(glyph_thresh, glyph_hash) * smoothstep(0.10, 0.92, blade_len);
			float tip_ember = step(0.86, blade_len) * step(0.72, blotch) * 0.45;
			float glow_mask = max(rune_vein, tip_ember) * interior;

			// Deep saturated HDR-safe hues that stay crimson/violet/gold under ACES (never washed pink!)
			vec3 forge_col = vec3(0.86, 0.045, 0.020); // Judgment Bloodiron
			if (forge_path == 2) {
				forge_col = vec3(0.42, 0.24, 0.96);    // Star-Rending Edge
			} else if (forge_path == 3) {
				forge_col = mix(vec3(0.86, 0.06, 0.02), vec3(0.95, 0.64, 0.14), step(0.48, blotch)); // Profane Covenant
			}
			col = mix(col, forge_col * 0.65, glow_mask * 0.55);
			emis += forge_col * glow_mask * (0.38 + 0.36 * tier_f) * pulse;
		}
	} else if (blade_mask > 0.45 && phase_emissive_boost >= 0.01) {
		// Boss emissive celestial gold / cosmic rift accents!
		float pulse = 0.80 + 0.20 * sin(time_sec * 3.2 + UV.y * 8.0);
		emis += col * phase_emissive_boost * pulse;
	}

	// Hit & Perfect Parry feedback
	col = mix(col, vec3(1.0, 0.96, 0.90), hit_flash * 0.75);
	emis += vec3(1.0, 0.92, 0.82) * hit_flash * 0.85;
	emis += vec3(1.0, 0.84, 0.42) * parry_flash * 1.4;

	// Subtle cool rim lift so silhouette always separates cleanly from deep stone shadows
	float rim = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.4);
	emis += rim_tint * rim * rim_strength;

	// Tangent-space normal decoding (invert X when sprite is horizontally flipped!)
	vec3 nmap = n_raw;
	if (flip_x > 0.5) {
		nmap.x = 1.0 - nmap.x;
	}

	ALBEDO = col;
	NORMAL_MAP = nmap;
	NORMAL_MAP_DEPTH = 0.95;
	ROUGHNESS = rough;
	METALLIC = metal;
	EMISSION = emis;
	ALPHA = alb.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
