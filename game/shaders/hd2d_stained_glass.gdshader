shader_type spatial;
// Traditional Medieval Leaded Stained-Glass Shader (HD-2D Pixel Art, Godot 4.7 Forward+)
// Emphasizes hand-cut irregular colored glass tesserae joined by natural dark lead cames (铅条).
// NO modern industrial glass sheet look — every individual shard carries unique thickness,
// slight warm/cool hue drift, recessed lead-border bevel absorption & subtle antique specular glint!
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D glass_albedo : source_color, filter_nearest, repeat_disable;
uniform sampler2D glass_mosaic : filter_nearest, repeat_disable; // R=lead came, G=shard seed, B=bevel dist
uniform bool use_mosaic = true;
uniform float backlight_strength : hint_range(0.1, 3.0) = 1.65;
uniform vec3 sky_tint : source_color = vec3(1.06, 0.95, 0.99);
uniform float neutral_mode = 0.0;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 41.3);
	return fract(p.x * p.y);
}

void fragment() {
	vec2 uv = clamp(UV, vec2(0.001), vec2(0.999));
	vec4 tex = texture(glass_albedo, uv);
	if (tex.a < 0.45) {
		discard;
	}

	float lum = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
	float is_lead = 1.0 - smoothstep(0.055, 0.135, lum);
	float shard_seed = 0.5;
	float shard_bevel = 1.0;

	if (use_mosaic) {
		vec3 mos = texture(glass_mosaic, uv).rgb;
		is_lead = max(is_lead, smoothstep(0.32, 0.72, mos.r));
		shard_seed = mos.g;
		shard_bevel = mos.b;
	}

	// Independent hand-blown glass thickness & subtle warm/cool transmission shift per shard!
	float pane_trans = 0.84 + 0.30 * fract(shard_seed * 7.13);
	// Thicker darker pigment right where glass seats into dark hand-soldered lead cames (铅条内缘阴影)
	float came_edge_depth = mix(0.68, 1.08, pow(clamp(shard_bevel, 0.0, 1.0), 0.58));
	// Tiny crisp specular rim kiss on curved bevel edge of individual glass pieces
	float pane_bevel_glint = smoothstep(0.08, 0.28, shard_bevel) * (1.0 - smoothstep(0.28, 0.52, shard_bevel));
	// Fine antique hand-blown bubble grain locked to pixel grid
	float bubble = 0.93 + 0.14 * hash21(floor(uv * vec2(192.0, 360.0)));

	// Natural zenith-to-sill daylight transmission + subtle diagonal sun angle from upper-right!
	float sky_grad = mix(1.24, 0.74, clamp(uv.y, 0.0, 1.0));
	float sun_diag = 0.88 + 0.26 * smoothstep(0.0, 1.15, uv.x * 0.62 + (1.0 - uv.y) * 0.72);

	// Recessed thick Gothic stone embrasure jamb vignette AO
	float edge_x = min(uv.x, 1.0 - uv.x);
	float edge_y = min(uv.y, 1.0 - uv.y);
	float jamb_ao = (0.72 + 0.28 * smoothstep(0.0, 0.08, edge_x)) * (0.76 + 0.24 * smoothstep(0.0, 0.05, edge_y));

	vec3 jewel = pow(max(tex.rgb, vec3(0.0001)), vec3(1.03));
	float is_gold = clamp((tex.r - tex.b) * 1.5, 0.0, 1.0) * smoothstep(0.22, 0.58, lum);
	jewel *= mix(vec3(1.0), vec3(1.18, 1.05, 0.86), is_gold * (1.0 - neutral_mode));

	// Per-piece subtle chromatic variation (authentic medieval pot-metal glass craft!)
	float shift = (shard_seed - 0.5) * 0.16;
	jewel *= vec3(1.0 + shift, 1.0 + shift * 0.25, 1.0 - shift);

	vec3 tint = mix(sky_tint, vec3(1.0), neutral_mode);
	vec3 transmitted = jewel * tint * sky_grad * sun_diag * jamb_ao * pane_trans * came_edge_depth * bubble * backlight_strength;
	transmitted += jewel * pane_bevel_glint * 0.12 * backlight_strength;
	transmitted *= (1.0 - is_lead * 0.97); // opaque dark lead cames block daylight physically!
	// Soft filmic shoulder preserves every hand-cut shard & painted face without blowing out white!
	transmitted = transmitted / (vec3(1.0) + transmitted * 0.32);

	float fresnel = pow(1.0 - abs(dot(NORMAL, VIEW)), 3.0);
	// Dark dull pewter-lead cames vs glossy hand-blown cathedral glass!
	ALBEDO = mix(tex.rgb * 0.20 + vec3(0.06, 0.055, 0.08) * fresnel, vec3(0.025, 0.022, 0.032), is_lead);
	ROUGHNESS = mix(0.11 + fract(shard_seed * 4.3) * 0.12, 0.72, is_lead);
	METALLIC = mix(0.04, 0.58, is_lead);
	EMISSION = transmitted * mix(1.0, 0.48, neutral_mode);
}
