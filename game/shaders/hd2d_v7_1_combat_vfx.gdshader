shader_type spatial;
// Cathedral HD-2D V7.1 — Three Clearly Differentiated Combat Feedbacks & Dynamic Contact Shadow (P2)
//   * vfx_mode = 0 : NORMAL GUARD / BLOCK (Subdued cool iron deflection arc + muted steel sparks — clearly NOT Perfect Parry!)
//   * vfx_mode = 1 : PERFECT PARRY (Instantaneous razor-sharp 4-point golden-white collision starburst + tight impact ring!)
//   * vfx_mode = 2 : PARRY COMBAT FORGE (Weapon-anchored molten edge-tempering surge + rising anvil embers — NO generic magic circle!)
//   * vfx_mode = 3 : DYNAMIC CONTACT SHADOW (Grounded floor shadow ellipse shrinking & softening smoothly with jump altitude!)
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded;

uniform int vfx_mode = 1;
uniform vec3 core_color : source_color = vec3(1.0, 0.98, 0.88);
uniform vec3 outer_color : source_color = vec3(1.0, 0.72, 0.18);
uniform float intensity : hint_range(0.0, 6.0) = 2.4;
uniform float progress : hint_range(0.0, 1.0) = 0.4;
uniform float facing : hint_range(-1.0, 1.0) = 1.0;
uniform float time_sec = 0.0;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	p.x *= facing; // Orient directional combat arcs toward attacker!

	if (vfx_mode == 3) {
		// Dynamic Grounded Contact Shadow Ellipse
		float d = length(vec2(p.x * 0.92, p.y * 1.48));
		float a = (1.0 - smoothstep(0.16, 0.94, d)) * intensity;
		ALBEDO = vec3(0.025, 0.028, 0.055);
		ALPHA = clamp(a, 0.0, 0.72);
	} else if (vfx_mode == 0) {
		// MODE 0 — NORMAL GUARD / BLOCK: Subdued cool iron-slate deflection crescent + tiny dull recoil sparks!
		vec2 q = floor(UV * 40.0) / 40.0;
		vec2 qp = q * 2.0 - 1.0;
		qp.x *= facing;
		float r = length(qp - vec2(-0.22, 0.0));
		float arc_r = 0.42 + progress * 0.24;
		float arc = exp(-pow((r - arc_r) * 14.0, 2.0)) * smoothstep(-0.10, 0.28, qp.x) * (1.0 - smoothstep(0.55, 0.88, abs(qp.y)));
		// Small dull steel chips scattering backward
		float spk = step(0.93, hash21(floor(q * 20.0) + floor(progress * 6.0))) * smoothstep(0.75, 0.15, length(qp));
		float mask = clamp(arc * 0.85 + spk * 0.55, 0.0, 1.0) * (1.0 - progress * 0.65);
		vec3 col = mix(vec3(0.46, 0.56, 0.72), vec3(0.82, 0.88, 0.96), arc * 0.6) * intensity;
		ALBEDO = col;
		ALPHA = clamp(smoothstep(0.08, 0.52, mask) * 0.82, 0.0, 0.85);
	} else if (vfx_mode == 1) {
		// MODE 1 — PERFECT PARRY: Razor-sharp instantaneous 4-point golden-white collision diamond starburst + kinetic ring!
		float r = length(p);
		float cross_h = exp(-abs(p.y) * 24.0) * exp(-abs(p.x) * 2.1);
		float cross_v = exp(-abs(p.x) * 20.0) * exp(-abs(p.y) * 2.4);
		vec2 d45 = vec2(p.x + p.y, p.x - p.y) * 0.7071;
		float diag = (exp(-abs(d45.y) * 26.0) * exp(-abs(d45.x) * 4.2) + exp(-abs(d45.x) * 26.0) * exp(-abs(d45.y) * 4.2)) * 0.70;
		float ring_r = 0.20 + progress * 0.58;
		float ring = exp(-pow((r - ring_r) * 22.0, 2.0)) * (1.0 - progress * 0.50);
		float core = exp(-r * r * 42.0);
		float mask = clamp(core * 1.45 + (cross_h + cross_v) * 1.05 + diag + ring * 0.90, 0.0, 1.0) * (1.0 - smoothstep(0.76, 1.0, r));
		vec3 col = mix(outer_color, core_color, clamp(core + (cross_h + cross_v) * 0.60, 0.0, 1.0)) * intensity;
		ALBEDO = col;
		ALPHA = clamp(smoothstep(0.06, 0.52, mask), 0.0, 0.98);
	} else {
		// MODE 2 — PARRY COMBAT FORGE: Tight Weapon-Anchored Vertical-Raised Blade Molten Edge Surge + Anvil Embers!
		// Hugs Hero's raised parry greatsword blade cleanly so the quenched iron + glowing edge stays 100% readable!
		vec2 q = floor(UV * 64.0) / 64.0;
		vec2 qp = q * 2.0 - 1.0;
		qp.x *= facing;
		// Align closely to Hero's nearly-vertical raised parry blade (~78 deg)!
		float cs = 0.21, sn = 0.978;
		vec2 bp = vec2(qp.x * cs + qp.y * sn, -qp.x * sn + qp.y * cs); // bp.x = along blade length, bp.y = across blade width
		float along = smoothstep(-0.78, -0.30, bp.x) * (1.0 - smoothstep(0.46, 0.90, bp.x));
		// Thin crisp incandescent molten edge flare hugging the blade bevel (NEVER obscuring Hero or sword!)
		float blade_heat = exp(-abs(bp.y) * 26.0) * along * (1.0 - progress * 0.35);
		float lick = exp(-abs(bp.y - 0.06 * sin(bp.x * 13.0 - time_sec * 18.0)) * 16.0) * along * 0.52;
		// Fine crisp anvil-forging ember sparks rising off the tempered edge
		vec2 sp_grid = floor((qp + vec2(-progress * 0.28, -progress * 0.65)) * 28.0);
		float sp_rnd = hash21(sp_grid);
		float sparks = step(0.925, sp_rnd) * smoothstep(0.48, 0.05, abs(bp.y)) * smoothstep(-0.75, 0.78, bp.x);
		float guard_glint = exp(-length(qp - vec2(0.02, -0.28)) * 12.0) * (1.0 - progress * 0.75);
		float mask = clamp(blade_heat * 1.05 + lick * 0.58 + sparks * 0.95 + guard_glint * 0.75, 0.0, 1.0);
		vec3 col = mix(outer_color, core_color, clamp(blade_heat * 0.75 + guard_glint * 0.65 + sparks * 0.5, 0.0, 1.0)) * intensity;
		ALBEDO = col;
		ALPHA = clamp(smoothstep(0.12, 0.58, mask) * (1.0 - progress * 0.48), 0.0, 0.92);
	}
}
