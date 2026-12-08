shader_type spatial;
// Cathedral V8 Gate E1.1 Art Lab — Pure Albedo Sampling Mode 2: filter_nearest_mipmap_anisotropic
// Strictly isolated from V7.1 formal materials. Zero lighting, zero fog, zero bloom, zero grading.
render_mode blend_mix, depth_draw_opaque, cull_back, unshaded;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform float uv_scale = 1.0;
uniform float v_min = 0.0;
uniform float v_max = 1.0;
uniform vec3 albedo_tint : source_color = vec3(1.0);
uniform float albedo_gain : hint_range(0.2, 2.0) = 1.0;

void fragment() {
	vec2 uv = UV * uv_scale;
	if (v_max < 0.999 || v_min > 0.001) {
		uv.y = mix(v_min, v_max, fract(uv.y));
	}
	vec3 col = texture(albedo_tex, uv).rgb * albedo_tint * albedo_gain;
	ALBEDO = clamp(col, vec3(0.0), vec3(1.0));
}
