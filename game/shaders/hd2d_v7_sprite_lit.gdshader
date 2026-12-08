shader_type spatial;
// Cathedral HD-2D V7 — Calibrated 2D Sprite-to-Environment Integration Shader
//   * Prevents silver/white sprite blowout under strong cathedral lights (preserves armor pixel shading & blade bevels!)
//   * Responds authentically to cool aisle shadows, warm golden candlelight pools & stained-glass shafts!
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal, filter_nearest, repeat_disable;
uniform sampler2D orm_tex : filter_nearest, repeat_disable;

uniform bool pure_albedo_mode = false;
uniform vec2 grid_size = vec2(1.0, 1.0);
uniform vec2 frame_coord = vec2(0.0, 0.0);
uniform bool flip_h = false;
uniform vec3 albedo_tint : source_color = vec3(0.84, 0.82, 0.86);
uniform float diffuse_scale : hint_range(0.2, 1.5) = 0.56;
uniform float normal_strength : hint_range(0.0, 2.0) = 1.35;
uniform float alpha_scissor : hint_range(0.1, 0.9) = 0.48;
uniform float cel_steps : hint_range(0.0, 8.0) = 4.0;
uniform float cel_blend : hint_range(0.0, 1.0) = 0.46;
uniform float shadow_lift : hint_range(0.0, 0.45) = 0.14;
uniform vec3 shadow_tint : source_color = vec3(0.20, 0.25, 0.38);
uniform float rim_strength : hint_range(0.0, 1.5) = 0.58;
uniform vec3 rim_color : source_color = vec3(0.70, 0.78, 0.96);
uniform vec3 stain_bounce : source_color = vec3(0.0);
uniform vec3 zone_ambient_tint : source_color = vec3(0.24, 0.28, 0.42);

void fragment() {
	vec2 fuv = UV;
	if (flip_h) {
		fuv.x = 1.0 - fuv.x;
	}
	vec2 uv = (frame_coord + fuv) / max(grid_size, vec2(1.0));
	vec4 col = texture(albedo_tex, uv);
	if (col.a < alpha_scissor) {
		discard;
	}
	if (pure_albedo_mode) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = col.rgb;
	} else {
		vec3 n_raw = texture(normal_tex, uv).rgb;
		if (flip_h) {
			n_raw.r = 1.0 - n_raw.r;
		}
		vec3 orm = texture(orm_tex, uv).rgb;
		float met = clamp(orm.r * 0.55, 0.0, 0.72);
		float rgh = clamp(mix(0.88, 0.38, orm.r * 0.75 + (1.0 - orm.g) * 0.25), 0.34, 0.94);

		float floor_prox = clamp(1.0 - (1.0 - UV.y) * 1.35, 0.0, 1.0);
		vec3 base_c = col.rgb * albedo_tint;
		float lum = dot(col.rgb, vec3(0.299, 0.587, 0.114));
		float is_ink = 1.0 - smoothstep(0.055, 0.125, lum);

		// Gently anchor pale armor highlights so normal shading & rim light read without clipping white!
		base_c = mix(base_c, pow(max(base_c, vec3(0.001)), vec3(1.16)), 0.55 * (1.0 - is_ink));

		ALBEDO = base_c;
		NORMAL_MAP = n_raw;
		NORMAL_MAP_DEPTH = normal_strength * (1.0 - is_ink * 0.75);
		ROUGHNESS = mix(rgh, 0.94, is_ink);
		METALLIC = mix(met, 0.0, is_ink);

		vec3 tn = normalize(n_raw * 2.0 - 1.0);
		float edge_graz = pow(clamp(1.0 - tn.z, 0.0, 1.0), 1.75) * (1.0 - is_ink * 0.85);
		float upper_bias = smoothstep(0.86, 0.14, UV.y);
		vec3 rim = rim_color * edge_graz * (0.42 + 0.58 * upper_bias) * rim_strength * 0.26;
		vec3 bounce = stain_bounce * base_c * floor_prox * 0.30 * (1.0 - is_ink);
		vec3 amb = base_c * mix(shadow_tint, zone_ambient_tint, 0.65) * shadow_lift * (1.0 - is_ink * 0.72);
		EMISSION = rim + bounce + amb;
	}
}

void light() {
	if (!pure_albedo_mode) {
		float ndl_raw = dot(NORMAL, LIGHT);
		float ndl_pos = max(ndl_raw, 0.0);
		float wrapped = clamp(ndl_raw * 0.60 + 0.34, 0.0, 1.0) * smoothstep(-0.32, 0.18, ndl_raw);
		float diff = mix(ndl_pos, wrapped, 0.34);
		if (cel_steps >= 2.0) {
			float q = floor(diff * cel_steps + 0.35) / cel_steps;
			diff = mix(diff, q, cel_blend);
		}
		// Soft painterly cool-shadow / warm-lit integration with cathedral atmosphere
		vec3 light_energy = LIGHT_COLOR * ATTENUATION;
		vec3 shade_shift = mix(vec3(0.84, 0.90, 1.08), vec3(1.03, 1.00, 0.94), smoothstep(0.10, 0.75, diff));
		DIFFUSE_LIGHT += diff * light_energy * shade_shift * (diffuse_scale / PI);
		vec3 h_vec = normalize(LIGHT + VIEW);
		float ndh = max(dot(NORMAL, h_vec), 0.0);
		float spec_pow = mix(10.0, 46.0, 1.0 - ROUGHNESS);
		float spec = pow(ndh, spec_pow) * smoothstep(0.05, 0.28, ndl_raw);
		float spec_q = step(0.35, spec) * spec * 0.60 + spec * 0.40;
		SPECULAR_LIGHT += spec_q * light_energy * mix(0.03, 0.38, METALLIC) * (1.0 - ROUGHNESS * 0.72);
	}
}
