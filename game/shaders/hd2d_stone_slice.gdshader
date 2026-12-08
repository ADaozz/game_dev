shader_type spatial;
// Unified HD-2D Pixel-Art Gothic Stone & Gilded Metal Shader (Godot 4.7 Forward+)
// Samples NEAREST-filtered world-metric PBR textures (1 UV = 2.0m) and adds pixel-grid-quantized
// macro weathering, crevice dampness, gentle moss patina, and optional wet floor stained-glass sheen!
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_nearest, repeat_enable;
uniform sampler2D rough_tex : filter_nearest, repeat_enable;
uniform sampler2D metal_tex : filter_nearest, repeat_enable;
uniform bool use_metal_tex = false;

uniform float pixel_density = 64.0; // matches active 32 / 64 / 128 px/m benchmark texture!
uniform float normal_depth : hint_range(0.0, 2.0) = 1.05;
uniform float macro_variation : hint_range(0.0, 0.45) = 0.22;
uniform float base_damp_height : hint_range(0.0, 3.0) = 1.15;
uniform float moss_strength : hint_range(0.0, 0.45) = 0.12;
uniform float roughness_bias : hint_range(-0.35, 0.35) = 0.0;
uniform float metal_value : hint_range(0.0, 1.0) = 0.0;
uniform vec3 tint_color : source_color = vec3(1.0, 1.0, 1.0);
uniform bool neutral_mode = false; // clean neutral white-stone light audit mode

// Optional subtle stained-glass caustic bounce strictly on damp sanctuary flagstones!
uniform bool enable_floor_caustic = false;
uniform sampler2D glass_caustic_tex : source_color, filter_linear, repeat_disable;
uniform float caustic_strength : hint_range(0.0, 2.5) = 0.0;
uniform vec2 caustic_center_xz = vec2(0.15, 0.45);
uniform vec2 caustic_size_xz = vec2(3.85, 5.20);
uniform float caustic_skew_x = 0.22;

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.yzx + 33.33);
	return fract((p.x + p.y) * p.z);
}

float vnoise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float n000 = hash31(i);
	float n100 = hash31(i + vec3(1, 0, 0));
	float n010 = hash31(i + vec3(0, 1, 0));
	float n110 = hash31(i + vec3(1, 1, 0));
	float n001 = hash31(i + vec3(0, 0, 1));
	float n101 = hash31(i + vec3(1, 0, 1));
	float n011 = hash31(i + vec3(0, 1, 1));
	float n111 = hash31(i + vec3(1, 1, 1));
	return mix(
		mix(mix(n000, n100, f.x), mix(n010, n110, f.x), f.y),
		mix(mix(n001, n101, f.x), mix(n011, n111, f.x), f.y),
		f.z
	);
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 alb = texture(albedo_tex, UV).rgb * tint_color;
	vec3 nrm = texture(normal_tex, UV).rgb;
	float rgh = texture(rough_tex, UV).r;
	float met = use_metal_tex ? texture(metal_tex, UV).r : metal_value;

	// Snap world-space macro weathering to EXACT architectural pixel grid (keeps pixels crisp!)
	vec3 qp = floor(v_world_pos * pixel_density) / max(pixel_density, 1.0);
	float m_a = vnoise3(qp * 0.34);
	float m_b = vnoise3(qp * 0.82 + vec3(5.7, 1.9, 8.3));
	float stain = floor((m_a * 0.65 + m_b * 0.35) * 6.0) / 6.0;

	if (!use_metal_tex) {
		// Subtle warm-limestone vs cool-slate mineral shift across meters (breaks up tile repeat!)
		vec3 cool = neutral_mode ? vec3(0.95, 0.96, 1.0) : vec3(0.88, 0.89, 1.01);
		vec3 warm = neutral_mode ? vec3(1.04, 1.02, 0.98) : vec3(1.08, 1.03, 0.94);
		alb *= mix(vec3(1.0), mix(cool, warm, stain), macro_variation * 1.45);
		alb *= mix(0.85, 1.13, stain);

		// Ground-contact baseboard dampness & desaturated sage cathedral lichen
		float damp_band = 1.0 - smoothstep(0.0, base_damp_height, max(0.0, v_world_pos.y));
		float damp_p = smoothstep(0.32, 0.72, m_b) * damp_band;
		alb *= mix(1.0, 0.78, damp_p);
		rgh = mix(rgh, max(0.28, rgh - 0.18), damp_p * 0.55);

		float up_f = smoothstep(0.55, 0.92, v_world_nrm.y);
		float moss_m = smoothstep(0.62, 0.84, m_b) * (damp_band * 0.55 + up_f * 0.35);
		alb = mix(alb, vec3(0.22, 0.27, 0.20), clamp(moss_m * moss_strength, 0.0, 0.30));

		// Subtle vaulted ceiling shadow gradient (keeps soaring arch tops solemn & deep)
		float vault_ao = smoothstep(6.8, 9.6, v_world_pos.y);
		alb *= mix(1.0, 0.72, vault_ao);
	}

	ALBEDO = alb;
	NORMAL_MAP = nrm;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = clamp(rgh + roughness_bias + (0.5 - stain) * 0.08, 0.16, 0.98);
	METALLIC = met;

	// Perspective-distorted, damp-stone-modulated stained glass floor transmission glaze
	// (strictly broken cleanly across dark recessed mortar seams & damp polish — matches 03/02_detail.png!)
	if (enable_floor_caustic && !neutral_mode && caustic_strength > 0.001 && v_world_nrm.y > 0.75) {
		float rel_z = (v_world_pos.z - (caustic_center_xz.y - caustic_size_xz.y * 0.5)) / caustic_size_xz.y;
		// Subtle outward perspective fan widening as light travels away from window sill (+Z)!
		float fan_w = caustic_size_xz.x * mix(0.78, 1.24, clamp(rel_z, 0.0, 1.0));
		float skew = (rel_z - 0.5) * caustic_skew_x * caustic_size_xz.x;
		float rel_x = (v_world_pos.x - (caustic_center_xz.x + skew)) / fan_w + 0.5;
		// Slight stone-normal distortion makes light bend subtly across weathered stone flag bevels!
		vec2 n_off = (nrm.xy - 0.5) * 0.022;
		vec2 cuv = vec2(rel_x, 1.0 - rel_z) + n_off; // bottom sill near window, golden eye stretched out front!
		if (cuv.x > 0.0 && cuv.x < 1.0 && cuv.y > 0.0 && cuv.y < 1.0) {
			// Progressive atmospheric edge diffusion: crisp near window sill, softer further across floor!
			float blur_r = mix(0.004, 0.020, clamp(rel_z, 0.0, 1.0));
			vec3 c0 = texture(glass_caustic_tex, cuv).rgb;
			vec3 c1 = texture(glass_caustic_tex, cuv + vec2(blur_r, 0.0)).rgb;
			vec3 c2 = texture(glass_caustic_tex, cuv - vec2(blur_r, 0.0)).rgb;
			vec3 c3 = texture(glass_caustic_tex, cuv + vec2(0.0, blur_r)).rgb;
			vec3 c4 = texture(glass_caustic_tex, cuv - vec2(0.0, blur_r)).rgb;
			vec3 c_glass = c0 * 0.40 + (c1 + c2 + c3 + c4) * 0.15;

			// Dark recessed mortar grooves interrupt the projection physically!
			float slab_mask = smoothstep(0.08, 0.24, dot(alb, vec3(0.3, 0.59, 0.11)));
			// Damp worn slab centers catch richer glossy jewel reflection!
			float wet_boost = mix(0.68, 1.38, 1.0 - clamp(ROUGHNESS, 0.2, 0.95));
			// Natural distance falloff & soft fade on rear step edge
			float dist_fade = smoothstep(0.0, 0.08, rel_z) * (1.0 - smoothstep(0.76, 1.0, rel_z));
			// Soft occlusion shadow directly under the Hero warrior's feet is handled by real shadows + subtle stone blend
			vec3 proj = c_glass * slab_mask * wet_boost * dist_fade * caustic_strength * (0.45 + 0.55 * alb * 2.4);
			// Soft highlight shoulder so floor projection NEVER blows out to flat neon white!
			proj = proj / (vec3(1.0) + proj * 0.55);
			EMISSION = proj;
		}
	}
}
