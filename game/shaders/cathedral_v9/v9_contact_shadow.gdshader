shader_type spatial;
// Soft radial contact shadow directly beneath the 128px Knight's boots on stone flagstones
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded;

uniform vec3 shadow_color : source_color = vec3(0.02, 0.02, 0.04);
uniform float max_alpha : hint_range(0.0, 1.0) = 0.58;

void fragment() {
	vec2 d = (UV - vec2(0.5)) * 2.0;
	float r = length(d * vec2(1.0, 1.45));
	float a = smoothstep(1.0, 0.18, r) * max_alpha;
	ALBEDO = shadow_color;
	ALPHA = a;
}
