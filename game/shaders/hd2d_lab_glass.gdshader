shader_type spatial;
// Pixel Material Lab — Crisp Indexed Medieval Stained Glass (supports raw unlit & cathedral backlit modes)
render_mode blend_mix, depth_draw_opaque, cull_disabled, unshaded;

uniform sampler2D glass_albedo : source_color, filter_nearest_mipmap_anisotropic, repeat_disable;
uniform sampler2D glass_mosaic : filter_nearest_mipmap_anisotropic, repeat_disable;
uniform bool raw_unlit = false;
uniform float daylight_intensity : hint_range(0.4, 3.0) = 1.48;
uniform float sun_warmth : hint_range(0.0, 0.6) = 0.20;
uniform float lead_darkness : hint_range(0.4, 0.98) = 0.88;
uniform float saturation : hint_range(0.5, 1.4) = 0.98;
uniform float jamb_vignette : hint_range(0.0, 0.6) = 0.24;
uniform vec3 sky_tint : source_color = vec3(1.03, 0.97, 0.99);
uniform vec2 uv_offset = vec2(0.0, 0.0);
uniform vec2 uv_span = vec2(1.0, 1.0);
uniform float time_sec = 0.0;

void fragment() {
	vec2 guv = uv_offset + UV * uv_span;
	vec4 raw = texture(glass_albedo, guv);
	if (raw.a < 0.35) {
		discard;
	}
	if (raw_unlit) {
		ALBEDO = raw.rgb;
	} else {
		vec3 mos = texture(glass_mosaic, guv).rgb;
		float lead = mos.r;
		float seed = mos.g;
		float bevel = mos.b;

		float zenith = mix(0.80, 1.16, smoothstep(1.0, 0.06, guv.y));
		float cloud = 0.95 + 0.06 * sin(time_sec * 0.36 + guv.x * 2.2 - guv.y * 1.5);
		float ndv = abs(dot(NORMAL, VIEW));
		float shard_glint = 0.92 + 0.14 * sin(seed * 21.7 + ndv * 3.4);
		float patina = mix(0.84, 1.05, smoothstep(0.05, 0.72, bevel));

		vec3 col = raw.rgb;
		float lum = dot(col, vec3(0.299, 0.587, 0.114));
		col = clamp(mix(vec3(lum), col, saturation), vec3(0.0), vec3(1.0));
		vec3 temp = mix(vec3(0.96, 0.92, 1.04), vec3(1.10, 0.98, 0.82), smoothstep(0.18, 0.72, col.r - col.b * 0.42));
		col *= mix(vec3(1.0), temp, sun_warmth);

		float vig_x = smoothstep(0.0, 0.11, guv.x) * smoothstep(1.0, 0.89, guv.x);
		float vig_y = smoothstep(0.0, 0.06, guv.y) * smoothstep(1.0, 0.92, guv.y);
		float vig = mix(1.0 - jamb_vignette, 1.0, vig_x * vig_y);

		vec3 lit = col * sky_tint * zenith * cloud * shard_glint * patina * vig * daylight_intensity;
		vec3 pewter = vec3(0.025, 0.021, 0.036);
		lit = mix(lit, pewter, lead * lead_darkness);
		lit = lit / (vec3(1.0) + lit * 0.28);
		ALBEDO = lit;
	}
}
