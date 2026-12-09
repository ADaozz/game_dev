shader_type spatial;
// Cathedral HD-2D V9.1 — Unified Medieval Limestone HD-2D Shader (Nearest Mipmap Anisotropic)
// Supports ALL 4 Mandatory Gate L1 Validation Modes:
//   render_mode_v91 == 0 : Mode A (Pure Albedo — unlit, zero post, zero macro lighting)
//   render_mode_v91 == 1 : Mode B (Neutral Lighting — neutral white geometry/material readability)
//   render_mode_v91 == 2 : Mode C (Material / PBR Lighting — full normal/roughness/AO + real stained-glass projection, NO fog/bloom)
//   render_mode_v91 == 3 : Mode D (Final Art Lighting — restrained atmospheric depth + cathedral chiaroscuro)
//
// Features:
//   * Crisp handcrafted pixel-art texture sampling (filter_nearest_mipmap_anisotropic)
//   * World-space macro stone variation to eliminate short-period floor/wall/pier repetition
//   * Authentic window-registered optical stained-glass pattern projection aligned to SUN_DIR & glass plane Z=-16.44m
//   * Boss-HP central stained-glass shatter linkage (shattered central glass shifts center projection to bright exterior daylight!)
//   * Strict matte stone specular cap (ZERO glossy ceramic/plastic floor glare!)
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;

uniform int render_mode_v91 = 3; // 0=A Pure Albedo, 1=B Neutral, 2=C PBR/Material, 3=D Final Art
uniform vec2 uv_scale = vec2(1.0, 1.0);
uniform vec3 albedo_tint : source_color = vec3(1.0);
uniform float albedo_gain : hint_range(0.4, 1.8) = 1.0;

uniform float normal_depth : hint_range(0.0, 1.0) = 0.28;
uniform float rough_min : hint_range(0.40, 0.98) = 0.74;
uniform float rough_max : hint_range(0.45, 0.99) = 0.94;
uniform float ao_strength : hint_range(0.0, 1.0) = 0.52;
uniform float specular_cap : hint_range(0.0, 0.25) = 0.085;
uniform float macro_weather_amp : hint_range(0.0, 0.14) = 0.042;
uniform float base_damp_strength : hint_range(0.0, 0.45) = 0.20;
uniform float vault_darken_start = 20.5;
uniform float vault_darken_strength = 0.22;
uniform float floor_center_polish : hint_range(0.0, 0.22) = 0.0; // Localized historical nave foot-wear polish!

// Window-registered optical stained-glass projection & Boss-HP glass shatter linkage
uniform bool receive_projection = false;
uniform float proj_strength = 0.0;
uniform float center_glass_shatter : hint_range(0.0, 1.0) = 0.0;
uniform vec3 sun_dir = vec3(-0.070, -0.520, 0.851);
uniform float glass_plane_z = -16.44;
uniform sampler2D proj_left_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_left_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_center_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_center_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_right_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_right_soft_tex : source_color, filter_linear_mipmap, repeat_disable;

// Knight grounded contact shadow in combat arena
uniform vec3 hero_world_pos = vec3(-1.4, 0.0, 8.4);
uniform float hero_shadow_active : hint_range(0.0, 1.0) = 1.0;

// Restrained Mode D spatial depth (strictly OFF in Modes A, B, C!)
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color_far : source_color = vec3(0.18, 0.22, 0.32);
uniform vec3 aerial_color_aisle : source_color = vec3(0.14, 0.18, 0.29);
uniform float time_sec = 0.0;

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

float h21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y);
}

vec3 sample_glass_proj(sampler2D t_sh, sampler2D t_sf, vec2 uv, float sm, float dp) {
	if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
		return vec3(0.0);
	}
	vec3 sh = texture(t_sh, uv).rgb;
	vec3 sf = texture(t_sf, uv).rgb;
	vec3 ch = vec3(texture(t_sf, uv + vec2(dp, 0.0)).r, sf.g, texture(t_sf, uv - vec2(dp, 0.0)).b);
	return mix(sh, mix(sf, ch, 0.24), sm);
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 buv = UV * uv_scale;
	vec3 alb = texture(albedo_tex, buv).rgb * albedo_tint * albedo_gain;

	if (render_mode_v91 == 0) {
		// MODE A: 100% Pure Unpolluted Albedo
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

		// Subtle low-frequency world-space limestone aging to eliminate tiling repetition without muddy patches
		vec2 wp = (abs(v_world_nrm.y) > 0.65) ? v_world_pos.xz : vec2(v_world_pos.x + v_world_pos.z * 0.55, v_world_pos.y);
		float n_macro = vnoise(wp * 0.095) * 0.65 + vnoise(wp * 0.27 + vec2(3.9, 1.7)) * 0.35;
		float n_var = (n_macro - 0.5) * 2.0;

		float mod_f = 1.0 + n_var * macro_weather_amp;
		if (render_mode_v91 >= 2) {
			// Authentic architectural moisture darkening near wall/pier base (0..1.35m) & quiet high vault darkening
			if (abs(v_world_nrm.y) < 0.60) {
				mod_f *= 1.0 - smoothstep(1.35, 0.0, v_world_pos.y) * base_damp_strength * (0.65 + 0.35 * n_macro);
			}
			mod_f *= 1.0 - smoothstep(vault_darken_start, 35.5, v_world_pos.y) * vault_darken_strength;
		}

		// Grounded contact shadow directly beneath Knight feet on combat floor
		float foot_occ = 1.0;
		if (hero_shadow_active > 0.01 && abs(v_world_nrm.y) > 0.70 && abs(v_world_pos.y - hero_world_pos.y) < 0.15) {
			float fd = length((v_world_pos.xz - hero_world_pos.xz) / vec2(0.62, 0.36));
			foot_occ = 1.0 - (1.0 - smoothstep(0.28, 1.10, fd)) * 0.56 * hero_shadow_active;
		}

		vec3 final_alb = alb * mod_f * foot_occ;
		ALBEDO = clamp(final_alb, vec3(0.0), vec3(1.0));
		NORMAL_MAP = nrm;
		NORMAL_MAP_DEPTH = (render_mode_v91 == 1) ? (normal_depth * 0.75) : (normal_depth * (1.0 - smoothstep(34.0, 78.0, cam_d) * 0.35));

		// Physically grounded historical foot-wear polish strictly along central nave walking lane
		float local_r = mix(rough_min, rough_max, clamp(r_raw + n_var * 0.025, 0.0, 1.0));
		if (floor_center_polish > 0.001 && abs(v_world_nrm.y) > 0.70) {
			float lane = (1.0 - smoothstep(2.5, 9.5, abs(v_world_pos.x))) * smoothstep(-3.0, 14.0, v_world_pos.z);
			local_r = max(0.46, local_r - lane * floor_center_polish * (0.65 + 0.35 * ao_raw));
		}
		ROUGHNESS = clamp(local_r, 0.44, 0.98);
		METALLIC = 0.0;
		SPECULAR = specular_cap;
		AO = mix(1.0, ao_raw, ao_strength);
		AO_LIGHT_AFFECT = 0.56;

		vec3 emis = vec3(0.0);

		// Mode C & D: Authentic window-registered optical stained-glass pattern projection & embrasure light wrap!
		if (render_mode_v91 >= 2) {
			// Localized stained-glass skylight bounce strictly inside 2.5m splayed window embrasures
			if (v_world_pos.z < -14.12 && v_world_pos.z > -16.65 && v_world_pos.y > 3.5 && v_world_pos.y < 22.0) {
				float near_glass = smoothstep(-14.12, -16.40, v_world_pos.z);
				float d_c = 1.0 - smoothstep(3.8, 5.5, abs(v_world_pos.x));
				float d_s = 1.0 - smoothstep(2.2, 3.9, abs(abs(v_world_pos.x) - 10.5));
				vec3 wrap_c = mix(vec3(0.50, 0.42, 0.84), vec3(0.92, 0.80, 0.56), smoothstep(10.0, 17.5, v_world_pos.y));
				wrap_c = mix(wrap_c, vec3(0.86, 0.90, 0.98), center_glass_shatter * d_c * 0.72);
				emis += wrap_c * near_glass * max(d_c, d_s * step(v_world_pos.y, 15.0)) * 0.22 * (0.45 + 0.55 * ao_raw);
			}

			if (receive_projection && proj_strength > 0.001) {
				vec3 l_ray = normalize(sun_dir);
				vec3 to_sun = -l_ray;
				float ndl = max(dot(v_world_nrm, to_sun), 0.0);
				if (ndl > 0.02 && v_world_pos.z > glass_plane_z + 0.8 && abs(v_world_pos.x) < 16.0) {
					float t = (v_world_pos.z - glass_plane_z) / max(l_ray.z, 0.05);
					vec3 hit = v_world_pos + to_sun * t;
					vec2 nt = (nrm.xy * 2.0 - 1.0) * 0.010;
					float sm = clamp(smoothstep(14.0, 42.0, t), 0.16, 0.68);
					float dp = mix(0.003, 0.010, sm);
					vec2 uv_c = vec2((hit.x + 4.10) / 8.20, 1.0 - (hit.y - 3.80) / 17.80) + nt;
					vec3 p_cent = sample_glass_proj(proj_center_tex, proj_center_soft_tex, uv_c, sm, dp);
					// When Boss central glass shatters, center stained projection transforms into bright crisp exterior daylight!
					if (center_glass_shatter > 0.01 && uv_c.x > 0.0 && uv_c.x < 1.0 && uv_c.y > 0.0 && uv_c.y < 1.0) {
						float arch_in = smoothstep(0.0, 0.10, uv_c.x) * smoothstep(1.0, 0.90, uv_c.x) * smoothstep(0.0, 0.18, uv_c.y) * smoothstep(1.0, 0.92, uv_c.y);
						float crack_r = length((uv_c - vec2(0.5, 0.48)) * vec2(1.15, 0.88));
						float open_hole = 1.0 - smoothstep(center_glass_shatter * 0.68 - 0.08, center_glass_shatter * 0.68 + 0.06, crack_r);
						vec3 raw_daylight = vec3(0.95, 0.96, 1.05) * 1.45 * arch_in;
						p_cent = mix(p_cent, raw_daylight, open_hole * center_glass_shatter);
					}
					vec3 pc = p_cent
					        + sample_glass_proj(proj_left_tex, proj_left_soft_tex, vec2((hit.x + 13.05) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.78), dp * 1.1)
					        + sample_glass_proj(proj_right_tex, proj_right_soft_tex, vec2((hit.x - 7.95) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.78), dp * 1.1);

					// Altar occlusion of stained-glass light
					float occ = 1.0;
					if (v_world_pos.z > -2.10 && v_world_pos.y < 2.95) {
						float ta = (v_world_pos.z + 2.20) / max(l_ray.z, 0.05);
						if (ta > 0.0 && ta < t) {
							vec3 ha = v_world_pos + to_sun * ta;
							float sa = 0.85 + ta * 0.16;
							occ *= 1.0 - (1.0 - smoothstep(2.6, 2.6 + sa, abs(ha.x))) * (1.0 - smoothstep(2.4, 2.4 + sa * 0.8, ha.y)) * 0.62;
						}
					}
					float pl = dot(pc, vec3(0.299, 0.587, 0.114));
					vec3 pj = pow(max(clamp(mix(vec3(pl), pc, 1.48), vec3(0.0), vec3(1.75)), vec3(0.0001)), vec3(0.86)) * smoothstep(0.020, 0.12, pl);
					float mk = smoothstep(0.30, 0.82, ao_raw);
					vec3 sr = mix(vec3(dot(alb, vec3(0.3, 0.59, 0.11))), alb, 0.55) * 2.15;
					float da = (1.0 - smoothstep(16.5, 22.8, v_world_pos.z)) * smoothstep(-13.8, -5.0, v_world_pos.z) / (1.0 + t * t * 0.00014);
					float mode_boost = (render_mode_v91 == 3) ? 0.84 : 0.62;
					emis += pj * sr * (0.20 + 0.80 * mk) * ndl * occ * da * proj_strength * mode_boost * foot_occ;
				}
			}
		}

		// Mode D ONLY: Very restrained atmospheric depth in outer side aisles & far vault (NEVER hides material flaws!)
		if (render_mode_v91 == 3 && enable_aerial_fog) {
			float df = smoothstep(26.0, 86.0, cam_d);
			float af = smoothstep(15.5, 32.0, abs(v_world_pos.x)) * smoothstep(20.0, -18.0, v_world_pos.z);
			float vh = smoothstep(23.0, 36.0, v_world_pos.y) * smoothstep(22.0, 52.0, cam_d);
			float fw = clamp(df * 0.16 + af * 0.16 + vh * 0.16, 0.0, 0.26);
			vec3 fc = mix(aerial_color_far, aerial_color_aisle, clamp(af * 1.1, 0.0, 1.0));
			ALBEDO = mix(ALBEDO, fc * 0.56, fw * 0.38);
			emis = mix(emis, fc * 0.20, fw * 0.22) + fc * fw * 0.032;
		}
		EMISSION = emis;
	}
}
