shader_type spatial;
// Cathedral HD-2D v3 — Octopath Traveler II Tier Pixel-Art PBR Shader
//   * Analytical fwidth sharp-bilinear UV filtering (textureGrad) -> crisp up close, ZERO shimmer in motion!
//   * True 4-plane depth-dependent contrast compression & aerial perspective (fg crisp -> mid sharp -> far misty -> vault hazy!)
//   * Grounded architectural contact AO anchoring colossal stones to floor, steps & jambs.
//   * Restrained painterly specular response (eliminates greasy mirror-CG plastic highlights on antique gold!).
//   * Dual-penumbra, micro-normal-refracted, chromatically dispersed optical stained-glass floor projection
//     strictly fused into ancient weathered stone albedo & recessed mortar crevices (NO LCD eyeball sticker!).
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D metallic_tex : filter_linear_mipmap_anisotropic, repeat_enable;

uniform vec2 tex_size = vec2(384.0, 384.0);
uniform float pixel_sharpness : hint_range(0.0, 1.0) = 0.84;
uniform vec3 albedo_tint : source_color = vec3(1.0, 1.0, 1.0);
uniform float albedo_gain : hint_range(0.2, 2.2) = 1.0;
uniform float normal_depth : hint_range(0.0, 2.5) = 1.05;
uniform float rough_min : hint_range(0.08, 1.0) = 0.58;
uniform float rough_max : hint_range(0.10, 1.0) = 0.96;
uniform bool use_metallic_map = false;
uniform float metallic_scale : hint_range(0.0, 1.0) = 0.0;
uniform float specular_cap : hint_range(0.0, 1.0) = 0.35; // restrained non-plastic sheen!
uniform float ao_strength : hint_range(0.0, 1.0) = 0.72;
uniform float macro_weather_amp : hint_range(0.0, 0.25) = 0.095;
uniform float vault_darken_start : hint_range(8.0, 40.0) = 19.5;
uniform float vault_darken_strength : hint_range(0.0, 0.88) = 0.56;
uniform float base_damp_strength : hint_range(0.0, 0.65) = 0.30;
uniform float apse_backlight_dim : hint_range(0.0, 0.65) = 0.0; // real backlit darkening on window wall!

// Colossal v3 unified optical stained-glass light projection (Godot Y-up world space!)
uniform bool receive_projection = false;
uniform float proj_strength : hint_range(0.0, 5.0) = 2.65;
uniform vec3 sun_dir = vec3(-0.070, -0.520, 0.851); // k=0.611 graceful elongated nave projection!
uniform float glass_plane_z = -16.08;
uniform sampler2D proj_left_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_left_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_center_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_center_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_right_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D proj_right_soft_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 hero_world_pos = vec3(-7.4, 0.0, 8.6);
uniform float hero_shadow_active : hint_range(0.0, 1.0) = 1.0;
uniform float time_sec = 0.0;

// True 4-plane depth-layered aerial perspective & contrast compression!
uniform bool enable_aerial_fog = true;
uniform vec3 aerial_color_far : source_color = vec3(0.24, 0.22, 0.34);
uniform vec3 aerial_color_mist : source_color = vec3(0.42, 0.35, 0.48);
uniform vec3 aerial_color_aisle : source_color = vec3(0.32, 0.31, 0.44);
uniform float aerial_start_dist : hint_range(8.0, 60.0) = 26.0;
uniform float aerial_end_dist : hint_range(25.0, 140.0) = 78.0;
uniform float aerial_max : hint_range(0.0, 0.88) = 0.56;
uniform float aisle_mist_strength : hint_range(0.0, 0.85) = 0.48;
uniform float choir_mist_strength : hint_range(0.0, 0.85) = 0.38;

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

vec2 sharp_pixel_uv(vec2 uv, vec2 sz, float sharp) {
	vec2 p = uv * sz;
	vec2 fw = max(fwidth(p), vec2(1e-4));
	vec2 fl = floor(p);
	vec2 fr = fract(p);
	vec2 snap = clamp((fr - 0.5) / fw + 0.5, 0.0, 1.0);
	float dist_fade = 1.0 - smoothstep(0.50, 1.28, max(fw.x, fw.y));
	return mix(p, fl + snap, sharp * dist_fade) / sz;
}

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
	           mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Dual-penumbra optical projection w/ subtle warm/cool chromatic prism spread & smooth edge taper!
vec3 sample_optical_glass(sampler2D t_near, sampler2D t_far, vec2 uv, float soft_mix, float disp) {
	if (uv.x < -0.06 || uv.x > 1.06 || uv.y < -0.06 || uv.y > 1.06) {
		return vec3(0.0);
	}
	vec2 uv_r = clamp(uv + vec2( disp, -disp * 0.6), 0.0, 1.0);
	vec2 uv_g = clamp(uv, 0.0, 1.0);
	vec2 uv_b = clamp(uv + vec2(-disp,  disp * 0.6), 0.0, 1.0);

	vec3 cn = vec3(texture(t_near, uv_r).r, texture(t_near, uv_g).g, texture(t_near, uv_b).b);
	vec3 cf = vec3(texture(t_far, uv_r).r,  texture(t_far, uv_g).g,  texture(t_far, uv_b).b);
	vec3 c = mix(cn, cf, soft_mix);

	float edge_pad = mix(0.025, 0.075, soft_mix);
	float mask = smoothstep(-0.01, edge_pad, uv.x) * smoothstep(1.01, 1.0 - edge_pad, uv.x)
	           * smoothstep(-0.01, edge_pad, uv.y) * smoothstep(1.01, 1.0 - edge_pad, uv.y);
	return c * mask;
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
	// Distance-based detail softening: foreground piers & midground altar razor crisp, far apse & high vault softer!
	float depth_soft = smoothstep(28.0, 68.0, cam_d);
	float height_soft = smoothstep(18.0, 34.0, v_world_pos.y);
	float contrast_keep = 1.0 - clamp(depth_soft * 0.42 + height_soft * 0.34, 0.0, 0.58);

	vec2 duv_dx = dFdx(UV);
	vec2 duv_dy = dFdy(UV);
	vec2 suv = sharp_pixel_uv(UV, tex_size, pixel_sharpness * (0.35 + 0.65 * contrast_keep));

	vec3 alb = textureGrad(albedo_tex, suv, duv_dx, duv_dy).rgb;
	vec3 nrm = textureGrad(normal_tex, suv, duv_dx, duv_dy).rgb;
	float r_raw = textureGrad(roughness_tex, suv, duv_dx, duv_dy).r;
	float ao_raw = textureGrad(ao_tex, suv, duv_dx, duv_dy).r;

	// Compress stone albedo micro-contrast gently in far distance & upper vault so silhouettes lead the eye!
	vec3 alb_avg = vec3(dot(alb, vec3(0.30, 0.58, 0.12))) * vec3(0.95, 0.94, 1.04);
	alb = mix(alb_avg, alb, 0.52 + 0.48 * contrast_keep);

	// Multi-scale organic weathering breaking ANY periodic repeat across 92m x 76m cathedral!
	vec2 wp_q = floor((v_world_pos.xz + vec2(v_world_pos.y * 0.38)) * 3.0) * 0.333;
	float mn1 = vnoise(wp_q * 0.095);
	float mn2 = vnoise(wp_q * 0.27 + vec2(17.3, 9.1));
	float mn3 = vnoise(vec2(v_world_pos.x * 0.22, v_world_pos.y * 0.065) + vec2(4.2, 11.7)); // subtle vertical rain patina!
	float m_val = 1.0 + ((mn1 * 0.48 + mn2 * 0.30 + mn3 * 0.22) - 0.5) * 2.0 * macro_weather_amp;
	vec3 m_temp = mix(vec3(0.95, 0.97, 1.05), vec3(1.05, 1.01, 0.95), mn1 * 0.7 + mn2 * 0.3);

	// Grounded architectural contact shadow AO (floor-wall junction, pier plinth bottoms, dais step bottoms!)
	float floor_contact = 1.0 - base_damp_strength * (1.0 - smoothstep(0.0, 1.15, v_world_pos.y)) * (1.0 - abs(v_world_nrm.y) * 0.55);
	// Soft ground AO puddle around the 5-step altar dais perimeter & pier lines (anchors architecture to stone!)
	float pier_line_ao = 1.0 - 0.26 * exp(-pow((abs(v_world_pos.x) - 15.2) / 2.2, 2.0)) * smoothstep(1.2, 0.0, v_world_pos.y);
	float aisle_dark = 1.0 - 0.22 * smoothstep(15.0, 26.0, abs(v_world_pos.x)) * smoothstep(2.5, 0.0, v_world_pos.y);
	// Deep soaring vault shadow recession (high ceiling arches dissolve solemnly overhead!)
	float vault_fade = 1.0 - vault_darken_strength * smoothstep(vault_darken_start, vault_darken_start + 13.5, v_world_pos.y);
	// Real optical backlighting dim on solid apse wall around bright stained-glass windows
	float back_dim = 1.0 - apse_backlight_dim * smoothstep(-10.5, -14.1, v_world_pos.z) * (1.0 - smoothstep(14.0, 16.5, abs(v_world_pos.x)));

	vec3 final_alb = alb * albedo_tint * albedo_gain * m_val * m_temp * floor_contact * pier_line_ao * aisle_dark * vault_fade * back_dim;
	ALBEDO = clamp(final_alb, vec3(0.0), vec3(1.0));
	NORMAL_MAP = nrm;
	NORMAL_MAP_DEPTH = normal_depth * (0.42 + 0.58 * contrast_keep);
	ROUGHNESS = clamp(mix(rough_min, rough_max, r_raw), 0.12, 0.98);
	SPECULAR = specular_cap;
	AO = mix(1.0, ao_raw, ao_strength * (0.45 + 0.55 * contrast_keep));
	AO_LIGHT_AFFECT = 0.65;

	if (use_metallic_map) {
		float m_raw = textureGrad(metallic_tex, suv, duv_dx, duv_dy).r;
		METALLIC = clamp(m_raw * metallic_scale, 0.0, 0.72);
	} else {
		METALLIC = metallic_scale;
	}

	vec3 emis = vec3(0.0);

	// Warm luminous skylight wrap bleeding gently along the inner splayed stone embrasures right next to the 3 glass lancets!
	if (v_world_pos.z < -14.22 && v_world_pos.z > -16.25 && v_world_pos.y > 3.5 && v_world_pos.y < 22.0) {
		float near_glass = smoothstep(-14.22, -16.05, v_world_pos.z);
		float d_c = 1.0 - smoothstep(3.8, 5.2, abs(v_world_pos.x));
		float d_s = 1.0 - smoothstep(2.2, 3.6, abs(abs(v_world_pos.x) - 10.5));
		vec3 wrap_c = mix(vec3(0.46, 0.36, 0.66), vec3(0.76, 0.60, 0.44), smoothstep(9.0, 17.5, v_world_pos.y));
		emis += wrap_c * near_glass * max(d_c, d_s * step(v_world_pos.y, 15.2)) * 0.24 * (0.4 + 0.6 * ao_raw);
	}

	// DUAL-PENUMBRA MICRO-NORMAL-REFRACTED OPTICAL STAINED-GLASS FLOOR PROJECTION!
	if (receive_projection && proj_strength > 0.001) {
		vec3 l_ray = normalize(sun_dir);
		vec3 to_sun = -l_ray;
		float ndl = max(dot(v_world_nrm, to_sun), 0.0);
		if (ndl > 0.02 && v_world_pos.z > glass_plane_z + 0.8 && abs(v_world_pos.x) < 16.5) {
			float t = (v_world_pos.z - glass_plane_z) / max(l_ray.z, 0.05);
			vec3 hit = v_world_pos + to_sun * t;

			// Per-slab ancient settled stone normal tilt micro-refraction (breaks sticker look immediately!)
			vec2 n_tilt = (nrm.xy * 2.0 - 1.0) * 0.022;
			// True optical diffusion: richly structured mosaic patches near dais, softly bloomed glow across plaza!
			float soft_mix = clamp(smoothstep(14.0, 42.0, t), 0.12, 0.66);
			float prism_disp = mix(0.004, 0.013, soft_mix);
			// Gentle living exterior cloud drift passing behind the ancient cathedral windows
			float cloud = 0.94 + 0.09 * sin(time_sec * 0.36 + v_world_pos.x * 0.16 - v_world_pos.z * 0.11);

			vec3 proj_c = vec3(0.0);
			// Center Lancet (X: -4.10..+4.10, Y: 3.80..21.60)
			vec2 uv_c = vec2((hit.x + 4.10) / 8.20, 1.0 - (hit.y - 3.80) / 17.80) + n_tilt;
			proj_c += sample_optical_glass(proj_center_tex, proj_center_soft_tex, uv_c, soft_mix, prism_disp);
			// Left Lancet (X: -13.05..-7.95, Y: 4.20..14.60)
			vec2 uv_l = vec2((hit.x + 13.05) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + n_tilt;
			proj_c += sample_optical_glass(proj_left_tex, proj_left_soft_tex, uv_l, clamp(soft_mix + 0.06, 0.0, 0.78), prism_disp * 1.1);
			// Right Lancet (X: +7.95..+13.05, Y: 4.20..14.60)
			vec2 uv_r = vec2((hit.x - 7.95) / 5.10, 1.0 - (hit.y - 4.20) / 10.40) + n_tilt;
			proj_c += sample_optical_glass(proj_right_tex, proj_right_soft_tex, uv_r, clamp(soft_mix + 0.06, 0.0, 0.78), prism_disp * 1.1);

			// Real soft 3D occlusion cast by the colossal stone altar (Z = -2.20 m, W = 6.2 m, top Y = 2.95 m)
			float occ = 1.0;
			if (v_world_pos.z > -2.10 && v_world_pos.y < 2.85) {
				float ta = (v_world_pos.z - (-2.20)) / max(l_ray.z, 0.05);
				if (ta > 0.0 && ta < t) {
					vec3 ha = v_world_pos + to_sun * ta;
					float soft_a = 0.85 + ta * 0.16;
					float ax_in = 1.0 - smoothstep(2.5, 2.5 + soft_a, abs(ha.x));
					float ay_in = 1.0 - smoothstep(2.3, 2.3 + soft_a * 0.8, ha.y);
					occ *= (1.0 - ax_in * ay_in * 0.62);
				}
			}
			// Soft occlusion under the moving 2D Hero Warrior
			if (hero_shadow_active > 0.01 && v_world_pos.y < hero_world_pos.y + 0.15) {
				float th = (v_world_pos.z - hero_world_pos.z) / max(l_ray.z, 0.05);
				if (th > 0.0 && th < 4.8) {
					vec3 hh = v_world_pos + to_sun * th;
					float pen_h = 0.44 + th * 0.09;
					float hx = (hh.x - hero_world_pos.x) / pen_h;
					float hy = (hh.y - (hero_world_pos.y + 0.90)) / 1.05;
					float h_in = 1.0 - smoothstep(0.52, 1.28, length(vec2(hx, hy)));
					occ *= (1.0 - h_in * 0.76 * hero_shadow_active);
				}
			}

			// Boost antique transmitted jewel vibrancy (amber-gold, amethyst-violet, dusty sapphire, rose-ruby)
			// while keeping physically grounded non-sticker stone & mortar absorption!
			float pl_c = dot(proj_c, vec3(0.299, 0.587, 0.114));
			vec3 proj_jewel = clamp(mix(vec3(pl_c), proj_c, 1.52), vec3(0.0), vec3(1.8));
			// Subtle optical leaded mosaic luminance shaping so rays & colored shards bloom gracefully on stone
			proj_jewel = pow(max(proj_jewel, vec3(0.0001)), vec3(0.88)) * smoothstep(0.02, 0.16, pl_c);

			float mortar_keep = smoothstep(0.42, 0.84, ao_raw);
			float slab_var = 0.74 + 0.52 * vnoise(wp_q * 0.36 + vec2(3.1, 7.7));
			float worn_satin = 0.80 + 0.48 * pow(clamp(1.0 - r_raw, 0.0, 1.0), 0.85);
			vec3 stone_reflect = mix(vec3(dot(alb, vec3(0.3, 0.59, 0.11))), alb, 0.58) * 2.45;
			float inv_d = 1.0 / (1.0 + t * t * 0.00016);
			float dist_att = (1.0 - smoothstep(14.5, 20.5, v_world_pos.z)) * smoothstep(-13.8, -5.5, v_world_pos.z) * inv_d;

			float fres = pow(1.0 - clamp(dot(v_world_nrm, normalize(CAMERA_POSITION_WORLD - v_world_pos)), 0.0, 1.0), 2.8);
			float satin_sheen = 1.0 + fres * 0.42 * (1.0 - r_raw);

			emis += proj_jewel * stone_reflect * (0.06 + 0.94 * mortar_keep) * slab_var * worn_satin * satin_sheen * ndl * occ * dist_att * cloud * proj_strength * 0.56;
		}
	}

	// TRUE 4-PLANE ATMOSPHERIC AERIAL PERSPECTIVE (Octopath II spatial depth!)
	//   * Plane 1 — Foreground piers & open combat plaza (< 26 m): 0% haze, maximum contrast!
	//   * Plane 2 — Midground altar & dais (30..38 m): crisp dark silhouette w/ luminous mist behind it!
	//   * Plane 3 — Deep 12m choir & apse wall (38..52 m): subtle low sanctuary dusk mist + softened contrast!
	//   * Plane 4 — Double open side aisles (|X| > 15 m) & 35.6m soaring vaults (Y > 20 m): dissolves gracefully into cool twilight haze!
	if (enable_aerial_fog) {
		float df = smoothstep(aerial_start_dist, aerial_end_dist, cam_d);
		// Deep double side-aisle atmospheric layering (mid arcade -> outer traceried wall!)
		float aisle_f = smoothstep(14.8, 32.0, abs(v_world_pos.x)) * smoothstep(18.0, -18.0, v_world_pos.z);
		// Luminous low choir dusk mist pooling inside the 12m gap behind the altar (Z = -2.5 .. -18m, Y = 0 .. 8.5m!)
		float choir_low = (1.0 - smoothstep(0.0, 9.2, v_world_pos.y)) * smoothstep(0.5, -13.5, v_world_pos.z);
		// Soft towering vault apex recession (upper ribs gracefully vanish into cool shadowy twilight!)
		float vault_haze = smoothstep(20.5, 34.8, v_world_pos.y) * smoothstep(18.0, 48.0, cam_d);

		vec3 fog_c = aerial_color_far;
		fog_c = mix(fog_c, aerial_color_aisle, clamp(aisle_f * 1.15, 0.0, 1.0));
		fog_c = mix(fog_c, aerial_color_mist, clamp(choir_low * 0.85, 0.0, 1.0));

		float fog_w = clamp(df * aerial_max + aisle_f * aisle_mist_strength + choir_low * choir_mist_strength + vault_haze * 0.42, 0.0, 0.78);
		ALBEDO = mix(ALBEDO, fog_c * 0.52, fog_w * 0.68);
		emis = mix(emis, fog_c * 0.28, fog_w * 0.48) + fog_c * fog_w * 0.16;
	}

	EMISSION = emis;
}
