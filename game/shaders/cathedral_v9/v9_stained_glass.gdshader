shader_type spatial;
// Cathedral HD-2D V9 — Pixel-Authored Leaded Stained Glass Shader
// Lead cames (dark pixels) stay strictly non-emissive while luminous jewel glass panes
// emit calibrated light in Modes C & D (never washes out into flat neon bloom!).
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D glass_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_disable;
uniform int render_mode_id = 2;
uniform float emission_strength : hint_range(0.0, 3.0) = 1.15;
uniform vec3 glass_tint : source_color = vec3(1.0, 1.0, 1.0);

void fragment() {
	vec3 raw = texture(glass_tex, UV).rgb * glass_tint;
	float luma = dot(raw, vec3(0.299, 0.587, 0.114));
	// Crisp dark lead came mask: pixels darker than luma 0.14 stay opaque iron lead!
	float pane_mask = smoothstep(0.11, 0.24, luma);

	if (render_mode_id == 0) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		METALLIC = 0.0;
		SPECULAR = 0.0;
		EMISSION = raw;
	} else if (render_mode_id == 1) {
		ALBEDO = raw;
		ROUGHNESS = 0.45;
		METALLIC = 0.0;
		SPECULAR = 0.25;
		EMISSION = raw * pane_mask * 0.35;
	} else {
		float em = emission_strength * (render_mode_id >= 3 ? 1.15 : 0.85);
		ALBEDO = raw * 0.45;
		ROUGHNESS = mix(0.85, 0.22, pane_mask);
		METALLIC = mix(0.35, 0.0, pane_mask);
		SPECULAR = 0.35;
		EMISSION = raw * pane_mask * em;
	}
}
