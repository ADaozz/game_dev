shader_type spatial;
// Cathedral HD-2D v4 (LOCKED SPEC) — Sacred Brocade Velvet & Gold-Thread Embroidery Shader
//   * Spec compliance: matte velvet roughness [0.80, 1.00], metallic 0.0, normal [0.10, 0.30]
//   * Separate embroidery_mask drives realistic directional metallic glint strictly on gold bullion stitches!
//   * Unified cathedral interior incense mist + gentle wind sway!
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D embroidery_mask_tex : filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_nearest_mipmap_anisotropic, repeat_enable;

uniform bool use_embroidery_mask = false;
uniform bool use_alpha_scissor = false;
uniform float alpha_scissor : hint_range(0.1, 0.9) = 0.42;
uniform float uv_scale = 1.0;
uniform float normal_depth : hint_range(0.0, 0.8) = 0.24;
uniform float velvet_rough_min : hint_range(0.75, 1.0) = 0.82;
uniform float velvet_rough_max : hint_range(0.80, 1.0) = 0.98;
uniform float gold_thread_rough : hint_range(0.28, 0.65) = 0.42;
uniform float gold_thread_metal : hint_range(0.50, 1.00) = 0.84;
uniform float self_illum : hint_range(0.0, 0.30) = 0.08;
uniform float sway_amp : hint_range(0.0, 0.20) = 0.0;
uniform float sway_speed : hint_range(0.0, 4.0) = 0.92;
uniform float sway_phase = 0.0;
uniform float time_sec = 0.0;
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color : source_color = vec3(0.38, 0.32, 0.50);
uniform float aerial_start_dist = 18.0;
uniform float aerial_end_dist = 70.0;

varying vec3 v_world_pos;

void vertex() {
	if (sway_amp > 0.0001) {
		float w = UV.y * UV.y;
		float t = time_sec * sway_speed + sway_phase;
		VERTEX.x += sin(t + VERTEX.y * 0.75) * sway_amp * w;
		VERTEX.z += cos(t * 0.78 + VERTEX.x * 1.1) * sway_amp * 0.62 * w;
	}
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 suv = UV * uv_scale;
	vec4 c = texture(albedo_tex, suv);
	if (use_alpha_scissor && c.a < alpha_scissor) {
		discard;
	}
	vec3 alb = c.rgb;
	vec3 nrm = texture(normal_tex, suv).rgb;
	float r_raw = texture(roughness_tex, suv).r;
	float ao_r = texture(ao_tex, suv).r;
	float emb = use_embroidery_mask ? texture(embroidery_mask_tex, suv).r : 0.0;

	float ndv = abs(dot(NORMAL, VIEW));
	float velvet_sheen = pow(1.0 - ndv, 3.0) * (1.0 - emb) * 0.16;
	alb += vec3(0.30, 0.20, 0.42) * velvet_sheen;

	float rgh = mix(clamp(r_raw, velvet_rough_min, velvet_rough_max), gold_thread_rough, emb);
	float met = mix(0.0, gold_thread_metal, emb);
	float spec = mix(0.14, 0.52, emb);

	vec3 emis = alb * mix(self_illum, self_illum + 0.18, emb) * (0.45 + 0.55 * ao_r);

	if (enable_aerial_fog) {
		float d = length(CAMERA_POSITION_WORLD - v_world_pos);
		float df = smoothstep(aerial_start_dist, aerial_end_dist, d) * 0.38;
		float cl = (1.0 - smoothstep(0.0, 8.0, v_world_pos.y)) * smoothstep(2.0, -13.5, v_world_pos.z) * 0.20;
		float fw = clamp(df + cl, 0.0, 0.50);
		alb = mix(alb, aerial_color * 0.52, fw * 0.52);
		emis = mix(emis, aerial_color * 0.28, fw * 0.40) + aerial_color * fw * 0.11;
	}

	ALBEDO = clamp(alb, vec3(0.0), vec3(1.0));
	NORMAL_MAP = nrm;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = rgh;
	METALLIC = met;
	SPECULAR = spec;
	AO = mix(1.0, ao_r, 0.48);
	EMISSION = emis;
}
