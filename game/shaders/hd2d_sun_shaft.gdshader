shader_type spatial;
// Whisper-subtle diagonal volumetric sun-shaft veil behind stained glass (HD-2D restrained dust rays)
// Strictly additive & soft-faded at borders and grazing angles — NEVER a harsh opaque neon cone!
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform vec3 ray_color : source_color = vec3(0.95, 0.78, 0.98);
uniform vec3 warm_core : source_color = vec3(1.0, 0.86, 0.56);
uniform float intensity : hint_range(0.0, 0.35) = 0.075;
uniform float time_sec = 0.0;

void fragment() {
	// UV.y = 0 top (near window glass), UV.y = 1 bottom (fading smoothly before floor)
	float edge_x = sin(clamp(UV.x, 0.0, 1.0) * PI);
	edge_x = pow(max(edge_x, 0.0), 1.75);
	float fade_y = smoothstep(0.0, 0.16, UV.y) * (1.0 - smoothstep(0.48, 1.0, UV.y));

	// Subtle striated leaded-glass beam ribs drifting imperceptibly with airborne dust
	float ribs = 0.62 + 0.38 * sin(UV.x * 26.0 + 0.4) * cos(UV.x * 11.0 - 0.8);
	float dust = 0.84 + 0.16 * sin(UV.x * 19.0 + UV.y * 9.0 - time_sec * 0.35);

	// Grazing angle fade so rotated flat veil edge never reveals a sharp card seam
	float fres = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.85);

	// Warm golden amber core from the central Armillary Eye, cool violet-blue at outer flanking lancet panes
	float core_w = exp(-pow((UV.x - 0.5) / 0.24, 2.0));
	vec3 col = mix(ray_color, warm_core, core_w * 0.62);

	float alpha = edge_x * fade_y * ribs * dust * fres * intensity;
	ALBEDO = col * alpha;
	ALPHA = clamp(alpha, 0.0, 1.0);
}
