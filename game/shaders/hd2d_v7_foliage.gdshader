shader_type spatial;
// Cathedral HD-2D V7 — Organic Hanging Vines Shader (Asymmetric Edge Feather + Breeze Sway + HD-2D Shading)
//   * Naturally softens straight rectangular top borders into organic creeping leaf clusters!
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_disable;
uniform bool pure_albedo_mode = false;
uniform bool flip_x = false;
uniform vec3 tint : source_color = vec3(0.86, 0.92, 0.80);
uniform float sway_amp : hint_range(0.0, 0.25) = 0.058;
uniform float sway_speed : hint_range(0.0, 4.0) = 0.82;
uniform float sway_phase = 0.0;
uniform float time_sec = 0.0;
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color : source_color = vec3(0.20, 0.24, 0.36);

varying vec3 v_world_pos;

float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }

void vertex() {
	float w = UV.y * UV.y;
	float t = time_sec * sway_speed + sway_phase;
	VERTEX.x += sin(t + VERTEX.y * 0.65) * sway_amp * w;
	VERTEX.z += cos(t * 0.74 + VERTEX.x * 0.90) * sway_amp * 0.55 * w;
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uvv = UV;
	if (flip_x) {
		uvv.x = 1.0 - uvv.x;
	}
	vec4 c = texture(albedo_tex, uvv);
	// Break up rigid rectangular top/side bounding silhouettes organically with pixel-stepped mask!
	float px_u = floor(UV.x * 24.0) / 24.0;
	float top_cut = 0.05 + 0.11 * hash21(vec2(px_u + sway_phase, 3.1));
	float side_taper = abs(UV.x - 0.5) * 2.0;
	float arch_taper = smoothstep(0.0, 0.24, UV.y);
	if (c.a < 0.45 || UV.y < top_cut || (side_taper > 0.72 + 0.28 * arch_taper && UV.y < 0.22)) {
		discard;
	}
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	vec3 alb = clamp(c.rgb * tint, vec3(0.0), vec3(1.0));
	if (pure_albedo_mode) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = alb;
	} else {
		vec3 emis = alb * 0.035;
		if (enable_aerial_fog) {
			float d = length(CAMERA_POSITION_WORLD - v_world_pos);
			float df = smoothstep(26.0, 80.0, d) * 0.20;
			alb = mix(alb, aerial_color * 0.54, df * 0.40);
			emis += aerial_color * df * 0.04;
		}
		ALBEDO = alb;
		ROUGHNESS = 0.88;
		METALLIC = 0.0;
		SPECULAR = 0.08;
		EMISSION = emis;
	}
}
