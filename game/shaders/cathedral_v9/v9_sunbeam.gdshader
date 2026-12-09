shader_type spatial;
// Cathedral HD-2D V9 — Diagonal Golden Clerestory Volumetric Sunbeam Shaft Shader (Mode D ONLY)
// Restrained warm golden shafts streaming from upper-left clerestory windows,
// fading smoothly before reaching the active foreground combat silhouette!
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform vec3 beam_color : source_color = vec3(1.0, 0.84, 0.56);
uniform float intensity : hint_range(0.0, 1.0) = 0.16;

void fragment() {
	// Soft lateral bell curve across shaft width + gentle longitudinal taper top->bottom
	float across = sin(clamp(UV.x, 0.0, 1.0) * 3.14159265);
	across = pow(max(across, 0.0), 1.65);
	float along = smoothstep(0.0, 0.18, UV.y) * (1.0 - smoothstep(0.55, 1.0, UV.y));
	// Gentle Fresnel edge fade so planes never show hard card edges
	float ndv = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float fresnel = smoothstep(0.12, 0.58, ndv);
	float alpha = across * along * fresnel * intensity;
	ALBEDO = beam_color * alpha;
	ALPHA = alpha;
}
