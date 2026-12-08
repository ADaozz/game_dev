shader_type spatial;
// Cathedral HD-2D V7 — Crisp HD-2D Combat Feedback VFX & Grounded Contact Shadow Shader
//   * vfx_mode = 0: Razor-sharp 4-point Golden Parry Starburst + Concentric Impact Ring (never obscures silhouettes!)
//   * vfx_mode = 1: Crisp Crimson-Amethyst Blood-Forge Rising Blade Energy Wisps
//   * vfx_mode = 2: Soft Grounded Character Contact Shadow Ellipse (multiply/alpha dark floor anchor!)
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded;

uniform int vfx_mode = 0;
uniform vec3 core_color : source_color = vec3(1.0, 0.98, 0.88);
uniform vec3 outer_color : source_color = vec3(1.0, 0.68, 0.18);
uniform float intensity : hint_range(0.0, 6.0) = 2.4;
uniform float progress : hint_range(0.0, 1.0) = 0.5;
uniform float time_sec = 0.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	if (vfx_mode == 2) {
		// Grounded contact shadow ellipse directly under Hero/Boss boots!
		float d = length(vec2(p.x * 0.95, p.y * 1.45));
		float a = (1.0 - smoothstep(0.18, 0.92, d)) * intensity;
		ALBEDO = vec3(0.03, 0.03, 0.06);
		ALPHA = clamp(a, 0.0, 0.68);
	} else if (vfx_mode == 0) {
		// Razor-sharp 4-point diamond starburst + crisp shockwave ring (Octopath / Sekiro HD-2D parry spark!)
		float r = length(p);
		// Primary horizontal & vertical sharp cross flares
		float cross_h = exp(-abs(p.y) * 20.0) * exp(-abs(p.x) * 2.3);
		float cross_v = exp(-abs(p.x) * 18.0) * exp(-abs(p.y) * 2.6);
		// Diagonal micro sparks (rotated 45 deg)
		vec2 d45 = vec2(p.x + p.y, p.x - p.y) * 0.7071;
		float diag = (exp(-abs(d45.y) * 24.0) * exp(-abs(d45.x) * 4.5) + exp(-abs(d45.x) * 24.0) * exp(-abs(d45.y) * 4.5)) * 0.65;
		// Tight expanding golden clash ring
		float ring_r = 0.24 + progress * 0.52;
		float ring = exp(-pow((r - ring_r) * 18.0, 2.0)) * (1.0 - progress * 0.45);
		// Crisp tight center hot core
		float core = exp(-r * r * 36.0);
		float mask = clamp(core * 1.35 + (cross_h + cross_v) * 0.95 + diag + ring * 0.85, 0.0, 1.0);
		// Subtle pixel-step crispness
		float alpha = smoothstep(0.06, 0.55, mask);
		vec3 col = mix(outer_color, core_color, clamp(core + (cross_h + cross_v) * 0.55, 0.0, 1.0)) * intensity;
		ALBEDO = col;
		ALPHA = alpha * (1.0 - smoothstep(0.75, 1.0, r));
	} else {
		// Crisp vertical Blood-Forge Crimson-Violet Blade Infusion Wisps (tight around Hero & greatsword!)
		vec2 q = floor(UV * 48.0) / 48.0;  // Crisp HD-2D pixel quantization!
		vec2 qp = q * 2.0 - 1.0;
		float blade_band = exp(-abs(qp.x - 0.10 * sin(qp.y * 5.0 - time_sec * 10.0)) * 7.5);
		float wisp_l = exp(-abs(qp.x + 0.34 - 0.08 * sin(qp.y * 7.0 - time_sec * 13.0)) * 14.0);
		float wisp_r = exp(-abs(qp.x - 0.34 + 0.08 * cos(qp.y * 6.5 - time_sec * 12.0)) * 14.0);
		float vert = smoothstep(-0.85, -0.15, qp.y) * (1.0 - smoothstep(0.25, 0.92, qp.y));
		float ring_b = exp(-pow((length(vec2(qp.x * 1.2, (qp.y + 0.48) * 3.0)) - 0.55) * 10.0, 2.0)) * 0.85;
		float energy = (blade_band * 0.90 + (wisp_l + wisp_r) * 0.72) * vert + ring_b;
		float alpha = smoothstep(0.16, 0.65, energy);
		vec3 col = mix(outer_color, core_color, clamp(blade_band * vert + ring_b * 0.6, 0.0, 1.0)) * intensity;
		ALBEDO = col;
		ALPHA = clamp(alpha, 0.0, 0.92);
	}
}
