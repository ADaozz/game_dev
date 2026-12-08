shader_type spatial;
// Cathedral HD-2D v3 — Classical 14th-Century Medieval Leaded Pot-Metal Stained Glass
//   * Restrained sacred antique luminosity (Chartres indigo-amethyst, smoky plum, aged honey-amber,
//     tarnished ruby — ZERO neon electric cyan or blown-out modern digital illustration white!)
//   * Authentic kiln thickness sparkle, grisaille edge patina along pewter lead cames,
//     zenith-to-sill daylight falloff & soft stone-embrasure shadow vignette!
render_mode blend_mix, depth_draw_opaque, cull_disabled, unshaded;

uniform sampler2D glass_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D glass_mosaic : filter_linear_mipmap, repeat_disable; // R=lead, G=shard_seed, B=bevel
uniform float daylight_intensity : hint_range(0.4, 3.0) = 1.42;
uniform float sun_warmth : hint_range(0.0, 0.6) = 0.24;
uniform float lead_darkness : hint_range(0.4, 0.98) = 0.90;
uniform float saturation : hint_range(0.5, 1.4) = 0.94;
uniform float jamb_vignette : hint_range(0.0, 0.6) = 0.28;
uniform vec3 sky_tint : source_color = vec3(1.04, 0.96, 0.98);
uniform float time_sec = 0.0;

void fragment() {
	vec4 raw = texture(glass_albedo, UV);
	if (raw.a < 0.35) {
		discard;
	}
	vec3 mos = texture(glass_mosaic, UV).rgb;
	float lead = mos.r;
	float seed = mos.g;
	float bevel = mos.b;

	// Natural exterior dawn/dusk vertical radiance (slightly softer near bottom sill stone shadow)
	float zenith = mix(0.76, 1.18, smoothstep(1.0, 0.06, UV.y));
	// Living drifting clouds outside the cathedral!
	float cloud = 0.95 + 0.065 * sin(time_sec * 0.36 + UV.x * 2.2 - UV.y * 1.5);

	// Subtle uneven mouth-blown medieval glass-pane refraction sparkle per hand-cut shard
	float ndv = abs(dot(NORMAL, VIEW));
	float shard_glint = 0.90 + 0.19 * sin(seed * 21.7 + ndv * 3.4);
	// Authentic grisaille dirt accumulation hugging lead grooves + thin translucent inner bevel!
	float patina = mix(0.78, 1.06, smoothstep(0.05, 0.72, bevel));

	vec3 col = raw.rgb;
	float lum = dot(col, vec3(0.299, 0.587, 0.114));
	col = clamp(mix(vec3(lum), col, saturation), vec3(0.0), vec3(1.0));

	// Classical warm amber-gold highlights vs smoky indigo-violet shadow glass
	vec3 temp = mix(vec3(0.96, 0.91, 1.04), vec3(1.12, 0.98, 0.80), smoothstep(0.18, 0.72, col.r - col.b * 0.42));
	col *= mix(vec3(1.0), temp, sun_warmth);

	// Soft stone-embrasure shadow falloff around perimeter so glass feels deeply SET inside 2.1m stone!
	float vig_x = smoothstep(0.0, 0.12, UV.x) * smoothstep(1.0, 0.88, UV.x);
	float vig_y = smoothstep(0.0, 0.07, UV.y) * smoothstep(1.0, 0.91, UV.y);
	float vig = mix(1.0 - jamb_vignette, 1.0, vig_x * vig_y);

	vec3 lit = col * sky_tint * zenith * cloud * shard_glint * patina * vig * daylight_intensity;

	// Heavy hand-soldered antique oxidized pewter-lead cames
	vec3 pewter = vec3(0.025, 0.021, 0.036);
	lit = mix(lit, pewter, lead * lead_darkness);

	// Gentle filmic shoulder roll-off preserving aged iris & robe detail without harsh white blowout!
	lit = lit / (vec3(1.0) + lit * 0.30);
	ALBEDO = lit;
}
