shader_type spatial;
// Cathedral HD-2D V7 — Configurable HD-2D A/B/C Gothic Limestone & Oak Shader
//   * hd2d_mode = 0 (Candidate A): Standard V6 Forward+ PBR realistic baseline
//   * hd2d_mode = 1/2 (Candidates B & C): Signature Octopath Traveler II HD-2D Artistic Shading!
//       - Preserves crisp handcrafted pixel-art clusters via analytical fwidth sharp_uv
//       - Soft-sculpted painterly tonal grouping (ZERO harsh cartoon cel bands or thick outlines!)
//       - Subtle cool-slate shadow tint & warm-ivory lit highlight hue shift (eliminates sterile grey 3D CG!)
//       - Restrained matte specular control (kills plastic PBR sheen while catching subtle warm candlelight!)
//       - Localized delicate violet stained-glass grazing bounce on apse embrasures & floor!
//   * Supports 100% genuine Pure Albedo audit mode (pure_albedo_mode = true)
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;

uniform bool pure_albedo_mode = false;
uniform int hd2d_mode = 2;  // 0=A (V6 PBR), 1=B (Artistic HD-2D), 2=C (HD-2D + Diorama Grade)
uniform float uv_scale = 1.0;
uniform vec2 tex_size = vec2(384.0, 384.0);
uniform float pixel_sharpness : hint_range(0.0, 1.0) = 0.88;
uniform vec3 albedo_tint : source_color = vec3(1.0);
uniform float albedo_gain : hint_range(0.3, 2.0) = 1.0;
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

uniform vec3 hero_world_pos = vec3(-5.8, 0.0, 9.2);
uniform float hero_shadow_active : hint_range(0.0, 1.0) = 1.0;
uniform vec3 boss_world_pos = vec3(5.2, 0.0, 7.6);
uniform float boss_shadow_active : hint_range(0.0, 1.0) = 1.0;

// Localized atmospheric depth & subtle lavender-indigo stained-glass air reflection (ONLY when enabled!)
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color_far : source_color = vec3(0.20, 0.24, 0.36);
uniform vec3 aerial_color_aisle : source_color = vec3(0.16, 0.20, 0.34);
uniform float aerial_start_dist = 24.0;
uniform float aerial_end_dist = 82.0;
uniform float aerial_max = 0.24;
uniform float aisle_mist_strength = 0.24;
uniform float violet_accent_strength : hint_range(0.0, 1.0) = 0.45;

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

vec2 sharp_uv(vec2 uv, vec2 sz, float sharp) {
	vec2 p = uv * sz;
	vec2 fw = max(fwidth(p), vec2(1e-4));
	vec2 snap = clamp((fract(p) - 0.5) / fw + 0.5, 0.0, 1.0);
	float fade = 1.0 - smoothstep(0.55, 1.38, max(fw.x, fw.y));
	return mix(p, floor(p) + snap, sharp * fade) / sz;
}

float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x), mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y);
}

vec3 sample_glass(sampler2D tn, sampler2D tf, vec2 uv, float sm, float dp) {
	if (uv.x < -0.05 || uv.x > 1.05 || uv.y < -0.05 || uv.y > 1.05) return vec3(0.0);
	vec2 ur = clamp(uv + vec2(dp, -dp * 0.5), 0.0, 1.0);
	vec2 ug = clamp(uv, 0.0, 1.0);
	vec2 ub = clamp(uv + vec2(-dp, dp * 0.5), 0.0, 1.0);
	vec3 c = mix(vec3(texture(tn, ur).r, texture(tn, ug).g, texture(tn, ub).b),
	             vec3(texture(tf, ur).r, texture(tf, ug).g, texture(tf, ub).b), sm);
	float ep = mix(0.025, 0.075, sm);
	return c * smoothstep(-0.01, ep, uv.x) * smoothstep(1.01, 1.0 - ep, uv.x)
	         * smoothstep(-0.01, ep, uv.y) * smoothstep(1.01, 1.0 - ep, uv.y);
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 buv = UV * uv_scale;
	vec2 dx = dFdx(buv); vec2 dy = dFdy(buv);
	float sharp_use = (hd2d_mode >= 1) ? max(pixel_sharpness, 0.90) : pixel_sharpness;
	vec2 suv = sharp_uv(buv, tex_size, sharp_use);

	vec3 alb = textureGrad(albedo_tex, suv, dx, dy).rgb;
	if (pure_albedo_mode) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = clamp(alb * albedo_tint, vec3(0.0), vec3(1.0));
	} else {
		vec3 nrm = textureGrad(normal_tex, suv, dx, dy).rgb;
		float r_raw = textureGrad(roughness_tex, suv, dx, dy).r;
		float ao_raw = textureGrad(ao_tex, suv, dx, dy).r;

		float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
		float depth_soft = enable_aerial_fog ? smoothstep(26.0, 68.0, cam_d) : 0.0;
		float contrast_keep = 1.0 - depth_soft * 0.20;

		float m_val = 1.0;
		vec3 m_temp = vec3(1.0);
		if (macro_weather_amp > 0.001) {
			vec2 wp_q = floor((v_world_pos.xz + vec2(v_world_pos.y * 0.35)) * 1.5) * 0.667;
			float mn1 = vnoise(wp_q * 0.095);
			float mn2 = vnoise(wp_q * 0.24 + vec2(17.3, 9.1));
			float mn = mn1 * 0.62 + mn2 * 0.38;
			m_val = 1.0 + (mn - 0.5) * 2.0 * macro_weather_amp;
			m_temp = mix(vec3(0.97, 0.98, 1.03), vec3(1.03, 1.01, 0.96), mn1);
		}

		// Grounded contact shadows & architectural moisture near bases, corners & sills
		float floor_contact = 1.0 - base_damp_strength * (1.0 - smoothstep(0.0, 1.35, v_world_pos.y)) * (1.0 - abs(v_world_nrm.y) * 0.45);
		float wall_corner_damp = 1.0 - 0.14 * smoothstep(10.0, 15.6, abs(v_world_pos.x)) * (1.0 - smoothstep(0.0, 3.2, v_world_pos.y));
		float pier_ao = 1.0 - 0.18 * exp(-pow((abs(v_world_pos.x) - 15.2) / 2.2, 2.0)) * smoothstep(1.5, 0.0, v_world_pos.y);
		float vault_fade = 1.0 - vault_darken_strength * smoothstep(vault_darken_start, vault_darken_start + 14.0, v_world_pos.y);
		float back_dim = 1.0 - apse_backlight_dim * smoothstep(-10.5, -14.1, v_world_pos.z) * (1.0 - smoothstep(14.0, 16.5, abs(v_world_pos.x)));

		float sill_damp = 1.0;
		if (v_world_pos.z < -13.8 && v_world_pos.z > -15.2 && v_world_pos.y < 4.2 && v_world_pos.y > 0.2) {
			float d_c = exp(-pow((abs(v_world_pos.x) - 3.6) / 1.1, 2.0));
			float d_s = exp(-pow((abs(v_world_pos.x) - 10.5) / 2.2, 2.0));
			sill_damp = 1.0 - max(d_c, d_s) * 0.16 * smoothstep(0.2, 3.6, v_world_pos.y);
		}

		// Subtle micro-contrast clarity boost in HD-2D Modes B/C so pixel clusters pop cleanly against 3D forms
		vec3 base_alb = alb * albedo_tint * albedo_gain * m_val * m_temp * floor_contact * wall_corner_damp * pier_ao * vault_fade * back_dim * sill_damp;
		if (hd2d_mode >= 1) {
			float l0 = dot(base_alb, vec3(0.299, 0.587, 0.114));
			base_alb = mix(vec3(l0), base_alb, 1.06);
		}

		ALBEDO = clamp(base_alb, vec3(0.0), vec3(1.0));
		NORMAL_MAP = nrm;
		NORMAL_MAP_DEPTH = normal_depth * (0.58 + 0.42 * contrast_keep);
		ROUGHNESS = clamp(r_raw, (hd2d_mode >= 1) ? max(rough_min, 0.78) : rough_min, rough_max);
		METALLIC = 0.0;
		SPECULAR = (hd2d_mode >= 1) ? min(specular_level, 0.09) : specular_level;
		AO = mix(1.0, ao_raw, ao_strength);
		AO_LIGHT_AFFECT = 0.56;

		vec3 emis = vec3(0.0);

		// Localized fantasy violet-gold skylight wrap strictly inside 2.5m splayed stained-glass embrasures!
		if (v_world_pos.z < -14.12 && v_world_pos.z > -16.65 && v_world_pos.y > 3.5 && v_world_pos.y < 22.0) {
			float near_glass = smoothstep(-14.12, -16.40, v_world_pos.z);
			float d_c = 1.0 - smoothstep(3.8, 5.6, abs(v_world_pos.x));
			float d_s = 1.0 - smoothstep(2.2, 4.0, abs(abs(v_world_pos.x) - 10.5));
			vec3 wrap_c = mix(vec3(0.56, 0.38, 0.88), vec3(0.94, 0.78, 0.52), smoothstep(10.0, 17.5, v_world_pos.y));
			emis += wrap_c * near_glass * max(d_c, d_s * step(v_world_pos.y, 15.0)) * (0.22 + 0.12 * violet_accent_strength) * (0.45 + 0.55 * ao_raw);
		}

		// Subtle localized stained-glass lavender/sapphire grazing reflection on mid-height piers facing the windows!
		if (hd2d_mode >= 1 && violet_accent_strength > 0.01 && abs(v_world_pos.x) > 12.5 && abs(v_world_pos.x) < 17.5 && v_world_pos.y > 2.5 && v_world_pos.y < 18.0 && v_world_pos.z > -13.0 && v_world_pos.z < 18.0) {
			float face_glass = clamp(dot(v_world_nrm, normalize(vec3(-sign(v_world_pos.x) * 0.45, -0.10, -0.88))), 0.0, 1.0);
			float z_fall = smoothstep(18.0, -6.0, v_world_pos.z);
			emis += vec3(0.32, 0.24, 0.54) * face_glass * z_fall * violet_accent_strength * 0.08 * (0.5 + 0.5 * ao_raw);
		}

		// Grounded optical stained-glass floor projection (with Hero & Boss shadow occlusion!)
		if (receive_projection && proj_strength > 0.001) {
			vec3 l_ray = normalize(sun_dir);
			vec3 to_sun = -l_ray;
			float ndl = max(dot(v_world_nrm, to_sun), 0.0);
			if (ndl > 0.02 && v_world_pos.z > glass_plane_z + 0.8 && abs(v_world_pos.x) < 16.0) {
				float t = (v_world_pos.z - glass_plane_z) / max(l_ray.z, 0.05);
				vec3 hit = v_world_pos + to_sun * t;
				vec2 nt = (nrm.xy * 2.0 - 1.0) * 0.012;
				float sm = clamp(smoothstep(14.0, 42.0, t), 0.18, 0.72);
				float dp = mix(0.003, 0.011, sm);
				float cloud = 0.96 + 0.04 * sin(time_sec * 0.30 + v_world_pos.x * 0.15 - v_world_pos.z * 0.10);
				vec3 pc = sample_glass(proj_center_tex, proj_center_soft_tex, vec2((hit.x + 4.10) / 8.20, 1.0 - (hit.y - 3.80) / 17.80) + nt, sm, dp)
				        + sample_glass(proj_left_tex, proj_left_soft_tex, vec2((hit.x + 13.05) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.80), dp * 1.1)
				        + sample_glass(proj_right_tex, proj_right_soft_tex, vec2((hit.x - 7.95) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.80), dp * 1.1);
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
				if (boss_shadow_active > 0.01 && v_world_pos.y < boss_world_pos.y + 0.20) {
					float tb = (v_world_pos.z - boss_world_pos.z) / max(l_ray.z, 0.05);
					if (tb > 0.0 && tb < 6.5) {
						vec3 hb = v_world_pos + to_sun * tb;
						float pen_b = 0.68 + tb * 0.11;
						float b_in = 1.0 - smoothstep(0.65, 1.55, length(vec2((hb.x - boss_world_pos.x) / pen_b, (hb.y - (boss_world_pos.y + 1.40)) / 1.55)));
						occ *= 1.0 - b_in * 0.72 * boss_shadow_active;
					}
				}
				float pl = dot(pc, vec3(0.299, 0.587, 0.114));
				// Preserve jewel lavender-gold stained glass hues cleanly!
				vec3 pj = pow(max(clamp(mix(vec3(pl), pc, 1.48), vec3(0.0), vec3(1.7)), vec3(0.0001)), vec3(0.88)) * smoothstep(0.025, 0.15, pl);
				float mk = smoothstep(0.30, 0.80, ao_raw);
				vec3 sr = mix(vec3(dot(alb, vec3(0.3, 0.59, 0.11))), alb, 0.64) * 2.15;
				float da = (1.0 - smoothstep(14.8, 21.0, v_world_pos.z)) * smoothstep(-13.8, -5.5, v_world_pos.z) / (1.0 + t * t * 0.00018);
				emis += pj * sr * (0.15 + 0.85 * mk) * ndl * occ * da * cloud * proj_strength * 0.44;
			}
		}

		// Restrained deep cool-slate spatial depth ONLY in outer aisles & far apse (Candidate C / Aerial ON)
		if (enable_aerial_fog) {
			float df = smoothstep(aerial_start_dist, aerial_end_dist, cam_d);
			float af = smoothstep(15.2, 32.0, abs(v_world_pos.x)) * smoothstep(20.0, -18.0, v_world_pos.z);
			float vh = smoothstep(22.0, 35.0, v_world_pos.y) * smoothstep(22.0, 52.0, cam_d);
			float fw = clamp(df * aerial_max + af * aisle_mist_strength + vh * 0.24, 0.0, 0.36);
			vec3 fc = mix(aerial_color_far, aerial_color_aisle, clamp(af * 1.1, 0.0, 1.0));
			ALBEDO = mix(ALBEDO, fc * 0.54, fw * 0.46);
			emis = mix(emis, fc * 0.22, fw * 0.28) + fc * fw * 0.05;
		}
		EMISSION = emis;
	}
}

void light() {
	if (!pure_albedo_mode) {
		float ndl = max(dot(NORMAL, LIGHT), 0.0);
		vec3 le = LIGHT_COLOR * ATTENUATION;
		if (hd2d_mode == 0) {
			// Candidate A: Standard neutral realistic Forward+ PBR (Lambert + stronger GGX surface sheen)
			DIFFUSE_LIGHT += ndl * le * (1.0 / PI);
			vec3 h = normalize(LIGHT + VIEW);
			float ndh = max(dot(NORMAL, h), 0.0);
			float sp = pow(ndh, mix(14.0, 56.0, 1.0 - ROUGHNESS));
			SPECULAR_LIGHT += sp * le * (specular_level * 1.45) * (1.0 - ROUGHNESS * 0.62) * 0.42;
		} else {
			// Candidates B & C: Signature Octopath Traveler II HD-2D Soft-Sculpted Painterly Light Response!
			// Gentle tonal grouping (NO harsh comic banding!) + cool-slate shadow / warm-ivory highlight shift + matte stone craft!
			float soft_step = mix(ndl, floor(ndl * 5.0 + 0.45) / 5.0, 0.24);
			float sculpted = smoothstep(0.0, 0.94, soft_step) * 0.92 + ndl * 0.08;
			vec3 hue_shift = mix(vec3(0.76, 0.84, 1.12), vec3(1.10, 1.04, 0.91), smoothstep(0.08, 0.68, sculpted));
			// Preserve handcrafted pixel-cluster depth in shaded stone planes!
			DIFFUSE_LIGHT += sculpted * le * hue_shift * (1.02 / PI);
			// Restrained grazing highlight ONLY on smooth worn treads/honed stone (kills plastic PBR glare!)
			vec3 h = normalize(LIGHT + VIEW);
			float ndh = max(dot(NORMAL, h), 0.0);
			float sp = pow(ndh, mix(14.0, 34.0, 1.0 - ROUGHNESS)) * smoothstep(0.08, 0.38, ndl);
			SPECULAR_LIGHT += sp * le * specular_level * (1.0 - ROUGHNESS * 0.84) * 0.16;
		}
	}
}
