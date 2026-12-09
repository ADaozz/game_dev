shader_type spatial;
// Cathedral HD-2D V9 — Pixel-Art Surface Shader (NEAREST_MIPMAP_ANISO)
// Supports all 4 mandatory Gate V9-S Rendering Modes cleanly without fullscreen crutches:
//   render_mode_id = 0 : Mode A (Pure Albedo — honest unlit base pixel art)
//   render_mode_id = 1 : Mode B (Neutral Lighting — pure diffuse/roughness under neutral light)
//   render_mode_id = 2 : Mode C (Artistic HD-2D Lighting — real 3D lantern/key lights, calibrated material)
//   render_mode_id = 3 : Mode D (Final Cathedral Atmosphere — subtle deep-apse haze only, clean combat plane)
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform int render_mode_id = 2;
uniform vec2 uv_scale = vec2(1.0, 1.0);
uniform vec2 uv_offset = vec2(0.0, 0.0);
uniform vec3 tint_color : source_color = vec3(1.0, 1.0, 1.0);
uniform float albedo_gain : hint_range(0.2, 2.0) = 1.0;
uniform float roughness_val : hint_range(0.05, 1.0) = 0.88;
uniform float metallic_val : hint_range(0.0, 1.0) = 0.0;
uniform float specular_val : hint_range(0.0, 1.0) = 0.25;
uniform float floor_grazing_gloss : hint_range(0.0, 0.5) = 0.0;
uniform vec3 aerial_fog_color : source_color = vec3(0.11, 0.13, 0.19);
uniform float aerial_fog_start = 30.0;
uniform float aerial_fog_end = 74.0;
uniform float aerial_fog_max : hint_range(0.0, 0.45) = 0.20;
uniform bool double_sided_cloth = false;

varying vec3 v_world_pos;

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = UV * uv_scale + uv_offset;
	vec3 raw_rgb = texture(albedo_tex, uv).rgb;
	vec3 alb = clamp(raw_rgb * tint_color * albedo_gain, vec3(0.0), vec3(1.0));

	if (double_sided_cloth && !FRONT_FACING) {
		NORMAL = -NORMAL;
	}

	if (render_mode_id == 0) {
		// Mode A: Pure Albedo (zero lighting, zero fog, zero specular)
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = alb;
	} else if (render_mode_id == 1) {
		// Mode B: Neutral Lighting (honest neutral PBR, no artistic gloss/haze boost)
		ALBEDO = alb;
		ROUGHNESS = clamp(roughness_val, 0.55, 0.96);
		METALLIC = metallic_val * 0.6;
		SPECULAR = 0.18;
		EMISSION = vec3(0.0);
	} else {
		// Mode C (Artistic HD-2D Lighting) & Mode D (Final Cathedral Atmosphere)
		float luma = dot(alb, vec3(0.299, 0.587, 0.114));
		// Subtle pixel-cluster roughness modulation so flagstones catch restrained lantern grazing sheen
		float r = clamp(roughness_val - floor_grazing_gloss * smoothstep(0.15, 0.45, luma), 0.22, 0.98);
		vec3 final_alb = alb;
		if (render_mode_id >= 3 && aerial_fog_max > 0.001) {
			float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
			float df = smoothstep(aerial_fog_start, aerial_fog_end, cam_d) * aerial_fog_max;
			final_alb = mix(final_alb, aerial_fog_color, df);
		}
		ALBEDO = final_alb;
		ROUGHNESS = r;
		METALLIC = metallic_val;
		SPECULAR = specular_val;
		EMISSION = vec3(0.0);
	}
}
