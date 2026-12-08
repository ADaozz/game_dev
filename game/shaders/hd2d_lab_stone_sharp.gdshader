shader_type spatial;
// Pixel Material Lab — Hardware Filter Mode 3: sharp_bilinear_aniso (analytical fwidth AA + textureGrad)
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D metallic_tex : filter_linear_mipmap_anisotropic, repeat_enable;

uniform float uv_scale = 1.0;
uniform vec2 tex_size = vec2(128.0, 128.0);
uniform float pixel_sharpness : hint_range(0.0, 1.0) = 0.88;
uniform vec3 albedo_tint : source_color = vec3(1.0);
uniform float albedo_gain : hint_range(0.2, 2.2) = 1.0;
uniform float normal_depth : hint_range(0.0, 2.5) = 0.90;
uniform float rough_min : hint_range(0.05, 1.0) = 0.62;
uniform float rough_max : hint_range(0.08, 1.0) = 0.96;
uniform float rough_override = -1.0;
uniform bool use_metallic_map = false;
uniform float metallic_scale : hint_range(0.0, 1.0) = 0.0;
uniform float specular_cap : hint_range(0.0, 1.0) = 0.24;
uniform float ao_strength : hint_range(0.0, 1.0) = 0.55;
uniform float macro_weather_amp : hint_range(0.0, 0.25) = 0.0;
uniform float vault_darken_start = 19.5;
uniform float vault_darken_strength = 0.0;
uniform float base_damp_strength = 0.0;
uniform float apse_backlight_dim = 0.0;

uniform bool receive_projection = false;
uniform float proj_strength = 0.0;
uniform vec3 sun_dir = vec3(-0.070, -0.520, 0.851);
uniform float glass_plane_z = -16.08;
uniform sampler2D proj_left_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_left_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_center_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_center_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_right_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_right_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 hero_world_pos = vec3(-7.6, 0.0, 8.8);

uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color_far : source_color = vec3(0.24, 0.22, 0.34);
uniform vec3 aerial_color_mist : source_color = vec3(0.46, 0.38, 0.52);
uniform vec3 aerial_color_aisle : source_color = vec3(0.32, 0.31, 0.44);
uniform float aerial_start_dist = 27.0;
uniform float aerial_end_dist = 82.0;
uniform float aerial_max = 0.56;
uniform float aisle_mist_strength = 0.48;
uniform float choir_mist_strength = 0.40;

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

vec2 sharp_pixel_uv(vec2 uv, vec2 sz, float sharp) {
	vec2 p = uv * sz;
	vec2 fw = max(fwidth(p), vec2(1e-4));
	vec2 fl = floor(p);
	vec2 fr = fract(p);
	vec2 snap = clamp((fr - 0.5) / fw + 0.5, 0.0, 1.0);
	float dist_fade = 1.0 - smoothstep(0.55, 1.30, max(fw.x, fw.y));
	return mix(p, fl + snap, sharp * dist_fade) / sz;
}
float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x), mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y);
}
vec3 sample_glass(sampler2D tn, sampler2D tf, vec2 uv, float sm, float dp) {
	if (uv.x < -0.06 || uv.x > 1.06 || uv.y < -0.06 || uv.y > 1.06) return vec3(0.0);
	vec2 ur = clamp(uv + vec2(dp, -dp * 0.6), 0.0, 1.0);
	vec2 ug = clamp(uv, 0.0, 1.0);
	vec2 ub = clamp(uv + vec2(-dp, dp * 0.6), 0.0, 1.0);
	vec3 c = mix(vec3(texture(tn, ur).r, texture(tn, ug).g, texture(tn, ub).b),
	             vec3(texture(tf, ur).r, texture(tf, ug).g, texture(tf, ub).b), sm);
	float ep = mix(0.025, 0.075, sm);
	float m = smoothstep(-0.01, ep, uv.x) * smoothstep(1.01, 1.0 - ep, uv.x)
	        * smoothstep(-0.01, ep, uv.y) * smoothstep(1.01, 1.0 - ep, uv.y);
	return c * m;
}
void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec2 buv = UV * uv_scale;
	vec2 duv_dx = dFdx(buv);
	vec2 duv_dy = dFdy(buv);
	vec2 suv = sharp_pixel_uv(buv, tex_size, pixel_sharpness);

	vec3 alb = textureGrad(albedo_tex, suv, duv_dx, duv_dy).rgb;
	vec3 nrm = textureGrad(normal_tex, suv, duv_dx, duv_dy).rgb;
	float r_raw = textureGrad(roughness_tex, suv, duv_dx, duv_dy).r;
	float ao_raw = textureGrad(ao_tex, suv, duv_dx, duv_dy).r;

	float m_val = 1.0;
	if (macro_weather_amp > 0.001) {
		vec2 wp_q = floor((v_world_pos.xz + vec2(v_world_pos.y * 0.38)) * 2.0) * 0.5;
		float mn = vnoise(wp_q * 0.11) * 0.65 + vnoise(wp_q * 0.28 + vec2(17.3, 9.1)) * 0.35;
		m_val = 1.0 + (mn - 0.5) * 2.0 * macro_weather_amp;
	}
	float floor_contact = 1.0 - base_damp_strength * (1.0 - smoothstep(0.0, 1.15, v_world_pos.y)) * (1.0 - abs(v_world_nrm.y) * 0.55);
	float vault_fade = 1.0 - vault_darken_strength * smoothstep(vault_darken_start, vault_darken_start + 13.5, v_world_pos.y);
	float back_dim = 1.0 - apse_backlight_dim * smoothstep(-10.5, -14.1, v_world_pos.z) * (1.0 - smoothstep(14.0, 16.5, abs(v_world_pos.x)));

	ALBEDO = clamp(alb * albedo_tint * albedo_gain * m_val * floor_contact * vault_fade * back_dim, vec3(0.0), vec3(1.0));
	NORMAL_MAP = nrm;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = rough_override >= 0.0 ? rough_override : clamp(mix(rough_min, rough_max, r_raw), 0.08, 0.98);
	SPECULAR = specular_cap;
	AO = mix(1.0, ao_raw, ao_strength);
	AO_LIGHT_AFFECT = 0.60;
	METALLIC = use_metallic_map ? clamp(textureGrad(metallic_tex, suv, duv_dx, duv_dy).r * metallic_scale, 0.0, 0.85) : metallic_scale;

	vec3 emis = vec3(0.0);
	if (receive_projection && proj_strength > 0.001) {
		vec3 l_ray = normalize(sun_dir);
		vec3 to_sun = -l_ray;
		float ndl = max(dot(v_world_nrm, to_sun), 0.0);
		if (ndl > 0.02 && v_world_pos.z > glass_plane_z + 0.8 && abs(v_world_pos.x) < 16.5) {
			float t = (v_world_pos.z - glass_plane_z) / max(l_ray.z, 0.05);
			vec3 hit = v_world_pos + to_sun * t;
			vec2 nt = (nrm.xy * 2.0 - 1.0) * 0.018;
			float sm = clamp(smoothstep(14.0, 42.0, t), 0.12, 0.66);
			float dp = mix(0.004, 0.013, sm);
			vec3 pc = sample_glass(proj_center_tex, proj_center_soft_tex, vec2((hit.x + 4.10) / 8.20, 1.0 - (hit.y - 3.80) / 17.80) + nt, sm, dp)
			        + sample_glass(proj_left_tex, proj_left_soft_tex, vec2((hit.x + 13.05) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.78), dp * 1.1)
			        + sample_glass(proj_right_tex, proj_right_soft_tex, vec2((hit.x - 7.95) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.78), dp * 1.1);
			float occ = 1.0;
			if (v_world_pos.z > -2.10 && v_world_pos.y < 2.85) {
				float ta = (v_world_pos.z + 2.20) / max(l_ray.z, 0.05);
				if (ta > 0.0 && ta < t) {
					vec3 ha = v_world_pos + to_sun * ta;
					float sa = 0.85 + ta * 0.16;
					occ *= 1.0 - (1.0 - smoothstep(2.5, 2.5 + sa, abs(ha.x))) * (1.0 - smoothstep(2.3, 2.3 + sa * 0.8, ha.y)) * 0.62;
				}
			}
			float pl = dot(pc, vec3(0.299, 0.587, 0.114));
			vec3 pj = pow(max(clamp(mix(vec3(pl), pc, 1.52), vec3(0.0), vec3(1.8)), vec3(0.0001)), vec3(0.88)) * smoothstep(0.02, 0.16, pl);
			float mk = smoothstep(0.42, 0.84, ao_raw);
			vec3 sr = mix(vec3(dot(alb, vec3(0.3, 0.59, 0.11))), alb, 0.58) * 2.45;
			float da = (1.0 - smoothstep(14.5, 20.5, v_world_pos.z)) * smoothstep(-13.8, -5.5, v_world_pos.z) / (1.0 + t * t * 0.00016);
			emis += pj * sr * (0.08 + 0.92 * mk) * ndl * occ * da * proj_strength * 0.56;
		}
	}
	if (enable_aerial_fog) {
		float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
		float df = smoothstep(aerial_start_dist, aerial_end_dist, cam_d);
		float af = smoothstep(14.8, 32.0, abs(v_world_pos.x)) * smoothstep(18.0, -18.0, v_world_pos.z);
		float cl = (1.0 - smoothstep(0.0, 9.2, v_world_pos.y)) * smoothstep(0.5, -13.5, v_world_pos.z);
		float vh = smoothstep(20.5, 34.8, v_world_pos.y) * smoothstep(18.0, 48.0, cam_d);
		vec3 fc = mix(mix(aerial_color_far, aerial_color_aisle, clamp(af * 1.15, 0.0, 1.0)), aerial_color_mist, clamp(cl * 0.85, 0.0, 1.0));
		float fw = clamp(df * aerial_max + af * aisle_mist_strength + cl * choir_mist_strength + vh * 0.42, 0.0, 0.78);
		ALBEDO = mix(ALBEDO, fc * 0.52, fw * 0.68);
		emis = mix(emis, fc * 0.28, fw * 0.48) + fc * fw * 0.16;
	}
	EMISSION = emis;
}
