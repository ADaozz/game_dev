shader_type spatial;
// Cathedral HD-2D — Pixel-Art Amethyst Starfield Crystal Orb (Mat_Celestial_Orb)
// Restores & upgrades the deep purple starry nebula inside the Astral Armillary Sphere
// inspired by design/assets/03/02_detail.png & astral_void.gdshader, quantized to match
// the native HD-2D pixel-art palette and texel density (ZERO sub-pixel sparkle noise).
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform bool raw_unlit = false;
uniform float pixel_grid : hint_range(12.0, 64.0) = 32.0;
uniform float nebula_intensity : hint_range(0.2, 2.4) = 0.88;
uniform float star_intensity : hint_range(0.0, 3.0) = 1.45;
uniform float rim_intensity : hint_range(0.0, 2.0) = 0.48;
uniform float time_sec = 0.0;

uniform vec3 col_void : source_color = vec3(0.024, 0.014, 0.062);      // #060310 abyssal midnight cosmos
uniform vec3 col_indigo : source_color = vec3(0.075, 0.042, 0.175);    // #130b2d deep cosmic indigo
uniform vec3 col_violet : source_color = vec3(0.180, 0.095, 0.355);    // #2e185a smoky royal violet
uniform vec3 col_amethyst : source_color = vec3(0.340, 0.178, 0.560);  // #572d8f rich amethyst nebula
uniform vec3 col_orchid : source_color = vec3(0.520, 0.310, 0.720);    // #854fb8 restrained luminous wisp
uniform vec3 col_star_gold : source_color = vec3(1.000, 0.882, 0.560); // #ffe18f warm astral gold
uniform vec3 col_star_lilac : source_color = vec3(0.860, 0.785, 0.990);// #dbc8fc delicate lilac star

varying vec3 v_obj_nrm;
varying vec3 v_world_nrm;
varying vec3 v_world_pos;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.57);
	return fract(p.x * p.y);
}

float vnoise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
		f.y
	);
}

float fbm2(vec2 p) {
	float v = 0.0;
	v += 0.56 * vnoise2(p);
	v += 0.29 * vnoise2(p * 2.03 + vec2(7.3, 13.1));
	v += 0.15 * vnoise2(p * 4.07 + vec2(19.7, 3.9));
	return v;
}

vec3 sample_palette(float t) {
	// Strict 5-stop discrete cosmic violet-amethyst pixel ramp (clean clusters!)
	float q = floor(clamp(t, 0.0, 0.999) * 5.0);
	if (q < 0.5) return col_void;
	if (q < 1.5) return col_indigo;
	if (q < 2.5) return col_violet;
	if (q < 3.5) return col_amethyst;
	return col_orchid;
}

void vertex() {
	v_obj_nrm = normalize(NORMAL);
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 wn = normalize(v_world_nrm);
	vec3 wv = normalize(CAMERA_POSITION_WORLD - v_world_pos);
	float ndv = clamp(dot(wn, wv), 0.0, 1.0);
	float fres = pow(1.0 - ndv, 2.15);

	// View-space spherical projection + gentle crystal refraction parallax (deep interior glass feel!)
	vec3 refr = normalize(refract(-wv, wn, 0.70));
	// Stable tangent projection facing camera & orb core so the galaxy sweeps cleanly across the globe
	vec2 p_base = wn.xy * 0.62 - refr.xy * 0.42;
	float drift = time_sec * 0.05;

	// Quantize to crisp pixel-art grid matching world 48 px/m!
	vec2 gp_far = floor((p_base * 1.15 + vec2(drift * 0.4, -drift * 0.15)) * pixel_grid) / pixel_grid;
	vec2 gp_near = floor((p_base * 1.60 + vec2(drift * 0.85, drift * 0.25)) * (pixel_grid * 0.88)) / (pixel_grid * 0.88);

	// Diagonal sweeping purple Milky-Way nebula band + deep dark abyssal dust pockets (~65% dark cosmos!)
	vec2 rot_p = vec2(gp_far.x * 0.78 - gp_far.y * 0.62, gp_far.x * 0.62 + gp_far.y * 0.78);
	float band = exp(-pow((rot_p.y + 0.18 * sin(rot_p.x * 4.4 + 0.7)) / 0.28, 2.0));
	float n1 = fbm2(rot_p * 3.4 + vec2(2.4, 5.1));
	float n2 = fbm2(gp_near * 4.2 + vec2(11.2, 8.7));
	float dust_rift = smoothstep(0.46, 0.72, vnoise2(rot_p * 5.0 + vec2(3.1, 1.7)));

	float neb_val = clamp(0.04 + band * 0.44 + (n1 - 0.48) * 0.52 + (n2 - 0.50) * 0.24 - dust_rift * 0.26, 0.0, 0.98);
	// Soft deep glass-core shading (solemn shadow base like REF 03/02, glowing purple nebula diagonal!)
	neb_val *= mix(0.68, 1.04, smoothstep(-0.65, 0.55, wn.y));
	vec3 neb_col = sample_palette(neb_val);

	// Delicate warm golden-orchid stardust tint strictly along the thin nebula heart
	float heart = smoothstep(0.74, 0.94, neb_val) * band;
	neb_col = mix(neb_col, mix(col_orchid, col_star_gold, 0.28), heart * 0.34);

	// Deep parallax pixel starfield — Layer A (fine sparse lilac stars concentrated softly near band)
	vec2 cell_a = floor((p_base * 1.40 + vec2(drift * 0.35, 0.0)) * pixel_grid);
	float ha = hash21(cell_a + vec2(13.0, 29.0));
	float star_a = step(0.974 - band * 0.012, ha) * (0.58 + 0.42 * sin(time_sec * 2.4 + ha * 62.8));

	// Layer B (curated brighter golden/ivory pixel hero stars — sacred constellation density, NO confetti!)
	vec2 uv_b = (p_base * 1.10 + vec2(drift * 0.65, -drift * 0.12)) * (pixel_grid * 0.82);
	vec2 cell_b = floor(uv_b);
	float hb = hash21(cell_b + vec2(71.0, 19.0));
	float star_b = step(0.985, hb) * (0.72 + 0.28 * sin(time_sec * 3.1 + hb * 41.0));
	float arm = 0.0;
	arm = max(arm, step(0.996, hash21(cell_b + vec2( 1.0,  0.0) + vec2(71.0, 19.0))));
	arm = max(arm, step(0.996, hash21(cell_b + vec2(-1.0,  0.0) + vec2(71.0, 19.0))));
	arm = max(arm, step(0.996, hash21(cell_b + vec2( 0.0,  1.0) + vec2(71.0, 19.0))));
	arm = max(arm, step(0.996, hash21(cell_b + vec2( 0.0, -1.0) + vec2(71.0, 19.0))));

	float star_mask = smoothstep(0.12, 0.38, ndv);
	vec3 stars = (col_star_lilac * star_a * 0.68 + col_star_gold * (star_b * 1.15 + arm * 0.42)) * star_mask;

	// Subtle stepped smoked-crystal Fresnel rim + delicate upper-left warm window-glint crescent
	vec2 q_nrm = floor(wn.xy * pixel_grid) / pixel_grid;
	float spec_dot = exp(-dot(q_nrm - vec2(-0.36, 0.46), q_nrm - vec2(-0.36, 0.46)) * 28.0);
	float spec_px = step(0.58, spec_dot) * 0.20;
	float rim_q = floor(clamp(fres * 1.10, 0.0, 0.999) * 4.0) / 4.0;
	// Subtle brighter lavender crown rim at top (catching center stained-glass daylight!)
	vec3 rim_col = mix(col_violet, col_orchid, 0.42 + 0.35 * max(0.0, wn.y)) * rim_q * rim_intensity;

	if (raw_unlit) {
		ALBEDO = vec3(0.0);
		ROUGHNESS = 1.0;
		SPECULAR = 0.0;
		EMISSION = clamp(neb_col + stars * 0.85, vec3(0.0), vec3(1.0));
	} else {
		vec3 final_emit = neb_col * nebula_intensity + stars * star_intensity + rim_col + col_star_lilac * spec_px;
		// Gentle shoulder preventing harsh white blowout under ACES + Bloom
		final_emit = final_emit / (vec3(1.0) + final_emit * 0.22);
		ALBEDO = col_void;
		ROUGHNESS = 0.26;
		METALLIC = 0.15;
		SPECULAR = 0.35;
		EMISSION = final_emit;
	}
}
