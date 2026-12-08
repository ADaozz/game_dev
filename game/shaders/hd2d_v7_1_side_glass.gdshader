shader_type spatial;
// Cathedral HD-2D V7.1 — Secondary Side-Aisle & Ambulatory Grisaille Leaded Glass (P0 #1)
//   * Eliminates flat pale-lavender sky placeholder seen through left/right colonnades in CAM B!
//   * Low-luminance cool slate-blue & muted ash-violet diamond quarry leadwork, iron saddle-bars,
//     sill dust/soot grime, subtle transmittance variation & faint exterior atmospheric depth.
//   * Strictly subordinate to the jewel-bright central Sun-Eye stained-glass triptych!
render_mode blend_mix, depth_draw_opaque, cull_disabled, unshaded;

uniform bool pure_albedo_mode = false;
uniform vec2 glass_world_size = vec2(7.6, 21.5);
uniform float brightness : hint_range(0.05, 0.85) = 0.30;
uniform float seed_offset = 0.0;
uniform float time_sec = 0.0;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash21(i);
	float b = hash21(i + vec2(1.0, 0.0));
	float c = hash21(i + vec2(0.0, 1.0));
	float d = hash21(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

void fragment() {
	// Crisp pixel-art quantization matching architectural texel density (~48 px/m on distant aisle windows)
	vec2 wm = UV * glass_world_size;
	vec2 px = floor(wm * 24.0) / 24.0;
	float u_norm = UV.x;
	float v_norm = 1.0 - UV.y; // 0 = bottom sill, 1 = arch apex

	// 1. Exterior atmospheric perspective & faint distant Gothic buttress/spire silhouette behind frosted glass!
	vec3 sky_bot = vec3(0.11, 0.14, 0.24);
	vec3 sky_mid = vec3(0.18, 0.22, 0.34);
	vec3 sky_top = vec3(0.12, 0.15, 0.26);
	vec3 sky_grad = mix(sky_bot, sky_mid, smoothstep(0.05, 0.55, v_norm));
	sky_grad = mix(sky_grad, sky_top, smoothstep(0.62, 0.98, v_norm));

	// Subtle drifting exterior dusk cloud transmittance band + distant silhouette shadow
	float cloud = vnoise(vec2(px.x * 0.22 + seed_offset + time_sec * 0.015, px.y * 0.18));
	float spire_h = 0.28 + 0.16 * step(0.45, fract(u_norm * 2.5 + seed_offset * 0.3))
	              + 0.18 * smoothstep(0.18, 0.0, abs(fract(u_norm * 1.4 + seed_offset * 0.2) - 0.5));
	float dist_sil = smoothstep(spire_h + 0.05, spire_h - 0.03, v_norm);
	vec3 ext_col = mix(sky_grad * (0.82 + 0.34 * cloud), vec3(0.06, 0.08, 0.14), dist_sil * 0.58);

	// 2. Classic medieval diamond-quarry (lozenge) leaded grisaille glass geometry!
	vec2 q_uv = vec2(px.x * 2.15, px.y * 1.55);
	vec2 d_uv = vec2(q_uv.x + q_uv.y, q_uv.x - q_uv.y);
	vec2 cell_id = floor(d_uv);
	vec2 cell_f = fract(d_uv);
	float cell_edge = min(min(cell_f.x, 1.0 - cell_f.x), min(cell_f.y, 1.0 - cell_f.y));
	float lead_diamond = 1.0 - smoothstep(0.05, 0.11, cell_edge);

	// Per-quarry muted cool blue-grey / ash-violet handmade glass variation
	float cid_r = hash21(cell_id + vec2(seed_offset * 13.0, 4.7));
	vec3 pane_tint = mix(vec3(0.68, 0.78, 0.96), vec3(0.76, 0.70, 0.92), step(0.58, cid_r));
	pane_tint *= mix(0.78, 1.12, hash21(cell_id + vec2(9.1, 2.3)));

	// Decorative restrained border band + horizontal wrought-iron saddle bars every ~1.45m + central vertical stanchion
	float border_band = step(0.86, abs(u_norm * 2.0 - 1.0));
	pane_tint = mix(pane_tint, vec3(0.56, 0.52, 0.74), border_band * 0.45);
	float saddle_bar = 1.0 - smoothstep(0.032, 0.062, abs(fract(px.y / 1.48) - 0.5) * 1.48);
	float stanchion = 1.0 - smoothstep(0.035, 0.065, abs(fract(px.x / 1.85) - 0.5) * 1.85);
	float iron_work = max(lead_diamond * 0.85, max(saddle_bar, stanchion));

	// 3. Aged glass grime, lower-sill soot buildup & subtle vertical rainwater dirt streaks!
	float grime_n = vnoise(vec2(px.x * 1.4 + seed_offset, px.y * 0.42)) * 0.65 + vnoise(px * 3.2) * 0.35;
	float sill_dirt = smoothstep(0.30, 0.0, v_norm) * 0.55 + smoothstep(0.32, 0.0, abs(fract(px.y / 7.5))) * 0.25;
	float streak = vnoise(vec2(px.x * 5.0 + seed_offset, px.y * 0.25)) * smoothstep(0.65, 0.15, v_norm) * 0.26;
	float dirt = clamp(sill_dirt + grime_n * 0.28 + streak, 0.0, 0.74);

	// Edge recess darkening near Gothic stone jambs
	float jamb_ao = smoothstep(0.0, 0.14, u_norm) * smoothstep(1.0, 0.86, u_norm) * smoothstep(0.0, 0.08, v_norm);

	vec3 glass_col = ext_col * pane_tint * (1.0 - dirt * 0.65) * (0.48 + 0.52 * jamb_ao);
	// Subtle specular-like transmitted frost sparkle on select clean upper quarries
	float frost = smoothstep(0.65, 0.92, cid_r) * smoothstep(0.35, 0.85, v_norm) * (1.0 - dirt);
	glass_col += vec3(0.05, 0.07, 0.12) * frost;

	// Dark iron leadwork & saddle bars silhouette cleanly against twilight glass
	vec3 lead_col = vec3(0.035, 0.042, 0.065);
	vec3 final_col = mix(glass_col * (brightness / 0.28), lead_col, clamp(iron_work, 0.0, 0.94));

	if (pure_albedo_mode) {
		ALBEDO = clamp(final_col * 1.35, vec3(0.0), vec3(1.0));
	} else {
		ALBEDO = clamp(final_col, vec3(0.0), vec3(0.65));
	}
}
