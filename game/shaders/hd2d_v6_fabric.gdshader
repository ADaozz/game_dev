shader_type spatial;
// Cathedral HD-2D V6 — Deep Royal-Purple Liturgical Velvet & Gold-Thread Embroidery Shader
//   * Restrained wind sway + matte velvet + metallic gold bullion embroidery mask + pure_albedo_mode!
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D embroidery_mask_tex : filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_nearest_mipmap_anisotropic, repeat_enable;

uniform bool pure_albedo_mode = false;
uniform bool use_embroidery_mask = true;
uniform bool use_alpha_scissor = true;
uniform float alpha_scissor : hint_range(0.1, 0.9) = 0.42;
uniform float normal_depth : hint_range(0.0, 0.8) = 0.22;
uniform float sway_amp : hint_range(0.0, 0.20) = 0.0;
uniform float sway_speed : hint_range(0.0, 4.0) = 0.85;
uniform float sway_phase = 0.0;
uniform float time_sec = 0.0;
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color : source_color = vec3(0.20, 0.24, 0.34);

varying vec3 v_world_pos;

void vertex() {
	if (sway_amp > 0.0001) {
		float w = UV.y * UV.y;
		float t = time_sec * sway_speed + sway_phase;
		VERTEX.x += sin(t + VERTEX.y * 0.72) * sway_amp * w;
		VERTEX.z += cos(t * 0.76 + VERTEX.x * 1.05) * sway_amp * 0.58 * w;
	}
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 c = texture(albedo_tex, UV);
	if (use_alpha_scissor && c.a < alpha_scissor) {
		discard;
	}
	vec3 alb = c.rgb;
	if (pure_albedo_mode) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = alb;
	} else {
		vec3 nrm = texture(normal_tex, UV).rgb;
		float r_raw = texture(roughness_tex, UV).r;
		float ao_r = texture(ao_tex, UV).r;
		float emb = use_embroidery_mask ? texture(embroidery_mask_tex, UV).r : 0.0;

		float ndv = clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0);
		float velvet_sheen = pow(max(1.0 - ndv, 0.0001), 3.2) * (1.0 - emb) * 0.14;
		alb += vec3(0.24, 0.16, 0.34) * velvet_sheen;

		vec3 emis = alb * mix(0.04, 0.16, emb) * (0.45 + 0.55 * ao_r);
		if (enable_aerial_fog) {
			float d = length(CAMERA_POSITION_WORLD - v_world_pos);
			float df = smoothstep(26.0, 80.0, d) * 0.22;
			alb = mix(alb, aerial_color * 0.54, df * 0.44);
			emis += aerial_color * df * 0.05;
		}
		ALBEDO = clamp(alb, vec3(0.0), vec3(1.0));
		NORMAL_MAP = nrm;
		NORMAL_MAP_DEPTH = normal_depth;
		ROUGHNESS = mix(clamp(r_raw, 0.84, 0.98), 0.42, emb);
		METALLIC = mix(0.0, 0.82, emb);
		SPECULAR = mix(0.12, 0.48, emb);
		AO = mix(1.0, ao_r, 0.48);
		EMISSION = emis;
	}
}
