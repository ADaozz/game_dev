shader_type spatial;
// Cathedral HD-2D V9.1 — Boss-HP Shatterable Stained Glass Shader
// Supports intact (0.0), fractured (0.5), and shattered (1.0) states exposing the hollow exterior sky & distant spires!
render_mode blend_mix, depth_draw_opaque, cull_disabled, unshaded;

uniform sampler2D glass_albedo : source_color, filter_nearest_mipmap_anisotropic, repeat_disable;
uniform sampler2D glass_mosaic : filter_nearest_mipmap_anisotropic, repeat_disable;
uniform bool raw_unlit = false;
uniform float daylight_intensity : hint_range(0.4, 3.0) = 1.52;
uniform float sun_warmth : hint_range(0.0, 0.6) = 0.22;
uniform float lead_darkness : hint_range(0.4, 0.98) = 0.90;
uniform float saturation : hint_range(0.5, 1.4) = 1.00;
uniform float jamb_vignette : hint_range(0.0, 0.6) = 0.24;
uniform vec3 sky_tint : source_color = vec3(1.02, 0.98, 1.02);
uniform float shatter_ratio : hint_range(0.0, 1.0) = 0.0;
uniform float time_sec = 0.0;

float h21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}

void fragment() {
	vec2 guv = UV;
	vec4 raw = texture(glass_albedo, guv);
	if (raw.a < 0.35) {
		discard;
	}

	// Boss-HP dynamic glass fracturing & shattering (exposes genuine hollow exterior twilight & spires!)
	float crack_glow = 0.0;
	if (shatter_ratio > 0.01) {
		vec2 p = (guv - vec2(0.50, 0.46)) * vec2(1.18, 0.92);
		float ang = atan(p.y, p.x);
		float r = length(p);
		// Sharp jagged glass shard boundary using discrete polygonal angular sectors
		float seg = floor((ang + 3.14159) / 0.3927);
		float jag = 0.84 + 0.30 * h21(vec2(seg, 7.13)) + 0.12 * sin(ang * 11.0 + seg);
		float hole_r = shatter_ratio * 0.78 * jag;
		if (r < hole_r) {
			discard;
		}
		// Radial fracture lines spreading beyond the open shattered cavity
		float ray_d = abs(fract((ang + 3.14159) / 0.5236) - 0.5);
		float crack_line = (1.0 - smoothstep(0.0, 0.045, ray_d)) * smoothstep(hole_r + 0.32, hole_r, r);
		float rim = 1.0 - smoothstep(hole_r, hole_r + 0.042, r);
		crack_glow = max(rim * 0.95, crack_line * 0.65) * smoothstep(0.05, 0.45, shatter_ratio);
	}

	if (raw_unlit) {
		ALBEDO = raw.rgb;
	} else {
		vec3 mos = texture(glass_mosaic, guv).rgb;
		float lead = mos.r;
		float seed = mos.g;
		float bevel = mos.b;

		float zenith = mix(0.82, 1.15, smoothstep(1.0, 0.06, guv.y));
		float cloud = 0.96 + 0.04 * sin(time_sec * 0.32 + guv.x * 2.2 - guv.y * 1.5);
		float ndv = abs(dot(NORMAL, VIEW));
		float shard_glint = 0.93 + 0.12 * sin(seed * 21.7 + ndv * 3.2);
		float patina = mix(0.86, 1.04, smoothstep(0.05, 0.72, bevel));

		vec3 col = raw.rgb;
		float lum = dot(col, vec3(0.299, 0.587, 0.114));
		col = clamp(mix(vec3(lum), col, saturation), vec3(0.0), vec3(1.0));
		vec3 temp = mix(vec3(0.96, 0.93, 1.04), vec3(1.08, 0.98, 0.84), smoothstep(0.18, 0.72, col.r - col.b * 0.42));
		col *= mix(vec3(1.0), temp, sun_warmth);

		float vig_x = smoothstep(0.0, 0.10, guv.x) * smoothstep(1.0, 0.90, guv.x);
		float vig_y = smoothstep(0.0, 0.05, guv.y) * smoothstep(1.0, 0.93, guv.y);
		float vig = mix(1.0 - jamb_vignette, 1.0, vig_x * vig_y);

		vec3 lit = col * sky_tint * zenith * cloud * shard_glint * patina * vig * (daylight_intensity + shatter_ratio * 0.32);
		vec3 pewter = vec3(0.025, 0.022, 0.036);
		lit = mix(lit, pewter, lead * lead_darkness);
		lit += vec3(0.95, 0.97, 1.08) * crack_glow * 1.40;
		lit = lit / (vec3(1.0) + lit * 0.28);
		ALBEDO = lit;
	}
}
