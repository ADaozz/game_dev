shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

// Physically inspired backlit Gothic stained glass shader:
// Behaves like real leaded cathedral glass illuminated by exterior overcast/amber sky,
// preserving crisp jewel pigments, lead cames, subtle glass surface grain, and zero overexposure.
// Supports Boss-HP progressive cracking, hit tremor, and physical shard shatter!

uniform sampler2D glass_albedo : source_color, filter_nearest, repeat_disable;
uniform sampler2D fracture_map : filter_nearest, repeat_disable;

uniform float backlight_strength : hint_range(0.2, 2.5) = 1.15;
uniform float damage_amount : hint_range(0.0, 1.05) = 0.0;
uniform float tremor_amount : hint_range(0.0, 1.0) = 0.0;
uniform float crack_glow : hint_range(0.0, 2.5) = 1.15;
uniform vec3 sky_tint : source_color = vec3(0.96, 0.95, 1.0);
uniform float time_sec = 0.0;

void fragment() {
	// Subtle seismic tremor when Boss takes a blow
	vec2 tremor = vec2(
		sin(time_sec * 64.0 + UV.y * 22.0),
		cos(time_sec * 52.0 + UV.x * 18.0)
	) * 0.0038 * tremor_amount;
	vec2 uv = clamp(UV + tremor, vec2(0.001), vec2(0.999));

	// glTF export_yup already maps UV.y=0 at top, UV.y=1 at bottom in Godot — sample directly!
	vec4 glass = texture(glass_albedo, uv);
	if (glass.a < 0.45) {
		discard;
	}

	vec3 frac = texture(fracture_map, uv).rgb;
	float cell_order = frac.r;
	float crack_dist = frac.g;
	float cell_seed = frac.b;

	// Physically shatter glass panes whose order threshold is below Boss damage ratio!
	if (damage_amount > 0.001 && cell_order < damage_amount) {
		discard;
	}

	// Distinguish opaque wrought-lead cames from translucent jewel glass panes
	float lum = dot(glass.rgb, vec3(0.299, 0.587, 0.114));
	float is_lead = 1.0 - smoothstep(0.06, 0.14, lum);

	// Hairline fracture network spreading ahead of broken edge
	float crack_zone = step(cell_order, damage_amount + 0.25) * step(0.01, damage_amount);
	float crack_line = (1.0 - smoothstep(0.015, 0.10, crack_dist)) * crack_zone;
	float edge_stress = (1.0 - smoothstep(0.0, 0.07, cell_order - damage_amount)) * step(0.01, damage_amount);

	// Realistic sky transmittance gradient:
	// uv.y = 0 at top arch apex (brightest zenith sky), uv.y = 1 at bottom sill (grounded shadow)
	float sky_grad = mix(1.16, 0.72, clamp(uv.y, 0.0, 1.0));
	// Deep recessed stone jamb vignetting along outer edges so glass feels seated inside thick stone!
	float edge_dist = min(uv.x, 1.0 - uv.x);
	float jamb_ao = smoothstep(0.0, 0.09, edge_dist) * 0.25 + 0.75;

	// Glass pigment thickness absorption: rich deep saturation, luminous amber/gold highs without clipping white!
	vec3 jewel = pow(max(glass.rgb, vec3(0.0001)), vec3(1.06));
	// Subtle per-pane cathedral glass refraction irregularity
	float pane_var = 0.94 + 0.12 * cell_seed;
	// Slight Fresnel reflection so glancing angles show real glass material sheen
	float fresnel = pow(1.0 - abs(dot(NORMAL, VIEW)), 3.0);

	vec3 transmitted = jewel * sky_tint * sky_grad * jamb_ao * pane_var * backlight_strength * (1.0 - is_lead * 0.96);

	// Soft-clip highlights gently so intricate painted faces, eyes, and halos NEVER blow out to flat white!
	transmitted = transmitted / (vec3(1.0) + transmitted * 0.32);

	// Refractive daylight glint along fracture cracks
	vec3 crack_col = mix(vec3(0.88, 0.90, 0.96), vec3(1.0, 0.90, 0.72), tremor_amount);
	transmitted = mix(transmitted, crack_col * (1.25 + tremor_amount * 0.85), crack_line * 0.82);
	transmitted += crack_col * edge_stress * 0.35 * crack_glow;

	// Surface receives interior candlelight & ambient reflection softly (real glass + dark lead cames!)
	ALBEDO = mix(glass.rgb * 0.22 + vec3(0.05, 0.05, 0.07) * fresnel, vec3(0.035, 0.032, 0.042), is_lead);
	ROUGHNESS = mix(0.14, 0.62, is_lead);
	METALLIC = mix(0.06, 0.72, is_lead);
	EMISSION = transmitted;
}
