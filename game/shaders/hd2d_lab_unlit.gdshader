shader_type spatial;
// Pixel Material Lab — Pure Unshaded Native Albedo Audit Shader (ZERO lighting/fog/post pollution!)
render_mode blend_mix, depth_draw_opaque, cull_disabled, unshaded;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform float uv_scale = 1.0;
uniform bool use_alpha_scissor = false;
uniform float alpha_scissor : hint_range(0.05, 0.95) = 0.42;

void fragment() {
	vec4 c = texture(albedo_tex, UV * uv_scale);
	if (use_alpha_scissor && c.a < alpha_scissor) {
		discard;
	}
	ALBEDO = c.rgb;
}
