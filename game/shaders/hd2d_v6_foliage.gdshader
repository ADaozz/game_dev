shader_type spatial;
// Cathedral HD-2D V6 — Hanging Cathedral Vines & Organic Foliage Shader w/ Breeze Sway & Pure Albedo Audit
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_disable;
uniform bool pure_albedo_mode = false;
uniform vec3 tint : source_color = vec3(0.88, 0.92, 0.84);
uniform float sway_amp : hint_range(0.0, 0.25) = 0.065;
uniform float sway_speed : hint_range(0.0, 4.0) = 0.82;
uniform float sway_phase = 0.0;
uniform float time_sec = 0.0;
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color : source_color = vec3(0.20, 0.24, 0.34);

varying vec3 v_world_pos;

void vertex() {
	float w = UV.y * UV.y;
	float t = time_sec * sway_speed + sway_phase;
	VERTEX.x += sin(t + VERTEX.y * 0.65) * sway_amp * w;
	VERTEX.z += cos(t * 0.74 + VERTEX.x * 0.90) * sway_amp * 0.55 * w;
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 c = texture(albedo_tex, UV);
	if (c.a < 0.45) {
		discard;
	}
	vec3 alb = clamp(c.rgb * tint, vec3(0.0), vec3(1.0));
	if (pure_albedo_mode) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = alb;
	} else {
		vec3 emis = alb * 0.03;
		if (enable_aerial_fog) {
			float d = length(CAMERA_POSITION_WORLD - v_world_pos);
			float df = smoothstep(26.0, 80.0, d) * 0.22;
			alb = mix(alb, aerial_color * 0.54, df * 0.42);
			emis += aerial_color * df * 0.04;
		}
		ALBEDO = alb;
		ROUGHNESS = 0.88;
		METALLIC = 0.0;
		SPECULAR = 0.10;
		EMISSION = emis;
	}
}
