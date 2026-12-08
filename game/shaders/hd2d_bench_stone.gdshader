shader_type spatial;
// Cathedral HD-2D v4 (LOCKED SPEC) — Gothic Carved & Weathered Limestone PBR Shader
//   * Spec compliance: roughness [0.75, 0.95], metallic 0.0, normal [0.25, 0.50]
//   * Analytical fwidth sharp-bilinear UV filtering (textureGrad) softening organically with depth!
//   * Distance micro-contrast softening (keeps foreground tactile pixel art while far apse/vault breathe!)
//   * 5-plane luminous interior incense mist & aerial perspective (eliminates harsh/dry CG hardness!)
//   * Dual-penumbra optical stained-glass floor projection w/ altar & moving Hero occlusion + cloud drift.
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;

uniform float uv_scale = 1.0;
uniform vec2 tex_size = vec2(192.0, 192.0);
uniform float pixel_sharpness : hint_range(0.0, 1.0) = 0.86;
uniform vec3 albedo_tint : source_color = vec3(1.0);
uniform float albedo_gain : hint_range(0.3, 2.0) = 1.0;
uniform float normal_depth : hint_range(0.0, 1.2) = 0.38;   // locked spec [0.25, 0.50]
uniform float rough_min : hint_range(0.60, 0.98) = 0.75;    // locked spec [0.75, 0.95]
uniform float rough_max : hint_range(0.65, 0.99) = 0.95;
uniform float ao_strength : hint_range(0.0, 1.0) = 0.50;
uniform float macro_weather_amp : hint_range(0.0, 0.20) = 0.065;
uniform float vault_darken_start = 19.5;
uniform float vault_darken_strength = 0.0;
uniform float base_damp_strength = 0.0;
uniform float apse_backlight_dim = 0.0;
uniform float time_sec = 0.0;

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
uniform float hero_shadow_active : hint_range(0.0, 1.0) = 1.0;

// 5-plane luminous interior incense mist & aerial perspective (matching design/assets/03/01_scene.png!)
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color_far : source_color = vec3(0.32, 0.27, 0.44);
uniform vec3 aerial_color_mist : source_color = vec3(0.56, 0.45, 0.64);
uniform vec3 aerial_color_aisle : source_color = vec3(0.40, 0.36, 0.54);
uniform vec3 aerial_color_ground : source_color = vec3(0.48, 0.39, 0.56);
uniform float aerial_start_dist = 18.0;
uniform float aerial_end_dist = 70.0;
uniform float aerial_max = 0.66;
uniform float aisle_mist_strength = 0.56;
uniform float choir_mist_strength = 0.60;
uniform float ground_mist_strength = 0.24;
uniform float depth_soften_strength = 0.48;

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

vec2 sharp_uv(vec2 uv, vec2 sz, float sharp) {
	vec2 p = uv * sz;
	vec2 fw = max(fwidth(p), vec2(1e-4));
	vec2 snap = clamp((fract(p) - 0.5) / fw + 0.5, 0.0, 1.0);
	float fade = 1.0 - smoothstep(0.52, 1.28, max(fw.x, fw.y));
	return mix(p, floor(p) + snap, sharp * fade) / sz;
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
	float ep = mix(0.028, 0.082, sm);
	return c * smoothstep(-0.01, ep, uv.x) * smoothstep(1.01, 1.0 - ep, uv.x)
	         * smoothstep(-0.01, ep, uv.y) * smoothstep(1.01, 1.0 - ep, uv.y);
}
void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
	float depth_soft = enable_aerial_fog ? smoothstep(20.0, 58.0, cam_d) : 0.0;
	float height_soft = enable_aerial_fog ? smoothstep(16.0, 33.0, v_world_pos.y) : 0.0;
	float contrast_keep = 1.0 - clamp((depth_soft * 0.62 + height_soft * 0.44) * depth_soften_strength, 0.0, 0.56);

	vec2 buv = UV * uv_scale;
	vec2 dx = dFdx(buv); vec2 dy = dFdy(buv);
	vec2 suv = sharp_uv(buv, tex_size, pixel_sharpness * (0.36 + 0.64 * contrast_keep));

	vec3 alb = textureGrad(albedo_tex, suv, dx, dy).rgb;
	vec3 nrm = textureGrad(normal_tex, suv, dx, dy).rgb;
	float r_raw = textureGrad(roughness_tex, suv, dx, dy).r;
	float ao_raw = textureGrad(ao_tex, suv, dx, dy).r;

	// Gently compress harsh distant mortar/brick micro-contrast so far stone feels poetic & misty (not dry/hard!)
	if (enable_aerial_fog) {
		vec3 alb_soft = vec3(dot(alb, vec3(0.30, 0.58, 0.12))) * vec3(0.95, 0.92, 1.05);
		alb = mix(alb_soft, alb, 0.48 + 0.52 * contrast_keep);
		// Subtle dark crevice lift inside distant air haze so far mortar stops looking like black ink!
		float haze_lift = (1.0 - contrast_keep) * 0.095;
		alb = mix(alb, max(alb, vec3(0.18, 0.16, 0.26)), haze_lift * 2.2);
	}

	float m_val = 1.0;
	vec3 m_temp = vec3(1.0);
	if (macro_weather_amp > 0.001) {
		vec2 wp_q = floor((v_world_pos.xz + vec2(v_world_pos.y * 0.35)) * 1.5) * 0.667;
		float mn1 = vnoise(wp_q * 0.095);
		float mn2 = vnoise(wp_q * 0.24 + vec2(17.3, 9.1));
		float mn = mn1 * 0.62 + mn2 * 0.38;
		m_val = 1.0 + (mn - 0.5) * 2.0 * macro_weather_amp;
		m_temp = mix(vec3(0.96, 0.96, 1.04), vec3(1.04, 1.01, 0.96), mn1);
	}
	float floor_contact = 1.0 - base_damp_strength * (1.0 - smoothstep(0.0, 1.15, v_world_pos.y)) * (1.0 - abs(v_world_nrm.y) * 0.55);
	float pier_ao = 1.0 - 0.18 * exp(-pow((abs(v_world_pos.x) - 15.2) / 2.4, 2.0)) * smoothstep(1.2, 0.0, v_world_pos.y);
	float vault_fade = 1.0 - vault_darken_strength * smoothstep(vault_darken_start, vault_darken_start + 13.5, v_world_pos.y);
	float back_dim = 1.0 - apse_backlight_dim * smoothstep(-10.5, -14.1, v_world_pos.z) * (1.0 - smoothstep(14.0, 16.5, abs(v_world_pos.x)));

	ALBEDO = clamp(alb * albedo_tint * albedo_gain * m_val * m_temp * floor_contact * pier_ao * vault_fade * back_dim, vec3(0.0), vec3(1.0));
	NORMAL_MAP = nrm;
	NORMAL_MAP_DEPTH = normal_depth * (0.45 + 0.55 * contrast_keep);
	ROUGHNESS = clamp(r_raw, rough_min, rough_max);
	METALLIC = 0.0;
	SPECULAR = 0.17;
	AO = mix(1.0, ao_raw, ao_strength * (0.42 + 0.58 * contrast_keep));
	AO_LIGHT_AFFECT = 0.55;

	vec3 emis = vec3(0.0);

	// Soft luminous skylight wrap bleeding gently along inner splayed stone window embrasures!
	if (enable_aerial_fog && v_world_pos.z < -14.10 && v_world_pos.z > -16.25 && v_world_pos.y > 3.5 && v_world_pos.y < 22.2) {
		float near_glass = smoothstep(-14.10, -16.05, v_world_pos.z);
		float d_c = 1.0 - smoothstep(3.8, 5.4, abs(v_world_pos.x));
		float d_s = 1.0 - smoothstep(2.2, 3.8, abs(abs(v_world_pos.x) - 10.5));
		vec3 wrap_c = mix(vec3(0.52, 0.40, 0.72), vec3(0.84, 0.66, 0.50), smoothstep(9.0, 17.5, v_world_pos.y));
		emis += wrap_c * near_glass * max(d_c, d_s * step(v_world_pos.y, 15.2)) * 0.30 * (0.45 + 0.55 * ao_raw);
	}

	// Dual-penumbra micro-normal-refracted optical stained-glass floor projection
	if (receive_projection && proj_strength > 0.001) {
		vec3 l_ray = normalize(sun_dir);
		vec3 to_sun = -l_ray;
		float ndl = max(dot(v_world_nrm, to_sun), 0.0);
		if (ndl > 0.02 && v_world_pos.z > glass_plane_z + 0.8 && abs(v_world_pos.x) < 16.5) {
			float t = (v_world_pos.z - glass_plane_z) / max(l_ray.z, 0.05);
			vec3 hit = v_world_pos + to_sun * t;
			vec2 nt = (nrm.xy * 2.0 - 1.0) * 0.016;
			float sm = clamp(smoothstep(13.0, 40.0, t), 0.16, 0.72);
			float dp = mix(0.004, 0.014, sm);
			float cloud = 0.94 + 0.08 * sin(time_sec * 0.36 + v_world_pos.x * 0.16 - v_world_pos.z * 0.11);
			vec3 pc = sample_glass(proj_center_tex, proj_center_soft_tex, vec2((hit.x + 4.10) / 8.20, 1.0 - (hit.y - 3.80) / 17.80) + nt, sm, dp)
			        + sample_glass(proj_left_tex, proj_left_soft_tex, vec2((hit.x + 13.05) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.80), dp * 1.1)
			        + sample_glass(proj_right_tex, proj_right_soft_tex, vec2((hit.x - 7.95) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + nt, clamp(sm + 0.06, 0.0, 0.80), dp * 1.1);
			float occ = 1.0;
			if (v_world_pos.z > -2.10 && v_world_pos.y < 2.85) {
				float ta = (v_world_pos.z + 2.20) / max(l_ray.z, 0.05);
				if (ta > 0.0 && ta < t) {
					vec3 ha = v_world_pos + to_sun * ta;
					float sa = 0.85 + ta * 0.16;
					occ *= 1.0 - (1.0 - smoothstep(2.5, 2.5 + sa, abs(ha.x))) * (1.0 - smoothstep(2.3, 2.3 + sa * 0.8, ha.y)) * 0.62;
				}
			}
			// Soft grounded occlusion cast by the moving 2D Hero Warrior
			if (hero_shadow_active > 0.01 && v_world_pos.y < hero_world_pos.y + 0.15) {
				float th = (v_world_pos.z - hero_world_pos.z) / max(l_ray.z, 0.05);
				if (th > 0.0 && th < 4.8) {
					vec3 hh = v_world_pos + to_sun * th;
					float pen_h = 0.44 + th * 0.09;
					float h_in = 1.0 - smoothstep(0.50, 1.30, length(vec2((hh.x - hero_world_pos.x) / pen_h, (hh.y - (hero_world_pos.y + 0.90)) / 1.05)));
					occ *= 1.0 - h_in * 0.74 * hero_shadow_active;
				}
			}
			float pl = dot(pc, vec3(0.299, 0.587, 0.114));
			vec3 pj = pow(max(clamp(mix(vec3(pl), pc, 1.50), vec3(0.0), vec3(1.8)), vec3(0.0001)), vec3(0.88)) * smoothstep(0.02, 0.15, pl);
			float mk = smoothstep(0.35, 0.84, ao_raw);
			vec3 sr = mix(vec3(dot(alb, vec3(0.3, 0.59, 0.11))), alb, 0.56) * 2.40;
			float da = (1.0 - smoothstep(14.5, 20.5, v_world_pos.z)) * smoothstep(-13.8, -5.5, v_world_pos.z) / (1.0 + t * t * 0.00016);
			emis += pj * sr * (0.10 + 0.90 * mk) * ndl * occ * da * cloud * proj_strength * 0.54;
		}
	}

	// 5-PLANE LUMINOUS INTERIOR CATHEDRAL INCENSE MIST (dreamy Octopath Traveler II depth!)
	if (enable_aerial_fog) {
		float df = smoothstep(aerial_start_dist, aerial_end_dist, cam_d);
		float af = smoothstep(14.0, 31.0, abs(v_world_pos.x)) * smoothstep(22.0, -18.0, v_world_pos.z);
		// Luminous dusty-lavender incense mist pooling deeply near the floor, altar & candelabra (stays below upper glass!)
		float cl = (1.0 - smoothstep(0.0, 7.8, v_world_pos.y)) * smoothstep(2.5, -13.8, v_world_pos.z);
		// Gentle slowly drifting floor-hugging ground haze across the entire nave & side aisles
		float drift_n = 0.78 + 0.22 * vnoise(v_world_pos.xz * 0.09 + vec2(time_sec * 0.04, -time_sec * 0.025));
		float gm = (1.0 - smoothstep(0.0, 4.6, v_world_pos.y)) * smoothstep(14.0, 34.0, cam_d) * drift_n;
		// Soaring vault apex atmospheric veil
		float vh = smoothstep(19.0, 34.5, v_world_pos.y) * smoothstep(18.0, 48.0, cam_d);

		// Subtle warm sunlit rose-amber lift inside right-to-left diagonal clerestory sunbeam zone!
		float beam_zone = exp(-pow(((v_world_pos.x - 4.0) + (v_world_pos.y - 14.0) * 0.55) / 11.0, 2.0)) * smoothstep(14.0, -12.0, v_world_pos.z);

		vec3 fc = aerial_color_far;
		fc = mix(fc, aerial_color_aisle, clamp(af * 1.15, 0.0, 1.0));
		fc = mix(fc, aerial_color_mist, clamp(cl * 0.90, 0.0, 1.0));
		fc = mix(fc, aerial_color_ground, clamp(gm * 0.75, 0.0, 1.0));
		fc = mix(fc, vec3(0.62, 0.48, 0.56), clamp(beam_zone * 0.30, 0.0, 0.34));

		float fw = clamp(df * aerial_max + af * aisle_mist_strength + cl * choir_mist_strength + gm * ground_mist_strength + vh * 0.38, 0.0, 0.64);
		ALBEDO = mix(ALBEDO, fc * 0.52, fw * 0.60);
		emis = mix(emis, fc * 0.28, fw * 0.38) + fc * fw * 0.15;
	}
	EMISSION = emis;
}
