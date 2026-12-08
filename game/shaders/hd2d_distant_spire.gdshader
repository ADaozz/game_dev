shader_type spatial;
// Cathedral HD-2D v3 — Atmospheric Distant 3D Flying Buttress & Gothic Spire Silhouette
// Seamlessly color-matched to exterior_sky_px.png twilight-dawn panorama (NO flat white glare!)
render_mode blend_mix, depth_draw_opaque, cull_back, unshaded;

uniform vec3 spire_color_base : source_color = vec3(0.39, 0.35, 0.46);
uniform vec3 spire_color_top : source_color = vec3(0.18, 0.20, 0.31);
uniform vec3 rim_dawn_color : source_color = vec3(0.68, 0.56, 0.58);
uniform vec3 sun_dir = vec3(-0.070, -0.520, 0.851);

varying vec3 v_world_pos;
varying vec3 v_world_nrm;

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	float h_f = smoothstep(1.0, 22.0, v_world_pos.y);
	float dist = length(v_world_pos - vec3(0.0, 8.0, 0.0));
	float df = smoothstep(34.0, 62.0, dist);
	vec3 col = mix(spire_color_base, spire_color_top, h_f * (1.0 - df * 0.40));
	// Soft rose-dawn architectural rim separating flying buttresses from far painted spires!
	float rim = max(dot(v_world_nrm, normalize(vec3(0.65, 0.45, 0.55))), 0.0);
	col = mix(col, rim_dawn_color, rim * 0.18 * (0.35 + 0.65 * h_f));
	ALBEDO = col;
}
