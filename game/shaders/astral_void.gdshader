shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

// Deep starry cosmic void material for curved 3D Armillary Orb & Boss Phase II/III Eye-Orbs.
uniform vec3 deep_color : source_color = vec3(0.022, 0.010, 0.075);
uniform vec3 nebula_color : source_color = vec3(0.36, 0.15, 0.68);
uniform vec3 star_color : source_color = vec3(1.0, 0.89, 0.60);
uniform float intensity : hint_range(0.2, 3.0) = 1.22;

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.yzx + 33.33);
	return fract((p.x + p.y) * p.z);
}

void fragment() {
	vec3 v_dir = normalize(VIEW);
	vec3 n = normalize(NORMAL);
	float fresnel = pow(1.0 - max(0.0, dot(n, v_dir)), 2.3);

	// Quantized pixel-art cosmic star grid in view-refracted coordinates (curved spheres)
	vec3 dir = normalize(reflect(-v_dir, n));
	vec3 cell = floor(dir * 34.0 + vec3(TIME * 0.12, -TIME * 0.08, 0.0));
	float h = hash31(cell);
	float star = step(0.968, h) * (0.55 + 0.45 * sin(TIME * 3.8 + h * 62.8));

	float swirl = 0.5 + 0.5 * sin(dir.x * 9.0 + dir.y * 7.0 + TIME * 0.7) * cos(dir.z * 8.0 - TIME * 0.45);
	vec3 col = mix(deep_color, nebula_color, swirl * 0.48 + fresnel * 0.62);
	col += star_color * star * 1.25;

	ALBEDO = deep_color;
	ROUGHNESS = 0.14;
	METALLIC = 0.35;
	EMISSION = col * intensity;
}
