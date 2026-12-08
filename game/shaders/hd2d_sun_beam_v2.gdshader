shader_type spatial;
// Cathedral HD-2D v3 — Depth-Softened Atmospheric Tyndall Sunbeam, Window Air Scatter & Low Choir Mist
// FIXED the v2 double-alpha (a^2) bug: in blend_add Godot multiplies ALBEDO by ALPHA once automatically!
// Uses depth_texture soft-intersection feathering so fog & light beams NEVER show hard geometry cuts!
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform sampler2D depth_texture : hint_depth_texture, filter_linear_mipmap;
uniform vec3 beam_color : source_color = vec3(0.96, 0.82, 0.78);
uniform float intensity : hint_range(0.0, 0.8) = 0.09;
uniform float ray_variation : hint_range(0.0, 0.8) = 0.34;
uniform float soft_depth_m : hint_range(0.5, 12.0) = 4.5;
uniform float time_sec = 0.0;
uniform bool radial_mode = false; // true = soft elliptical atmospheric haze / window glow cloud!

void fragment() {
	float a = 0.0;
	if (radial_mode) {
		vec2 p = UV * 2.0 - 1.0;
		float r2 = dot(p, p);
		a = exp(-r2 * 2.65) * smoothstep(1.0, 0.55, sqrt(r2));
		float drift = 0.90 + 0.10 * sin(UV.x * 5.0 + time_sec * 0.22 + UV.y * 3.0);
		a *= drift;
	} else {
		float ux = abs(UV.x - 0.5) * 2.0;
		float edge_u = exp(-ux * ux * 3.4) * smoothstep(1.0, 0.62, ux);
		float fade_v = smoothstep(0.0, 0.18, UV.y) * pow(clamp(1.0 - UV.y, 0.0, 1.0), 1.38);
		float ribbon = 0.74
			+ 0.15 * sin(UV.x * 14.0 + time_sec * 0.16)
			+ 0.11 * cos(UV.x * 25.0 - time_sec * 0.11 + UV.y * 2.2);
		a = edge_u * fade_v * mix(1.0, ribbon, ray_variation);
	}

	// Grazing-angle fade prevents edge-on card popping during camera pan!
	float ndv = pow(abs(dot(NORMAL, VIEW)), 0.80);

	// Soft Z-depth fade against real 3D cathedral walls, piers & altar (ZERO hard intersection lines!)
	float raw_d = texture(depth_texture, SCREEN_UV).r;
	vec4 scene_v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw_d, 1.0);
	float scene_z = -scene_v.z / max(scene_v.w, 1e-5);
	float frag_z = -VERTEX.z;
	float depth_fade = clamp((scene_z - frag_z) / max(soft_depth_m, 0.1), 0.0, 1.0);
	depth_fade = depth_fade * depth_fade * (3.0 - 2.0 * depth_fade);

	float final_a = clamp(a * ndv * depth_fade * intensity, 0.0, 0.85);
	// Single-multiply! (blend_add blends src.rgb * src.a + dst.rgb)
	ALBEDO = beam_color;
	ALPHA = final_a;
}
