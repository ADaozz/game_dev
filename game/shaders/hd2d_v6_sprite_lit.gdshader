shader_type spatial;
// Cathedral HD-2D V6 — 2D Pixel-Art Sprite Sheet Lit Shader (Supports both single-frame Hero & grid-sheet Boss!)
//   * Uses paired linear normal & ORM/material maps + cel-stepped Forward+ lighting + stained-glass floor bounce
//   * Supports pure_albedo_mode for 100% genuine Pure Albedo audit!
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal, filter_nearest, repeat_disable;
uniform sampler2D orm_tex : filter_nearest, repeat_disable;

uniform bool pure_albedo_mode = false;
uniform vec2 grid_size = vec2(1.0, 1.0);
uniform vec2 frame_coord = vec2(0.0, 0.0);
uniform bool flip_h = false;
uniform float normal_strength : hint_range(0.0, 2.0) = 1.25;
uniform float alpha_scissor : hint_range(0.1, 0.9) = 0.48;
uniform float cel_steps : hint_range(0.0, 8.0) = 4.0;
uniform float cel_blend : hint_range(0.0, 1.0) = 0.48;
uniform float shadow_lift : hint_range(0.0, 0.45) = 0.22;
uniform vec3 shadow_tint : source_color = vec3(0.24, 0.27, 0.36);
uniform float rim_strength : hint_range(0.0, 1.5) = 0.72;
uniform vec3 rim_color : source_color = vec3(0.76, 0.78, 0.92);
uniform vec3 stain_bounce : source_color = vec3(0.0);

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
		float met = clamp(orm.r * 0.70, 0.0, 0.82);
		float rgh = clamp(mix(0.86, 0.34, orm.r * 0.8 + (1.0 - orm.g) * 0.2), 0.28, 0.94);

		float floor_prox = clamp(1.0 - (1.0 - UV.y) * 1.35, 0.0, 1.0);
		vec3 base_c = col.rgb;
		float lum = dot(base_c, vec3(0.299, 0.587, 0.114));
		float is_ink = 1.0 - smoothstep(0.055, 0.115, lum);

		ALBEDO = base_c;
		NORMAL_MAP = n_raw;
		NORMAL_MAP_DEPTH = normal_strength * (1.0 - is_ink * 0.7);
		ROUGHNESS = mix(rgh, 0.92, is_ink);
		METALLIC = mix(met, 0.0, is_ink);

		vec3 tn = normalize(n_raw * 2.0 - 1.0);
		float edge_graz = pow(clamp(1.0 - tn.z, 0.0, 1.0), 1.65) * (1.0 - is_ink * 0.85);
		float upper_bias = smoothstep(0.85, 0.15, UV.y);
		vec3 rim = rim_color * edge_graz * (0.45 + 0.55 * upper_bias) * rim_strength * 0.24;
		vec3 bounce = stain_bounce * base_c * floor_prox * 0.28 * (1.0 - is_ink);
		EMISSION = rim + bounce + base_c * shadow_tint * shadow_lift * (1.0 - is_ink * 0.6);
	}
}

void light() {
	if (!pure_albedo_mode) {
		float ndl_raw = dot(NORMAL, LIGHT);
		float ndl_pos = max(ndl_raw, 0.0);
		float wrapped = clamp(ndl_raw * 0.65 + 0.35, 0.0, 1.0) * smoothstep(-0.35, 0.15, ndl_raw);
		float diff = mix(ndl_pos, wrapped, 0.38);
		if (cel_steps >= 2.0) {
			float q = floor(diff * cel_steps + 0.35) / cel_steps;
			diff = mix(diff, q, cel_blend);
		}
		vec3 light_energy = LIGHT_COLOR * ATTENUATION;
		DIFFUSE_LIGHT += diff * light_energy * (0.68 / PI);
		vec3 h_vec = normalize(LIGHT + VIEW);
		float ndh = max(dot(NORMAL, h_vec), 0.0);
		float spec_pow = mix(8.0, 44.0, 1.0 - ROUGHNESS);
		float spec = pow(ndh, spec_pow) * smoothstep(0.0, 0.25, ndl_raw);
		float spec_q = step(0.32, spec) * spec * 0.65 + spec * 0.35;
		SPECULAR_LIGHT += spec_q * light_energy * mix(0.04, 0.50, METALLIC) * (1.0 - ROUGHNESS * 0.65);
	}
}
