shader_type spatial;
// Cathedral HD-2D V6 — Independent Hand-Painted Multi-Scale Moss Colony Overlay Shader
//   * Uses verified AI pixel-art RGBA moss colonies (ZERO procedural green noise, ZERO baked stone tiling!)
//   * Sharp pixel-art stepped silhouette with clean alpha scissor & subtle moisture border shadow
//   * Receives real Forward+ directional, candle & skylight illumination; supports pure_albedo_mode!
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D moss_rgba : source_color, filter_nearest_mipmap_anisotropic, repeat_disable;
uniform bool pure_albedo_mode = false;
uniform bool flip_x = false;
uniform vec3 moss_tint : source_color = vec3(0.96, 0.98, 0.94);
uniform float albedo_gain : hint_range(0.5, 1.5) = 0.96;
uniform float alpha_scissor : hint_range(0.1, 0.9) = 0.42;
uniform float surface_offset_m : hint_range(0.0, 0.08) = 0.025;
uniform bool enable_aerial_fog = false;
uniform vec3 aerial_color_far : source_color = vec3(0.20, 0.24, 0.34);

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
		float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
		vec3 emis = alb * 0.04;
		if (enable_aerial_fog) {
			float df = smoothstep(26.0, 80.0, cam_d) * 0.20;
			alb = mix(alb, aerial_color_far * 0.56, df * 0.42);
			emis += aerial_color_far * df * 0.04;
		}
		ALBEDO = alb;
		ROUGHNESS = 0.90;
		METALLIC = 0.0;
		SPECULAR = 0.08;
		EMISSION = emis;
	}
}
