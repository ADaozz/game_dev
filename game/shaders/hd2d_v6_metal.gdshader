shader_type spatial;
// Cathedral HD-2D V6 — Antique Tarnished Brass & Wrought Iron Shader (Restrained Ecclesiastical Luxury)
//   * Uses independent oxidation_mask so aged recesses stay matte while worn rims catch warm candlelight
//   * Supports pure_albedo_mode; ZERO uniform purple wash!
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D metallic_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D oxidation_mask_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;

uniform bool pure_albedo_mode = false;
uniform float uv_scale = 1.0;
uniform vec2 tex_size = vec2(256.0, 256.0);
uniform float pixel_sharpness : hint_range(0.0, 1.0) = 0.88;
uniform vec3 albedo_tint : source_color = vec3(0.98, 0.94, 0.88);
uniform float albedo_gain : hint_range(0.4, 2.0) = 1.06;
uniform float normal_depth : hint_range(0.0, 1.2) = 0.32;
uniform float bare_rough_min : hint_range(0.25, 0.75) = 0.38;
uniform float oxide_rough_max : hint_range(0.45, 0.92) = 0.74;
uniform float bare_metallic : hint_range(0.35, 1.00) = 0.82;
uniform float oxide_metallic : hint_range(0.00, 0.45) = 0.12;
uniform float ao_strength : hint_range(0.0, 1.0) = 0.52;
uniform float antique_env_fill : hint_range(0.0, 0.40) = 0.16;

uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color_far : source_color = vec3(0.20, 0.24, 0.34);

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

vec2 sharp_uv(vec2 uv, vec2 sz, float sharp) {
	vec2 p = uv * sz;
	vec2 fw = max(fwidth(p), vec2(1e-4));
	vec2 snap = clamp((fract(p) - 0.5) / fw + 0.5, 0.0, 1.0);
	float fade = 1.0 - smoothstep(0.55, 1.32, max(fw.x, fw.y));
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
	if (pure_albedo_mode) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = clamp(alb, vec3(0.0), vec3(1.0));
	} else {
		vec3 nrm = textureGrad(normal_tex, suv, dx, dy).rgb;
		float r_map = textureGrad(roughness_tex, suv, dx, dy).r;
		float m_map = textureGrad(metallic_tex, suv, dx, dy).r;
		float ox = textureGrad(oxidation_mask_tex, suv, dx, dy).r;
		float ao_r = textureGrad(ao_tex, suv, dx, dy).r;

		float rgh = clamp(mix(max(bare_rough_min, r_map), oxide_rough_max, ox * 0.85), 0.36, 0.76);
		float met = clamp(mix(max(0.74, bare_metallic * max(0.84, m_map)), oxide_metallic, ox), 0.08, 0.94);

		float hemi = 0.45 + 0.55 * clamp(v_world_nrm.y * 0.5 + 0.5, 0.0, 1.0);
		vec3 warm_bounce = mix(vec3(0.46, 0.48, 0.58), vec3(1.04, 0.88, 0.64), hemi);
		vec3 emis = alb * warm_bounce * antique_env_fill * (1.0 - ox * 0.45) * (0.40 + 0.60 * ao_r);

		if (enable_aerial_fog) {
			float d = length(CAMERA_POSITION_WORLD - v_world_pos);
			float df = smoothstep(26.0, 80.0, d) * 0.22;
			alb = mix(alb, aerial_color_far * 0.56, df * 0.42);
			emis += aerial_color_far * df * 0.05;
		}
		ALBEDO = clamp(alb, vec3(0.0), vec3(1.0));
		NORMAL_MAP = nrm;
		NORMAL_MAP_DEPTH = normal_depth;
		ROUGHNESS = rgh;
		METALLIC = met;
		SPECULAR = mix(0.42, 0.16, ox);
		AO = mix(1.0, ao_r, ao_strength);
		AO_LIGHT_AFFECT = 0.58;
		EMISSION = emis;
	}
}
