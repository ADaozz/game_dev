shader_type spatial;
// Isolated V7.1 x Knight Gate A2 Pixel-Art Stone Shader
// 100% identical lighting, apse_backlight_dim, violet_accent, optical stained-glass projection & aerial fog
// to frozen hd2d_v7_1_stone.gdshader, upgraded with crisp filter_nearest_mipmap_anisotropic Albedo sampling
// so handcrafted Knight-pipeline pixel clusters stay razor-sharp without bilinear wash!
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;

uniform bool pure_albedo_mode = false;
uniform int hd2d_mode = 2;
uniform float uv_scale = 1.0;
uniform vec2 tex_size = vec2(160.0, 160.0);
uniform float pixel_sharpness : hint_range(0.0, 1.0) = 1.0;
uniform vec3 albedo_tint : source_color = vec3(1.0);
uniform float albedo_gain : hint_range(0.3, 2.0) = 1.0;
uniform float sat_scale : hint_range(0.2, 1.4) = 1.0;
uniform float contrast_compress : hint_range(0.0, 0.7) = 0.0;
uniform float recess_dust_strength : hint_range(0.0, 0.65) = 0.0;
uniform float edge_wear_strength : hint_range(0.0, 0.45) = 0.0;
uniform float arch_sculpt_boost : hint_range(0.0, 0.50) = 0.0;

uniform float normal_depth : hint_range(0.0, 1.2) = 0.34;
uniform float rough_min : hint_range(0.60, 0.98) = 0.74;
uniform float rough_max : hint_range(0.65, 0.99) = 0.96;
uniform float ao_strength : hint_range(0.0, 1.0) = 0.48;
uniform float specular_level : hint_range(0.0, 0.35) = 0.11;
uniform float macro_weather_amp : hint_range(0.0, 0.16) = 0.045;
uniform float vault_darken_start = 20.0;
uniform float vault_darken_strength = 0.24;
uniform float base_damp_strength = 0.22;
uniform float apse_backlight_dim = 0.0;
uniform float time_sec = 0.0;

uniform bool receive_projection = false;
uniform float proj_strength = 0.0;
uniform vec3 sun_dir = vec3(-0.070, -0.520, 0.851);
uniform float glass_plane_z = -16.44;
uniform sampler2D proj_left_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_left_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_center_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_center_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_right_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_right_soft_tex : source_color, filter_linear_mipmap, repeat_disable;

uniform vec3 hero_world_pos = vec3(-1.4, 0.0, 8.4);
uniform float hero_shadow_active : hint_range(0.0, 1.0) = 1.0;
uniform vec3 boss_world_pos = vec3(5.2, 0.0, 7.6);
uniform float boss_shadow_active : hint_range(0.0, 1.0) = 0.0;

uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color_far : source_color = vec3(0.36, 0.29, 0.20);
uniform vec3 aerial_color_aisle : source_color = vec3(0.32, 0.25, 0.17);
uniform float aerial_start_dist = 24.0;
uniform float aerial_end_dist = 82.0;
uniform float aerial_max = 0.22;
uniform float aisle_mist_strength = 0.22;
uniform float violet_accent_strength : hint_range(0.0, 1.0) = 0.50;
uniform vec3 unified_sun_color : source_color = vec3(1.00, 0.86, 0.60);
uniform float glass_reflection_strength : hint_range(0.0, 2.0) = 0.72;

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

float h21(vec2 p) { p = fract(p * vec2(127.1, 311.7)); p += dot(p, p + 34.23); return fract(p.x * p.y); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y);
}
vec3 sample_glass(sampler2D t_sh, sampler2D t_sf, vec2 uv, float sm, float dp) {
	if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) return vec3(0.0);
	vec3 sh = texture(t_sh, uv).rgb;
	vec3 sf = texture(t_sf, uv).rgb;
	vec3 ch = vec3(texture(t_sf, uv + vec2(dp, 0.0)).r, sf.g, texture(t_sf, uv - vec2(dp, 0.0)).b);
	return mix(sh, mix(sf, ch, 0.28), sm);
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 buv = UV * uv_scale;
	// Direct crisp nearest_mipmap_anisotropic lookup preserves exact square pixel clusters!
	vec3 alb = texture(albedo_tex, buv).rgb;
	float alb_lum = dot(alb, vec3(0.299, 0.587, 0.114));
	alb = mix(vec3(alb_lum), alb, sat_scale);
	if (contrast_compress > 0.001) {
		float mid_anchor = 0.44;
		alb = mix(alb, vec3(mid_anchor) + (alb - vec3(mid_anchor)) * (1.0 - contrast_compress), 1.0);
	}
	alb = alb * albedo_tint * albedo_gain;

	if (pure_albedo_mode) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = clamp(alb, vec3(0.0), vec3(1.0));
	} else {
		vec3 nrm = texture(normal_tex, buv).rgb;
		float r_raw = texture(roughness_tex, buv).r;
		float ao_raw = texture(ao_tex, buv).r;
		float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);

		vec2 wp = (abs(v_world_nrm.y) > 0.65) ? v_world_pos.xz : vec2(v_world_pos.x + v_world_pos.z * 0.6, v_world_pos.y);
		float n_macro = vnoise(wp * 0.11) * 0.65 + vnoise(wp * 0.29 + vec2(4.7, 2.1)) * 0.35;
		float n_var = (n_macro - 0.5) * 2.0;

		float mod_f = 1.0 + n_var * macro_weather_amp;
		mod_f *= 1.0 - smoothstep(vault_darken_start, 35.5, v_world_pos.y) * vault_darken_strength;
		if (abs(v_world_nrm.y) < 0.60) {
			mod_f *= 1.0 - smoothstep(1.35, 0.0, v_world_pos.y) * base_damp_strength * (0.65 + 0.35 * n_macro);
		}
		if (apse_backlight_dim > 0.001 && v_world_pos.z < -12.6 && v_world_pos.y > 2.2) {
			mod_f *= 1.0 - smoothstep(-12.6, -15.8, v_world_pos.z) * apse_backlight_dim;
		}
		if (arch_sculpt_boost > 0.001 && v_world_pos.z < -12.0) {
			float cavity = (1.0 - ao_raw);
			float bevel_hi = smoothstep(0.62, 0.94, ao_raw) * smoothstep(-0.2, 0.55, v_world_nrm.y);
			mod_f *= 1.0 - cavity * arch_sculpt_boost * 0.55 + bevel_hi * arch_sculpt_boost * 0.22;
		}

		// Grounded Knight boot contact shadow right on combat floor
		float foot_occ = 1.0;
		if (hero_shadow_active > 0.01 && abs(v_world_nrm.y) > 0.70 && abs(v_world_pos.y - hero_world_pos.y) < 0.15) {
			float fd = length((v_world_pos.xz - hero_world_pos.xz) / vec2(0.62, 0.36));
			foot_occ = 1.0 - (1.0 - smoothstep(0.28, 1.10, fd)) * 0.54 * hero_shadow_active;
		}

		vec3 final_alb = alb * mod_f * foot_occ;
		if (recess_dust_strength > 0.001) {
			float dust_pocket = smoothstep(0.66, 0.28, ao_raw) * smoothstep(-0.15, 0.65, v_world_nrm.y) * (0.65 + 0.35 * n_macro);
			vec3 dust_col = vec3(0.46, 0.44, 0.41);
			final_alb = mix(final_alb, dust_col, dust_pocket * recess_dust_strength);
		}
		if (edge_wear_strength > 0.001) {
			float edge_n = abs(nrm.r - 0.5) + abs(nrm.g - 0.5);
			float wear = smoothstep(0.18, 0.46, edge_n) * smoothstep(0.55, 0.88, ao_raw) * (0.55 + 0.45 * n_macro);
			final_alb = mix(final_alb, final_alb * 1.18 + vec3(0.04, 0.04, 0.03), wear * edge_wear_strength);
		}
		if (hd2d_mode >= 1) {
			// Warm unified shadow anchor matching upper-right golden sunlight (zero conflicting blue-slate wash!)
			float shadow_cr = smoothstep(0.75, 0.25, ao_raw);
			final_alb = mix(final_alb, final_alb * vec3(1.02, 0.97, 0.90), shadow_cr * 0.24);
		}

		ALBEDO = clamp(final_alb, vec3(0.0), vec3(1.0));
		NORMAL_MAP = nrm;
		NORMAL_MAP_DEPTH = normal_depth * (1.0 - smoothstep(32.0, 76.0, cam_d) * 0.40);
		ROUGHNESS = clamp(mix(rough_min, rough_max, clamp(r_raw + n_var * 0.03, 0.0, 1.0)), rough_min, rough_max);
		METALLIC = 0.0;
		SPECULAR = (hd2d_mode >= 1) ? min(specular_level, 0.09) : specular_level;
		AO = mix(1.0, ao_raw, ao_strength);
		AO_LIGHT_AFFECT = 0.58;

		vec3 emis = vec3(0.0);
		// Unified warm golden skylight wrap inside 2.5m splayed stained-glass embrasures (matches upper-right sun!)
		if (v_world_pos.z < -14.12 && v_world_pos.z > -16.65 && v_world_pos.y > 3.5 && v_world_pos.y < 22.0) {
			float near_glass = smoothstep(-14.12, -16.40, v_world_pos.z);
			float d_c = 1.0 - smoothstep(3.8, 5.6, abs(v_world_pos.x));
			float d_s = 1.0 - smoothstep(2.2, 4.0, abs(abs(v_world_pos.x) - 10.5));
			vec3 wrap_c = mix(unified_sun_color * 0.86, unified_sun_color * 1.06, smoothstep(10.0, 17.5, v_world_pos.y));
			emis += wrap_c * near_glass * max(d_c, d_s * step(v_world_pos.y, 15.0)) * 0.28 * (0.45 + 0.55 * ao_raw);
		}
		// Unified warm golden grazing bounce on mid-height piers facing the windows
		if (hd2d_mode >= 1 && violet_accent_strength > 0.01 && abs(v_world_pos.x) > 12.5 && abs(v_world_pos.x) < 17.5 && v_world_pos.y > 2.5 && v_world_pos.y < 18.0 && v_world_pos.z > -13.0 && v_world_pos.z < 18.0) {
			float face_glass = clamp(dot(v_world_nrm, normalize(vec3(-sign(v_world_pos.x) * 0.45, -0.10, -0.88))), 0.0, 1.0);
			float z_fall = smoothstep(18.0, -6.0, v_world_pos.z);
			emis += unified_sun_color * 0.34 * face_glass * z_fall * violet_accent_strength * 0.095 * (0.5 + 0.5 * ao_raw);
		}
		if (receive_projection && proj_strength > 0.001) {
			vec3 l_ray = normalize(sun_dir);
			vec3 to_sun = -l_ray;
			float ndl = max(dot(v_world_nrm, to_sun), 0.0);
			if (ndl > 0.02 && v_world_pos.z > glass_plane_z + 0.8 && abs(v_world_pos.x) < 16.0) {
				float t = (v_world_pos.z - glass_plane_z) / max(l_ray.z, 0.05);
				vec3 hit = v_world_pos + to_sun * t;
				vec2 nt = (nrm.xy * 2.0 - 1.0) * 0.012;
				float sm = clamp(smoothstep(14.0, 42.0, t), 0.14, 0.58);
				float dp = mix(0.002, 0.009, sm);
				float cloud = 0.96 + 0.04 * sin(time_sec * 0.30 + v_world_pos.x * 0.15 - v_world_pos.z * 0.10);
				vec3 pc = sample_glass(proj_center_tex, proj_center_soft_tex, vec2((hit.x + 4.10) / 8.20, 1.0 - (hit.y - 3.80) / 17.80) + nt, sm, dp)
				        + sample_glass(proj_left_tex, proj_left_soft_tex, vec2((hit.x + 13.05) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.72), dp * 1.1)
				        + sample_glass(proj_right_tex, proj_right_soft_tex, vec2((hit.x - 7.95) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.72), dp * 1.1);
				float occ = 1.0;
				if (v_world_pos.z > -2.10 && v_world_pos.y < 2.95) {
					float ta = (v_world_pos.z + 2.20) / max(l_ray.z, 0.05);
					if (ta > 0.0 && ta < t) {
						vec3 ha = v_world_pos + to_sun * ta;
						float sa = 0.85 + ta * 0.16;
						occ *= 1.0 - (1.0 - smoothstep(2.6, 2.6 + sa, abs(ha.x))) * (1.0 - smoothstep(2.4, 2.4 + sa * 0.8, ha.y)) * 0.65;
					}
				}
				if (hero_shadow_active > 0.01 && v_world_pos.y < hero_world_pos.y + 0.18) {
					float th = (v_world_pos.z - hero_world_pos.z) / max(l_ray.z, 0.05);
					if (th > 0.0 && th < 4.8) {
						vec3 hh = v_world_pos + to_sun * th;
						float pen_h = 0.44 + th * 0.09;
						float h_in = 1.0 - smoothstep(0.48, 1.25, length(vec2((hh.x - hero_world_pos.x) / pen_h, (hh.y - (hero_world_pos.y + 0.90)) / 1.05)));
						occ *= 1.0 - h_in * 0.72 * hero_shadow_active;
					}
				}
				float pl = dot(pc, vec3(0.299, 0.587, 0.114));
				vec3 pj = pow(max(clamp(mix(vec3(pl), pc, 1.56), vec3(0.0), vec3(1.75)), vec3(0.0001)), vec3(0.84)) * smoothstep(0.018, 0.12, pl);
				// Harmonize transmitted stained-glass light gently with the warm golden upper-right sun!
				pj *= mix(vec3(1.0), unified_sun_color * 1.12, 0.28);
				float mk = smoothstep(0.28, 0.80, ao_raw);
				vec3 sr = mix(vec3(dot(alb, vec3(0.3, 0.59, 0.11))), alb, 0.58) * 2.25;
				float da = (1.0 - smoothstep(16.5, 22.8, v_world_pos.z)) * smoothstep(-13.8, -5.5, v_world_pos.z) / (1.0 + t * t * 0.00013);
				emis += pj * sr * (0.20 + 0.80 * mk) * ndl * occ * da * cloud * proj_strength * 0.96 * foot_occ;
			}

			// Vivid mirror-aligned stained-glass reflection across centuries-worn horizontal flagstones!
			if (glass_reflection_strength > 0.01 && abs(v_world_nrm.y) > 0.78 && v_world_pos.z > -1.0 && v_world_pos.z < 20.5 && abs(v_world_pos.x) < 14.5) {
				vec3 view_dir = normalize(CAMERA_POSITION_WORLD - v_world_pos);
				vec3 refl_dir = reflect(-view_dir, normalize(vec3((nrm.x - 0.5) * 0.18, 1.0, (nrm.y - 0.5) * 0.18)));
				if (refl_dir.z < -0.05) {
					float tr = (glass_plane_z - v_world_pos.z) / refl_dir.z;
					if (tr > 0.0 && tr < 75.0) {
						vec3 rhit = v_world_pos + refl_dir * tr;
						vec2 rnt = (nrm.xy * 2.0 - 1.0) * 0.018;
						vec3 rc = sample_glass(proj_center_tex, proj_center_soft_tex, vec2((rhit.x + 4.10) / 8.20, 1.0 - (rhit.y - 3.80) / 17.80) + rnt, 0.52, 0.008)
						        + sample_glass(proj_left_tex, proj_left_soft_tex, vec2((rhit.x + 13.05) / 5.10, 1.0 - (rhit.y - 4.20) / 10.40) + rnt, 0.56, 0.009)
						        + sample_glass(proj_right_tex, proj_right_soft_tex, vec2((rhit.x - 7.95) / 5.10, 1.0 - (rhit.y - 4.20) / 10.40) + rnt, 0.56, 0.009);
						float rl = dot(rc, vec3(0.299, 0.587, 0.114));
						vec3 rj = pow(max(clamp(mix(vec3(rl), rc, 1.48), vec3(0.0), vec3(1.65)), vec3(0.0001)), vec3(0.88)) * smoothstep(0.02, 0.14, rl);
						float fres = pow(1.0 - max(dot(vec3(0.0, 1.0, 0.0), view_dir), 0.0), 1.85);
						float wear_sheen = (0.35 + 0.65 * smoothstep(0.40, 0.85, ao_raw)) * (0.45 + 0.55 * (1.0 - clamp(r_raw, 0.0, 1.0)));
						float rfade = smoothstep(20.5, 13.0, v_world_pos.z) * smoothstep(-1.0, 3.0, v_world_pos.z);
						emis += rj * mix(vec3(1.0), unified_sun_color * 1.08, 0.22) * fres * wear_sheen * rfade * glass_reflection_strength * 0.68 * foot_occ;
					}
				}
			}
		}
		if (enable_aerial_fog) {
			float df = smoothstep(aerial_start_dist, aerial_end_dist, cam_d);
			float af = smoothstep(15.2, 32.0, abs(v_world_pos.x)) * smoothstep(20.0, -18.0, v_world_pos.z);
			float vh = smoothstep(22.0, 35.0, v_world_pos.y) * smoothstep(22.0, 52.0, cam_d);
			float fw = clamp(df * aerial_max + af * aisle_mist_strength + vh * 0.22, 0.0, 0.34);
			vec3 fc = mix(aerial_color_far, aerial_color_aisle, clamp(af * 1.1, 0.0, 1.0));
			ALBEDO = mix(ALBEDO, fc * 0.54, fw * 0.44);
			emis = mix(emis, fc * 0.22, fw * 0.26) + fc * fw * 0.045;
		}
		EMISSION = emis;
	}
}

void light() {
	if (!pure_albedo_mode) {
		float ndl = max(dot(NORMAL, LIGHT), 0.0);
		vec3 le = LIGHT_COLOR * ATTENUATION;
		if (hd2d_mode == 0) {
			DIFFUSE_LIGHT += ndl * le * (1.0 / PI);
			vec3 h = normalize(LIGHT + VIEW);
			float ndh = max(dot(NORMAL, h), 0.0);
			float sp = pow(ndh, mix(14.0, 56.0, 1.0 - ROUGHNESS));
			SPECULAR_LIGHT += sp * le * (specular_level * 1.45) * (1.0 - ROUGHNESS * 0.62) * 0.42;
		} else {
			float soft_step = mix(ndl, floor(ndl * 5.0 + 0.45) / 5.0, 0.28);
			float sculpted = smoothstep(0.0, 0.94, soft_step) * 0.92 + ndl * 0.08;
			vec3 hue_shift = mix(vec3(0.92, 0.85, 0.74), vec3(1.12, 1.02, 0.84), smoothstep(0.08, 0.68, sculpted));
			DIFFUSE_LIGHT += sculpted * le * hue_shift * (1.02 / PI);
			vec3 h = normalize(LIGHT + VIEW);
			float ndh = max(dot(NORMAL, h), 0.0);
			float sp = pow(ndh, mix(14.0, 34.0, 1.0 - ROUGHNESS)) * smoothstep(0.08, 0.38, ndl);
			SPECULAR_LIGHT += sp * le * specular_level * (1.0 - ROUGHNESS * 0.84) * 0.16;
		}
	}
}
