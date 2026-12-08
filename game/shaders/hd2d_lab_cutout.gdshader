shader_type spatial;
// Pixel Material Lab — Crisp Hardware Nearest-Mipmap-Aniso Alpha-Cutout Shader (Cloth, Ivy, Flora)
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_disable;
uniform float alpha_scissor : hint_range(0.1, 0.9) = 0.42;
uniform vec3 tint : source_color = vec3(1.0, 1.0, 1.0);
uniform float roughness_val : hint_range(0.3, 1.0) = 0.90;
uniform float self_illum : hint_range(0.0, 0.45) = 0.05;
uniform bool anchor_bottom = false;
uniform bool use_root_ao = true;
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color : source_color = vec3(0.28, 0.25, 0.38);
uniform float aerial_start_dist = 27.0;
uniform float aerial_end_dist = 82.0;

varying vec3 v_world_pos;

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 c = texture(albedo_tex, UV);
	if (c.a < alpha_scissor) {
		discard;
	}
	vec3 col = c.rgb * tint;
	if (use_root_ao) {
		float root_ao = anchor_bottom ? mix(0.72, 1.0, smoothstep(1.0, 0.55, UV.y)) : mix(0.78, 1.0, smoothstep(0.0, 0.25, UV.y));
		col *= root_ao;
	}
	vec3 emis = col * self_illum;
	if (enable_aerial_fog) {
		float d = length(CAMERA_POSITION_WORLD - v_world_pos);
		float df = smoothstep(aerial_start_dist, aerial_end_dist, d) * 0.52;
		float vh = smoothstep(20.0, 34.0, v_world_pos.y) * 0.30;
		float fw_a = clamp(df + vh, 0.0, 0.68);
		col = mix(col, aerial_color * 0.55, fw_a * 0.65);
		emis = mix(emis, aerial_color * 0.25, fw_a * 0.50) + aerial_color * fw_a * 0.12;
	}
	ALBEDO = col;
	ROUGHNESS = roughness_val;
	METALLIC = 0.0;
	SPECULAR = 0.14;
	EMISSION = emis;
}
