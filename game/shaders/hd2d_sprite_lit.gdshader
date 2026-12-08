shader_type spatial;
// Dead Cells / Octopath Traveler II Hybrid 2D Pixel-Art Sprite Shader for Godot 4.7 Forward+
// Works on AnimatedSprite3D / MeshInstance3D quad with pixel-exact paired LINEAR normal & ORM maps.
// Casts crisp opaque pixel-accurate real-time shadows onto the 3D cathedral floor!
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal, filter_nearest, repeat_disable;
uniform sampler2D orm_tex : filter_nearest, repeat_disable;

uniform bool flip_h = false;
uniform float normal_strength : hint_range(0.0, 2.0) = 1.25;
uniform float alpha_scissor : hint_range(0.1, 0.9) = 0.5;
uniform float cel_steps : hint_range(0.0, 8.0) = 4.0;      // subtle quantized pixel light steps (0 = smooth PBR)
uniform float cel_blend : hint_range(0.0, 1.0) = 0.55;     // balances crisp pixel bands w/ soft Octopath II bounce!
uniform float shadow_lift : hint_range(0.0, 0.45) = 0.14;  // prevents crushing dark armor/cloak into pure black
uniform vec3 shadow_tint : source_color = vec3(0.16, 0.16, 0.24);
uniform float rim_strength : hint_range(0.0, 1.5) = 0.48;  // gentle stained-glass backlight rim silhouette pop!
uniform vec3 rim_color : source_color = vec3(0.76, 0.68, 0.96);
uniform vec3 stain_bounce : source_color = vec3(0.0, 0.0, 0.0); // subtle colored floor bounce tint

varying vec3 v_world_nrm;

void vertex() {
	v_world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 uv = UV;
	if (flip_h) {
		uv.x = 1.0 - uv.x;
	}
	vec4 col = texture(albedo_tex, uv);
	if (col.a < alpha_scissor) {
		discard;
	}

	vec3 n_raw = texture(normal_tex, uv).rgb;
	if (flip_h) {
		n_raw.r = 1.0 - n_raw.r;
	}
	// OpenGL normal convention: R=+right, G=+up (flip Y if Godot quad tangent points down — adjust via shader check!)
	vec3 orm = texture(orm_tex, uv).rgb;
	float met = clamp(orm.r * 0.72, 0.0, 0.85);
	float rgh = clamp(mix(0.88, 0.34, orm.r * 0.8 + (1.0 - orm.g) * 0.2), 0.28, 0.95);

	// Subtle bottom-up colored bounce light from the stained-glass mosaic floor right under his boots!
	float floor_prox = clamp(1.0 - (1.0 - UV.y) * 1.35, 0.0, 1.0);
	vec3 base_c = col.rgb;
	// Preserve dark inked 1px outline pixels cleanly so they anchor silhouette against bright light shafts
	float lum = dot(base_c, vec3(0.299, 0.587, 0.114));
	float is_ink = 1.0 - smoothstep(0.055, 0.115, lum);

	ALBEDO = base_c;
	NORMAL_MAP = n_raw;
	NORMAL_MAP_DEPTH = normal_strength * (1.0 - is_ink * 0.7);
	ROUGHNESS = mix(rgh, 0.92, is_ink);
	METALLIC = mix(met, 0.0, is_ink);

	// Gentle pixel-rim backlight catch (derived from normal_tex grazing X/Y!)
	vec3 tn = normalize(n_raw * 2.0 - 1.0);
	float edge_graz = pow(clamp(1.0 - tn.z, 0.0, 1.0), 1.65) * (1.0 - is_ink * 0.85);
	float upper_bias = smoothstep(0.85, 0.15, UV.y); // stronger near shoulders/hair/pauldron!
	vec3 rim = rim_color * edge_graz * (0.45 + 0.55 * upper_bias) * rim_strength * 0.26;
	vec3 bounce = stain_bounce * base_c * floor_prox * 0.32 * (1.0 - is_ink);
	EMISSION = rim + bounce + base_c * shadow_tint * shadow_lift * (1.0 - is_ink * 0.6);
}

void light() {
	// Custom hybrid pixel-art light response: combines real Forward+ attenuation, colored
	// SpotLight3D stained-glass projector light & tangent-space normal map with restrained cel banding!
	float ndl_raw = dot(NORMAL, LIGHT);
	// Soft half-lambert wrap so side-facing 2D sprite pixels still catch dramatic 3D light cleanly
	float ndl_pos = max(ndl_raw, 0.0);
	float wrapped = clamp(ndl_raw * 0.65 + 0.35, 0.0, 1.0) * smoothstep(-0.35, 0.15, ndl_raw);
	float diff = mix(ndl_pos, wrapped, 0.38);

	if (cel_steps >= 2.0) {
		float q = floor(diff * cel_steps + 0.35) / cel_steps;
		diff = mix(diff, q, cel_blend);
	}

	vec3 light_energy = LIGHT_COLOR * ATTENUATION;
	DIFFUSE_LIGHT += diff * light_energy * (0.68 / PI);

	// Crisp subtle pixel-specular glint on rusted iron pauldron, antique gold cross & Broken Greatsword!
	vec3 h_vec = normalize(LIGHT + VIEW);
	float ndh = max(dot(NORMAL, h_vec), 0.0);
	float spec_pow = mix(8.0, 46.0, 1.0 - ROUGHNESS);
	float spec = pow(ndh, spec_pow) * smoothstep(0.0, 0.25, ndl_raw);
	float spec_q = step(0.32, spec) * spec * 0.65 + spec * 0.35;
	SPECULAR_LIGHT += spec_q * light_energy * mix(0.04, 0.55, METALLIC) * (1.0 - ROUGHNESS * 0.65);
}
