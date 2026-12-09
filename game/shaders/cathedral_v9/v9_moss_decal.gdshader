shader_type spatial;
// Cathedral HD-2D Gate M1 — Velvety Pixel-Art Stone Moss Decal Shader
// Fixes all audited V6 shader defects:
//   1. ZERO dark-area self-emission in lit mode (V6 had EMISSION = alb * 0.04)
//   2. Matte organic non-metallic velvet response (ROUGHNESS = 0.95, METALLIC = 0.0, SPECULAR = 0.03)
//   3. Flush surface adherence (surface_offset_m = 0.008m vs V6's floating 0.025m)
//   4. Mipmap-safe crisp stepped alpha paired with RGB-dilated native RGBA textures
//   5. Clean Pure Albedo mode (for honest Albedo vs Final Lighting verification)
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D moss_rgba : source_color, filter_nearest_mipmap_anisotropic, repeat_disable;
uniform bool pure_albedo_mode = false;
uniform bool flip_x = false;
uniform vec3 moss_tint : source_color = vec3(1.0, 1.0, 1.0);
uniform float albedo_gain : hint_range(0.5, 1.5) = 0.96;
uniform float alpha_scissor : hint_range(0.15, 0.85) = 0.34;
uniform float surface_offset_m : hint_range(0.0, 0.04) = 0.008;
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color_far : source_color = vec3(0.16, 0.18, 0.24);
uniform float aerial_fog_strength : hint_range(0.0, 0.5) = 0.16;

varying vec3 v_world_pos;

void vertex() {
	VERTEX += NORMAL * surface_offset_m;
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 muv = UV;
	if (flip_x) {
		muv.x = 1.0 - muv.x;
	}
	vec4 c = texture(moss_rgba, muv);
	if (c.a < alpha_scissor) {
		discard;
	}
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	vec3 alb = clamp(c.rgb * moss_tint * albedo_gain, vec3(0.0), vec3(1.0));
	if (pure_albedo_mode) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = alb;
	} else {
		if (enable_aerial_fog) {
			float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
			float df = smoothstep(28.0, 72.0, cam_d) * aerial_fog_strength;
			alb = mix(alb, aerial_color_far, df);
		}
		ALBEDO = alb;
		ROUGHNESS = 0.95;
		METALLIC = 0.0;
		SPECULAR = 0.03;
		// CRITICAL M1 FIX: Strictly ZERO ambient self-emission so shadowed moss stays grounded!
		EMISSION = vec3(0.0);
	}
}
