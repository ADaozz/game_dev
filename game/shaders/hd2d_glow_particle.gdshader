shader_type spatial;
// Soft Procedural Billboard Shader for Flickering Teardrop Candle Flames & Circular Bokeh Dust Motes
// ZERO harsh flat white rectangular quads!
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform int mode = 0; // 0 = teardrop candle flame + halo, 1 = soft circular bokeh dust mote
uniform vec3 core_color : source_color = vec3(1.0, 0.96, 0.80);
uniform vec3 halo_color : source_color = vec3(1.0, 0.62, 0.22);
uniform float intensity : hint_range(0.0, 6.0) = 2.4;
uniform float time_sec = 0.0;
uniform float phase = 0.0;

void vertex() {
	// Camera-facing cylindrical/spherical billboard
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(normalize(INV_VIEW_MATRIX[0].xyz) * length(MODEL_MATRIX[0].xyz), 0.0),
		vec4(normalize(INV_VIEW_MATRIX[1].xyz) * length(MODEL_MATRIX[1].xyz), 0.0),
		vec4(normalize(INV_VIEW_MATRIX[2].xyz) * length(MODEL_MATRIX[2].xyz), 0.0),
		MODEL_MATRIX[3]
	);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0; // (-1..+1), y=-1 top, y=+1 bottom on Godot QuadMesh
	if (mode == 0) {
		// Gentle horizontal teardrop flame tip sway
		float tip_w = clamp((0.6 - p.y) * 0.7, 0.0, 1.0);
		float sway = sin(time_sec * 10.5 + phase) * 0.11 * tip_w * tip_w;
		vec2 q = vec2(p.x - sway, p.y);
		// Taper width narrower toward upper tip (q.y -> -1)
		float taper = mix(0.28, 1.18, smoothstep(-0.75, 0.55, q.y));
		vec2 fd = vec2(q.x / max(taper * 0.36, 0.04), (q.y - 0.12) / 0.58);
		float d_flame = length(fd);
		float core = exp(-d_flame * d_flame * 4.2);
		float body = exp(-d_flame * d_flame * 1.45);
		// Warm circular candle halo around wick
		float d_halo = length(vec2(q.x, (q.y - 0.08) * 1.15));
		float halo = exp(-d_halo * d_halo * 4.8) * 0.48 * smoothstep(1.0, 0.42, d_halo);
		vec3 col = core_color * core * 1.45 + halo_color * (body * 0.72 + halo);
		float a = clamp((core + body * 0.55 + halo) * smoothstep(1.0, 0.72, max(abs(p.x), abs(p.y))), 0.0, 1.0);
		ALBEDO = col * intensity * a;
		ALPHA = a;
	} else {
		float d = length(p);
		float soft = exp(-d * d * 5.2) * smoothstep(1.0, 0.35, d);
		float twinkle = 0.68 + 0.32 * sin(time_sec * 2.2 + phase);
		vec3 col = mix(halo_color, core_color, smoothstep(0.65, 0.0, d));
		float a = soft * twinkle * intensity;
		ALBEDO = col * a;
		ALPHA = clamp(a, 0.0, 1.0);
	}
}
