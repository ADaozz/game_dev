shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

// Custom HD-2D Gothic Stone Shader:
// Combines crisp NEAREST pixel-art masonry PBR maps with world-space pixel-quantized
// macro weathering, height patina, damp floor grime, and subtle cool/warm stone drift
// to completely eliminate tile repetition while preserving strict 32px/m pixel-art craft!

uniform sampler2D albedo_tex : source_color, filter_nearest, repeat_enable;
uniform sampler2D normal_tex : filter_nearest, repeat_enable;
uniform sampler2D rough_tex : filter_nearest, repeat_enable;

uniform float uv_scale = 1.0;
uniform float normal_depth : hint_range(0.0, 2.0) = 0.92;
uniform float pixel_density = 32.0; // 32 pixels per world meter
uniform float macro_variation : hint_range(0.0, 0.45) = 0.20;
uniform float base_damp_height = 1.35;
uniform float moss_strength : hint_range(0.0, 0.5) = 0.14;
uniform float roughness_bias : hint_range(-0.3, 0.3) = 0.0;
uniform vec3 stone_tint : source_color = vec3(1.0, 0.98, 1.02);

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.yzx + 33.33);
	return fract((p.x + p.y) * p.z);
}

float value_noise_3d(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float n000 = hash31(i + vec3(0.0, 0.0, 0.0));
	float n100 = hash31(i + vec3(1.0, 0.0, 0.0));
	float n010 = hash31(i + vec3(0.0, 1.0, 0.0));
	float n110 = hash31(i + vec3(1.0, 1.0, 0.0));
	float n001 = hash31(i + vec3(0.0, 0.0, 1.0));
	float n101 = hash31(i + vec3(1.0, 0.0, 1.0));
	float n011 = hash31(i + vec3(0.0, 1.0, 1.0));
	float n111 = hash31(i + vec3(1.0, 1.0, 1.0));
	float nx00 = mix(n000, n100, f.x);
	float nx10 = mix(n010, n110, f.x);
	float nx01 = mix(n001, n101, f.x);
	float nx11 = mix(n011, n111, f.x);
	float nxy0 = mix(nx00, nx10, f.y);
	float nxy1 = mix(nx01, nx11, f.y);
	return mix(nxy0, nxy1, f.z);
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 alb = texture(albedo_tex, uv).rgb * stone_tint;
	vec3 nrm = texture(normal_tex, uv).rgb;
	float rgh = texture(rough_tex, uv).r;

	// Quantize world position to the exact 32px/m architectural pixel grid so macro weathering
	// NEVER creates blurry gradients across crisp pixel-art masonry!
	vec3 q_pos = floor(v_world_pos * pixel_density) / pixel_density;

	// Large-scale architectural limestone variation (breaks up any tile repetition cleanly!)
	float macro_a = value_noise_3d(q_pos * 0.24);
	float macro_b = value_noise_3d(q_pos * 0.62 + vec3(7.3, 2.1, 4.9));
	float stain = macro_a * 0.65 + macro_b * 0.35;
	// Subtle quantized tonal steps matching pixel art aesthetic
	float q_stain = floor(stain * 6.0) / 6.0;

	// Cool-violet shadow aging vs warm weathered limestone mineral patches
	vec3 cool_age = vec3(0.84, 0.82, 0.96);
	vec3 warm_mineral = vec3(1.08, 1.03, 0.94);
	vec3 tone_mod = mix(cool_age, warm_mineral, q_stain);
	alb *= mix(vec3(1.0), tone_mod, macro_variation * 1.45);
	alb *= mix(0.84, 1.12, q_stain);

	// Baseboard damp darkening & restrained cathedral moss patina near floor / crevices
	float damp_band = 1.0 - smoothstep(0.0, base_damp_height, max(0.0, v_world_pos.y));
	float damp_patch = smoothstep(0.35, 0.72, macro_b) * damp_band;
	alb *= mix(1.0, 0.78, damp_patch);
	rgh = mix(rgh, max(0.36, rgh - 0.16), damp_patch * 0.6);

	// Subtle desaturated sage lichen on upward-facing stone ledges & lower plinth seams
	float up_face = smoothstep(0.45, 0.88, v_world_nrm.y);
	float moss_mask = smoothstep(0.60, 0.80, macro_b) * (damp_band * 0.75 + up_face * 0.45);
	vec3 lichen_col = vec3(0.24, 0.29, 0.22);
	alb = mix(alb, lichen_col, clamp(moss_mask * moss_strength, 0.0, 0.38));

	// Gentle upper-vault atmospheric depth darkening (keeps soaring vaults solemn and grounded)
	float vault_ao = smoothstep(7.2, 12.6, v_world_pos.y);
	alb *= mix(1.0, 0.74, vault_ao);

	ALBEDO = alb;
	NORMAL_MAP = nrm;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = clamp(rgh + roughness_bias + (0.5 - q_stain) * 0.10, 0.26, 0.98);
	METALLIC = 0.0;
}
