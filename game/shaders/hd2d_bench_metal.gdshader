shader_type spatial;
// Cathedral HD-2D v4 (LOCKED SPEC) — Gothic Antique Metal / Armillary Shader w/ SEPARATE Oxidation Mask
//   * Spec compliance: bare brass metallic [0.80, 1.00], roughness [0.35, 0.70], normal [0.20, 0.40]
//   * Unified 5-plane cathedral interior incense mist matching hd2d_bench_stone.gdshader!
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D metallic_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D oxidation_mask_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;

uniform float uv_scale = 1.0;
uniform vec2 tex_size = vec2(256.0, 256.0);
uniform float pixel_sharpness : hint_range(0.0, 1.0) = 0.88;
uniform vec3 albedo_tint : source_color = vec3(1.00, 0.98, 0.94);
uniform float albedo_gain : hint_range(0.4, 2.0) = 1.14;
uniform float normal_depth : hint_range(0.0, 1.2) = 0.34;
uniform float bare_rough_min : hint_range(0.20, 0.70) = 0.35;
uniform float oxide_rough_max : hint_range(0.40, 0.90) = 0.70;
uniform float bare_metallic : hint_range(0.40, 1.00) = 0.86;
uniform float oxide_metallic : hint_range(0.00, 0.45) = 0.14;
uniform float ao_strength : hint_range(0.0, 1.0) = 0.54;
uniform float antique_env_fill : hint_range(0.0, 0.45) = 0.24;

uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color_far : source_color = vec3(0.32, 0.27, 0.44);
uniform vec3 aerial_color_mist : source_color = vec3(0.56, 0.45, 0.64);
uniform float aerial_start_dist = 18.0;
uniform float aerial_end_dist = 70.0;

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

vec2 sharp_uv(vec2 uv, vec2 sz, float sharp) {
	vec2 p = uv * sz;
	vec2 fw = max(fwidth(p), vec2(1e-4));
	vec2 snap = clamp((fract(p) - 0.5) / fw + 0.5, 0.0, 1.0);
	float fade = 1.0 - smoothstep(0.52, 1.28, max(fw.x, fw.y));
	return mix(p, floor(p) + snap, sharp * fade) / sz;
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 buv = UV * uv_scale;
	vec2 dx = dFdx(buv); vec2 dy = dFdy(buv);
	vec2 suv = sharp_uv(buv, tex_size, pixel_sharpness);

	vec3 alb = textureGrad(albedo_tex, suv, dx, dy).rgb * albedo_tint * albedo_gain;
	vec3 nrm = textureGrad(normal_tex, suv, dx, dy).rgb;
	float r_map = textureGrad(roughness_tex, suv, dx, dy).r;
	float m_map = textureGrad(metallic_tex, suv, dx, dy).r;
	float ox = textureGrad(oxidation_mask_tex, suv, dx, dy).r;
	float ao_r = textureGrad(ao_tex, suv, dx, dy).r;

	float rgh = clamp(mix(max(bare_rough_min, r_map), oxide_rough_max, ox * 0.85), 0.35, 0.70);
	float met = clamp(mix(max(0.80, bare_metallic * max(0.85, m_map)), oxide_metallic, ox), 0.08, 0.98);

	float hemi = 0.45 + 0.55 * clamp(v_world_nrm.y * 0.5 + 0.5, 0.0, 1.0);
	vec3 warm_bounce = mix(vec3(0.58, 0.48, 0.64), vec3(1.06, 0.89, 0.64), hemi);
	vec3 emis = alb * warm_bounce * antique_env_fill * (1.0 - ox * 0.42) * (0.38 + 0.62 * ao_r);

	if (enable_aerial_fog) {
		float d = length(CAMERA_POSITION_WORLD - v_world_pos);
		float df = smoothstep(aerial_start_dist, aerial_end_dist, d) * 0.32;
		float cl = (1.0 - smoothstep(0.0, 7.5, v_world_pos.y)) * smoothstep(2.0, -13.5, v_world_pos.z) * 0.22;
		float vh = smoothstep(19.0, 34.0, v_world_pos.y) * 0.18;
		float fw = clamp(df + cl + vh, 0.0, 0.44);
		vec3 fc = mix(aerial_color_far, aerial_color_mist, clamp(cl * 2.2, 0.0, 1.0));
		alb = mix(alb, fc * 0.54, fw * 0.46);
		emis = mix(emis, fc * 0.28, fw * 0.36) + fc * fw * 0.10;
	}

	ALBEDO = clamp(alb, vec3(0.0), vec3(1.0));
	NORMAL_MAP = nrm;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = rgh;
	METALLIC = met;
	SPECULAR = mix(0.46, 0.18, ox);
	AO = mix(1.0, ao_r, ao_strength);
	AO_LIGHT_AFFECT = 0.60;
	EMISSION = emis;
}
