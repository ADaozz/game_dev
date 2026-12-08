shader_type spatial;
// Cathedral HD-2D v3 — Crisp Pixel-Art Alpha-Cutout Shader for Damask Banners, Altar Runners,
// Delicate Multi-Plane Ivy Vines & Sunlit Wildflower Flora (w/ natural depth aerial fog & wind sway!)
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 tex_size = vec2(128.0, 288.0);
uniform float alpha_scissor : hint_range(0.1, 0.9) = 0.42;
uniform vec3 tint : source_color = vec3(1.0, 1.0, 1.0);
uniform float roughness_val : hint_range(0.3, 1.0) = 0.90;
uniform float sway_amp : hint_range(0.0, 0.35) = 0.06;
uniform float sway_speed : hint_range(0.0, 4.0) = 1.05;
uniform float sway_phase = 0.0;
uniform bool anchor_bottom = false;
uniform float self_illum : hint_range(0.0, 0.45) = 0.06;
uniform bool enable_aerial_fog = true;
uniform vec3 aerial_color : source_color = vec3(0.28, 0.25, 0.38);
uniform float aerial_start_dist = 26.0;
uniform float aerial_end_dist = 78.0;
uniform float time_sec = 0.0;

varying vec3 v_world_pos;

void vertex() {
	float w = anchor_bottom ? (1.0 - UV.y) : UV.y;
	w = w * w;
	float t = time_sec * sway_speed + sway_phase;
	VERTEX.x += sin(t + VERTEX.y * 0.85) * sway_amp * w;
	VERTEX.z += cos(t * 0.78 + VERTEX.x * 1.15) * sway_amp * 0.65 * w;
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 duv_dx = dFdx(UV);
	vec2 duv_dy = dFdy(UV);
	vec2 p = UV * tex_size;
	vec2 fw = max(fwidth(p), vec2(1e-4));
	vec2 snap = clamp((fract(p) - 0.5) / fw + 0.5, 0.0, 1.0);
	float fade = 1.0 - smoothstep(0.50, 1.25, max(fw.x, fw.y));
	vec2 suv = mix(p, floor(p) + snap, 0.80 * fade) / tex_size;

	vec4 c = textureGrad(albedo_tex, suv, duv_dx, duv_dy);
	if (c.a < alpha_scissor) {
		discard;
	}
	vec3 col = c.rgb * tint;
	// Subtle vertical AO darkening where vines/banners emerge from stone overhang or roots touch cracks
	float root_ao = anchor_bottom ? mix(0.62, 1.0, smoothstep(1.0, 0.55, UV.y)) : mix(0.70, 1.0, smoothstep(0.0, 0.30, UV.y));
	col *= root_ao;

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
