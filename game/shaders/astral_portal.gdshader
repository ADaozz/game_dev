shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded;

// Boss Phase III Celestial Void Portal ('门之代行者' — Avatar of the Gate)
// Polar-UV pixel-art starry abyss with subtle swirling violet-indigo nebula,
// delicate antique-gold astrolabe etchings, tiny twinkling pixel stars,
// and a soft feathered event-horizon edge.

uniform vec3 abyss_color : source_color = vec3(0.014, 0.008, 0.042);
uniform vec3 nebula_inner : source_color = vec3(0.14, 0.055, 0.30);
uniform vec3 nebula_outer : source_color = vec3(0.32, 0.13, 0.56);
uniform vec3 gold_etch : source_color = vec3(0.90, 0.70, 0.30);
uniform vec3 star_warm : source_color = vec3(1.0, 0.91, 0.66);
uniform vec3 star_cool : source_color = vec3(0.76, 0.82, 1.0);
uniform float pixel_res = 136.0;
uniform float intensity : hint_range(0.2, 2.5) = 1.15;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.57);
	return fract(p.x * p.y);
}

void fragment() {
	// Crisp pixel-art UV quantization so the portal belongs natively to our HD-2D pixel world
	vec2 q_cell = floor(UV * pixel_res);
	vec2 q_uv = (q_cell + 0.5) / pixel_res;
	vec2 p = q_uv * 2.0 - 1.0;
	float r = length(p);
	float ang = atan(p.y, p.x);

	if (r > 0.995) {
		discard;
	}

	// Subtle undulating event-horizon radius
	float rim_wave = 0.018 * sin(ang * 7.0 + TIME * 1.4) + 0.012 * cos(ang * 11.0 - TIME * 1.9);
	float rr = r + rim_wave;

	// Deep logarithmic cosmic nebula swirls (dark center so ivory Boss pops!)
	float spiral1 = 0.5 + 0.5 * sin(ang * 3.0 - r * 7.2 + TIME * 0.55);
	float spiral2 = 0.5 + 0.5 * cos(ang * 2.0 + r * 5.4 - TIME * 0.38);
	float cloud = smoothstep(0.24, 0.92, spiral1 * 0.62 + spiral2 * 0.38);
	// Suppress brightness in the inner core for rich chiaroscuro behind the Boss
	float core_dark = smoothstep(0.12, 0.84, r);

	vec3 col = abyss_color;
	col = mix(col, nebula_inner, cloud * 0.62 * (0.28 + 0.72 * core_dark));
	col = mix(col, nebula_outer, pow(cloud, 2.0) * 0.45 * smoothstep(0.35, 0.88, r));

	// Concentric antique-gold celestial astrolabe ring etchings & radial degree ticks
	float ring_a = 1.0 - smoothstep(0.008, 0.019, abs(r - 0.38));
	float ring_b = 1.0 - smoothstep(0.008, 0.019, abs(r - 0.64));
	float ring_c = 1.0 - smoothstep(0.010, 0.022, abs(r - 0.82));
	float ticks_b = step(0.86, cos((ang + TIME * 0.14) * 16.0)) * (1.0 - smoothstep(0.018, 0.032, abs(r - 0.64)));
	float ticks_c = step(0.90, cos((ang - TIME * 0.10) * 24.0)) * (1.0 - smoothstep(0.020, 0.036, abs(r - 0.82)));
	float spoke_mask = step(0.992, abs(cos((ang + TIME * 0.06) * 4.0))) * smoothstep(0.16, 0.24, r) * (1.0 - smoothstep(0.78, 0.84, r));
	float gold_lines = max(max(ring_a * 0.30, ring_b * 0.42), max(ring_c * 0.58, max(max(ticks_b * 0.55, ticks_c * 0.62), spoke_mask * 0.24)));
	col += gold_etch * gold_lines * (0.78 + 0.22 * sin(TIME * 2.2 + r * 8.0));

	// Slowly rotating pixel-grid tiny twinkling stars (two parallax depth layers)
	float rot_a = TIME * 0.035;
	mat2 m_a = mat2(vec2(cos(rot_a), -sin(rot_a)), vec2(sin(rot_a), cos(rot_a)));
	vec2 star_cell_a = floor((m_a * p * 0.5 + 0.5) * 124.0);
	float ha = hash21(star_cell_a);
	float star_a = step(0.985, ha) * (0.45 + 0.55 * sin(TIME * 3.4 + ha * 90.0));

	float rot_b = -TIME * 0.020;
	mat2 m_b = mat2(vec2(cos(rot_b), -sin(rot_b)), vec2(sin(rot_b), cos(rot_b)));
	vec2 star_cell_b = floor((m_b * p * 0.5 + 0.5) * 84.0);
	float hb = hash21(star_cell_b + vec2(17.3, 41.9));
	float star_b = step(0.991, hb) * (0.55 + 0.45 * sin(TIME * 2.6 + hb * 75.0));

	float inside_stars = 1.0 - smoothstep(0.78, 0.92, rr);
	col += mix(star_cool, star_warm, fract(ha * 13.7)) * star_a * 0.95 * inside_stars;
	col += star_warm * star_b * 1.35 * inside_stars;

	// Subtle luminous violet-gold event horizon rim
	float rim_band = smoothstep(0.74, 0.87, rr) * (1.0 - smoothstep(0.87, 0.97, rr));
	vec3 rim_col = mix(vec3(0.46, 0.22, 0.82), gold_etch, 0.36 + 0.24 * sin(ang * 4.0 - TIME * 1.2));
	col += rim_col * rim_band * 0.72;

	// Clean feathered circular alpha fade
	float alpha = (1.0 - smoothstep(0.84, 0.975, rr)) * 0.94;
	if (alpha < 0.02) {
		discard;
	}

	ALBEDO = col * intensity;
	ALPHA = alpha;
}
