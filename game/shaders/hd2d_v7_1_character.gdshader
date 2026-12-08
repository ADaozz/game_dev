shader_type spatial;
// Cathedral HD-2D V7.1 — Character-to-Environment Integration & Real Combat Forging Blade Shader (P0 #4 & P2)
//   * Hero Palette Upgrade (P0 #4): Deep Gunmetal-Grey Plate Armor + Crisp Silver Specular Bevels +
//     Deep Dark-Crimson Cloak + Organic Tinted Slate Outline (NOT pure black armor, NOT flat white silver!)
//   * Preserves inherent identity across lighting zones (NEVER uniformly dyed by environmental ambient!)
//   * Real Combat Forging Blade Surface Physics (P2):
//       - Roughness pitting (LOW/MED/HIGH)
//       - Wet dual blood attachment (Player arterial crimson + Boss astral violet)
//       - Incandescent molten blade-edge heating (`forge_heat` surge upon Parry Forge + permanent forged runes!)
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_sheet : source_color, filter_nearest, repeat_disable;
uniform sampler2D normal_sheet : hint_normal, filter_nearest, repeat_disable;
uniform sampler2D material_sheet : filter_nearest, repeat_disable; // R=rough, G=metal, B=blade_mask, A=blade_len(0..1)

uniform vec2 sheet_grid = vec2(11.0, 19.0);
uniform vec2 frame_coord = vec2(0.0, 0.0);
uniform float flip_x = 0.0;
uniform bool is_hero = true;

// Combat Forging dynamic weapon state uniforms
uniform float weapon_roughness_tier = 1.0;   // 0=LOW, 1=MEDIUM, 2=HIGH
uniform float player_blood : hint_range(0.0, 1.0) = 0.0;
uniform float boss_blood : hint_range(0.0, 1.0) = 0.0;
uniform int forge_tier = 0;                  // 0..3
uniform int forge_path = 0;                  // 0=NONE, 1=CRIMSON, 2=ASTRAL, 3=COVENANT
uniform float forge_heat : hint_range(0.0, 1.0) = 0.0; // Instantaneous molten edge glow after Parry Forge!

// Reactive combat feedback (Normal Guard vs Perfect Parry vs Hit!)
uniform float hit_flash : hint_range(0.0, 1.0) = 0.0;
uniform float guard_flash : hint_range(0.0, 1.0) = 0.0;
uniform float parry_flash : hint_range(0.0, 1.0) = 0.0;
uniform float phase_emissive_boost : hint_range(0.0, 2.5) = 0.0;

// Restrained localized environment coupling (never washes out inherent character palette!)
uniform vec3 rim_tint : source_color = vec3(0.62, 0.72, 0.94);
uniform float rim_strength : hint_range(0.0, 1.2) = 0.42;
uniform vec3 stain_bounce : source_color = vec3(0.0);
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
	vec2 cell_uv = (frame_coord + local_uv) / max(sheet_grid, vec2(1.0));

	vec4 alb = texture(albedo_sheet, cell_uv);
	if (alb.a < 0.5) {
		discard;
	}

	vec3 n_raw = texture(normal_sheet, cell_uv).rgb;
	vec4 mat_p = texture(material_sheet, cell_uv);

	float rough = clamp(mat_p.r, 0.16, 0.94);
	float metal = clamp(mat_p.g, 0.0, 0.92);
	float blade_mask = mat_p.b;
	float blade_len = mat_p.a;

	vec3 src = alb.rgb;
	float lum = dot(src, vec3(0.299, 0.587, 0.114));
	float max_c = max(src.r, max(src.g, src.b));
	float min_c = min(src.r, min(src.g, src.b));
	float sat = (max_c > 0.001) ? (max_c - min_c) / max_c : 0.0;
	float is_ink = 1.0 - smoothstep(0.055, 0.135, max_c);

	vec3 col = src;
	vec3 emis = vec3(0.0);

	// --------------------------------------------------------------------------
	// P0 #4: HERO PALETTE REFINEMENT — Deep Gunmetal Steel + Silver Edge + Dark Crimson Cloak!
	//        Preserves internal pixel clusters & inherent identity without black-blob crush!
	// --------------------------------------------------------------------------
	if (is_hero) {
		// Detect crimson scarf/cloak vs metallic steel armor pixels
		float is_red_cloth = smoothstep(0.16, 0.34, sat) * smoothstep(0.04, 0.14, src.r - max(src.g, src.b));
		if (blade_mask < 0.45) {
			if (is_ink > 0.5) {
				// Soften harsh pure-black pixel outline into deep charcoal-slate contour so Hero integrates into stone depth!
				col = mix(vec3(0.09, 0.085, 0.125), src * 0.85, 0.35);
				rough = 0.92;
				metal = 0.0;
			} else if (is_red_cloth > 0.45) {
				// Deep liturgical dark-crimson cloak/scarf with crisp shaded fold clusters!
				vec3 cloth_dark = vec3(0.22, 0.045, 0.065);
				vec3 cloth_mid  = vec3(0.46, 0.095, 0.120);
				vec3 cloth_hi   = vec3(0.68, 0.180, 0.195);
				float cf = clamp((lum - 0.14) / 0.58, 0.0, 1.0);
				vec3 cloth_c = mix(cloth_dark, cloth_mid, smoothstep(0.0, 0.58, cf));
				cloth_c = mix(cloth_c, cloth_hi, smoothstep(0.62, 0.96, cf));
				col = mix(col, cloth_c, is_red_cloth);
				rough = 0.84;
				metal = 0.04;
			} else {
				// Deep Gunmetal Plate Armor with CRISP SILVER BEVEL EDGE HIGHLIGHTS!
				// Preserves original pixel-art cluster gradation while grounding pale white armor into forged dark steel!
				float sf = clamp((lum - 0.12) / 0.78, 0.0, 1.0);
				vec3 gunmetal_dark = vec3(0.14, 0.155, 0.200);
				vec3 gunmetal_mid  = vec3(0.28, 0.305, 0.365);
				vec3 silver_bevel  = vec3(0.76, 0.805, 0.880);
				vec3 steel_c = mix(gunmetal_dark, gunmetal_mid, smoothstep(0.0, 0.62, sf));
				// Preserve crisp top-end silver edge highlights on pauldrons, helm crest & greaves!
				float edge_silver = smoothstep(0.70, 0.92, sf);
				steel_c = mix(steel_c, silver_bevel, edge_silver * 0.92);
				col = steel_c;
				metal = mix(0.62, 0.86, edge_silver);
				rough = mix(0.56, 0.28, edge_silver);
			}
		} else {
			// Base greatsword steel: dark gunmetal fuller with bright honed silver cutting edge!
			float bf = clamp((lum - 0.12) / 0.80, 0.0, 1.0);
			vec3 blade_core = mix(vec3(0.22, 0.24, 0.29), vec3(0.42, 0.45, 0.52), smoothstep(0.0, 0.65, bf));
			float edge_hi = smoothstep(0.66, 0.90, bf);
			col = mix(blade_core, vec3(0.84, 0.88, 0.94), edge_hi);
			if (is_ink > 0.5) {
				col = vec3(0.09, 0.09, 0.13);
			}
		}
	} else {
		// Boss Hierarch: preserve bone-ivory liturgical robes, violet/gold accents & grounded contour!
		if (is_ink > 0.5) {
			col = mix(vec3(0.10, 0.08, 0.14), src, 0.35);
		} else {
			col *= vec3(0.86, 0.83, 0.90);
		}
	}

	// --------------------------------------------------------------------------
	// P2: REAL COMBAT FORGING GREATSWORD MATERIAL TRANSFORMATION!
	// --------------------------------------------------------------------------
	if (is_hero && blade_mask > 0.45) {
		float interior = smoothstep(0.10, 0.24, max_c);
		float bevel_shade = clamp(lum * 1.45, 0.42, 1.15);
		vec2 px_id = floor(local_uv * vec2(160.0, 128.0));
		float grit = hash21(px_id);
		vec2 blotch_id = floor(px_id * 0.5);
		float blotch = hash21(blotch_id + vec2(11.0, 5.0));

		// 1. Weapon Roughness Tier (LOW honed / MED weathered / HIGH pitted raw iron)
		if (weapon_roughness_tier > 1.5) {
			col *= mix(0.64, 0.92, step(0.42, grit));
			rough = max(rough, 0.78);
			metal = min(metal, 0.58);
		} else if (weapon_roughness_tier < 0.5) {
			col *= 1.12;
			rough = min(rough, 0.22);
			metal = max(metal, 0.92);
		} else {
			col *= mix(0.82, 0.98, grit);
		}

		// 2. Permanent Quenched Forged Iron Darkening (scales with forge_tier 1..3)
		float tier_f = float(forge_tier) / 3.0;
		if (forge_tier > 0) {
			col = mix(col, col * vec3(0.46, 0.42, 0.48), 0.56 * tier_f * interior);
		}

		// 3. Dual Blood Attachment (Wet Arterial Crimson + Boss Astral Violet creeping along blade!)
		float total_b = clamp(player_blood + boss_blood, 0.0, 1.0);
		if (total_b > 0.02 && interior > 0.05) {
			float streak = blotch * 0.65 + grit * 0.35;
			float coat_reach = 1.0 - total_b * 0.84;
			float coat_mask = step(coat_reach, blade_len + (streak - 0.50) * 0.30) * step(0.22, streak + blade_len * 0.28);
			if (coat_mask > 0.5) {
				float p_ratio = player_blood / max(player_blood + boss_blood, 0.001);
				vec3 crimson_blood = vec3(0.36, 0.018, 0.028) * bevel_shade * mix(0.80, 1.25, grit);
				vec3 astral_blood  = vec3(0.32, 0.110, 0.68) * bevel_shade * mix(0.80, 1.25, grit);
				float dual_blend = step(p_ratio, blotch);
				float use_astral = dual_blend * (1.0 - step(0.95, p_ratio)) + step(0.95, 1.0 - p_ratio);
				vec3 blood_col = mix(crimson_blood, astral_blood, use_astral);
				col = mix(col, blood_col, 0.86 * interior);
				rough = mix(rough, 0.12, interior); // Wet blood specular gleam!
				metal = mix(metal, 0.14, interior);
				emis += vec3(0.38, 0.14, 0.82) * use_astral * 0.34 * boss_blood * interior;
				emis += vec3(0.24, 0.02, 0.02) * (1.0 - use_astral) * 0.20 * player_blood * interior;
			}
		}

		// 4. Forged Path Color Palette
		vec3 forge_col = vec3(1.00, 0.24, 0.06); // Crimson Judgment Bloodiron (molten red-orange!)
		if (forge_path == 2) {
			forge_col = vec3(0.56, 0.32, 1.00);   // Astral Star-Rending Edge (electric astral violet!)
		} else if (forge_path == 3) {
			forge_col = mix(vec3(1.00, 0.22, 0.06), vec3(1.00, 0.72, 0.18), step(0.46, blotch)); // Profane Covenant
		}

		// 5. Instantaneous Incandescent Edge Tempering (`forge_heat` right after Parry Combat Forge!)
		if (forge_heat > 0.01 && interior > 0.10) {
			float edge_bevel = smoothstep(0.48, 0.86, lum);
			float hot_core = mix(vec3(1.0, 0.94, 0.72).r, 1.0, edge_bevel);
			vec3 heat_col = mix(forge_col, vec3(1.0, 0.95, 0.78), edge_bevel * forge_heat * 0.75);
			float heat_mask = (0.45 + 0.55 * edge_bevel) * smoothstep(0.05, 0.95, blade_len + 0.25);
			col = mix(col, heat_col * 0.85, forge_heat * heat_mask * 0.72);
			emis += heat_col * forge_heat * heat_mask * 2.25 * hot_core;
		}

		// 6. Permanent Forged Runic Veins & Glowing Tempered Tip Embers!
		if (forge_tier > 0 && interior > 0.20) {
			float pulse = 0.76 + 0.24 * sin(time_sec * 4.2 - blade_len * 9.5);
			float band_pos = fract(blade_len * 6.5);
			float band_gate = step(0.28, band_pos) * step(band_pos, 0.72);
			float glyph_hash = hash21(px_id + vec2(3.0, 7.0));
			float glyph_thresh = mix(0.76, 0.60, tier_f);
			float rune_vein = band_gate * step(glyph_thresh, glyph_hash) * smoothstep(0.08, 0.94, blade_len);
			float edge_ember = smoothstep(0.68, 0.92, lum) * smoothstep(0.45, 0.95, blade_len) * (0.45 + 0.35 * tier_f);
			float glow_mask = max(rune_vein, edge_ember) * interior;
			col = mix(col, forge_col * 0.72, glow_mask * 0.58);
			emis += forge_col * glow_mask * (0.65 + 0.55 * tier_f) * pulse;
		}
	} else if (!is_hero && blade_mask > 0.45 && phase_emissive_boost >= 0.01) {
		float pulse = 0.80 + 0.20 * sin(time_sec * 3.2 + UV.y * 8.0);
		emis += col * phase_emissive_boost * pulse;
	}

	// Reactive feedback flashes (distinct for Hit / Normal Guard / Perfect Parry — never blows out Hero armor!)
	col = mix(col, vec3(1.0, 0.94, 0.88), hit_flash * 0.65);
	emis += vec3(1.0, 0.88, 0.78) * hit_flash * 0.70;
	emis += vec3(0.46, 0.58, 0.78) * guard_flash * 0.26; // Subtle cool-iron steel tremor for Normal Guard!
	emis += vec3(1.0, 0.86, 0.44) * parry_flash * 0.85;  // Crisp golden steel resonance for Perfect Parry!

	// Localized environmental rim & floor stained-glass bounce (restrained — NEVER dyes whole character!)
	vec3 tn = normalize(n_raw * 2.0 - 1.0);
	float edge_graz = pow(clamp(1.0 - tn.z, 0.0, 1.0), 1.80) * (1.0 - is_ink * 0.85);
	float upper_bias = smoothstep(0.86, 0.14, UV.y);
	float floor_prox = clamp(1.0 - (1.0 - UV.y) * 1.35, 0.0, 1.0);
	emis += rim_tint * edge_graz * (0.40 + 0.60 * upper_bias) * rim_strength * 0.24;
	emis += stain_bounce * col * floor_prox * 0.24 * (1.0 - is_ink);
	// Minimal dark-shadow readability lift preserving gunmetal armor & crimson cloak identity in deep aisles
	emis += col * vec3(0.14, 0.15, 0.20) * (1.0 - is_ink * 0.80);

	vec3 nmap = n_raw;
	if (flip_x > 0.5) {
		nmap.x = 1.0 - nmap.x;
	}

	ALBEDO = clamp(col, vec3(0.0), vec3(1.0));
	NORMAL_MAP = nmap;
	NORMAL_MAP_DEPTH = 1.18 * (1.0 - is_ink * 0.75);
	ROUGHNESS = rough;
	METALLIC = metal;
	EMISSION = emis;
	ALPHA = alb.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}

void light() {
	float ndl_raw = dot(NORMAL, LIGHT);
	float ndl_pos = max(ndl_raw, 0.0);
	float wrapped = clamp(ndl_raw * 0.58 + 0.34, 0.0, 1.0) * smoothstep(-0.30, 0.18, ndl_raw);
	float diff = mix(ndl_pos, wrapped, 0.30);
	float q = floor(diff * 4.0 + 0.35) / 4.0;
	diff = mix(diff, q, 0.44);

	// Clamp environmental light saturation on character so inherent dark-steel/crimson palette stays recognizable!
	vec3 le = LIGHT_COLOR * ATTENUATION;
	float l_lum = dot(le, vec3(0.299, 0.587, 0.114));
	vec3 le_balanced = mix(vec3(l_lum), le, 0.68);
	DIFFUSE_LIGHT += diff * le_balanced * (0.62 / PI);

	// Crisp silver-edge metallic highlight on dark gunmetal armor & greatsword bevel!
	vec3 h_vec = normalize(LIGHT + VIEW);
	float ndh = max(dot(NORMAL, h_vec), 0.0);
	float spec_pow = mix(12.0, 52.0, 1.0 - ROUGHNESS);
	float spec = pow(ndh, spec_pow) * smoothstep(0.05, 0.28, ndl_raw);
	float spec_q = step(0.32, spec) * spec * 0.62 + spec * 0.38;
	SPECULAR_LIGHT += spec_q * le_balanced * mix(0.04, 0.52, METALLIC) * (1.0 - ROUGHNESS * 0.68);
}
