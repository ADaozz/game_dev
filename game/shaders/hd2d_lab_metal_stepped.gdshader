shader_type spatial;
// Pixel Material Lab — Stylized Quantized Antique Metal Specular (for stepped pixel gold vs smooth GGX test!)
render_mode blend_mix, depth_draw_opaque, cull_back;

uniform sampler2D albedo_tex : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D metallic_tex : filter_nearest_mipmap_anisotropic, repeat_enable;
uniform float uv_scale = 1.0;
uniform vec3 albedo_tint : source_color = vec3(1.00, 0.94, 0.82);
uniform float albedo_gain = 1.08;
uniform float normal_depth = 0.85;
uniform float spec_steps = 3.0;
uniform float spec_strength = 0.58;

void fragment() {
	vec2 suv = UV * uv_scale;
	ALBEDO = clamp(texture(albedo_tex, suv).rgb * albedo_tint * albedo_gain, vec3(0.0), vec3(1.0));
	NORMAL_MAP = texture(normal_tex, suv).rgb;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = clamp(texture(roughness_tex, suv).r, 0.35, 0.92);
	METALLIC = clamp(texture(metallic_tex, suv).r * 0.28, 0.12, 0.34);
}

void light() {
	float ndl = max(dot(NORMAL, LIGHT), 0.0);
	float diff_q = mix(ndl, floor(ndl * 4.0 + 0.50) / 4.0, 0.48);
	// Subtle warm gilded bounce floor so antique bronze stays readable gold, never charred dark brown!
	float wrap_l = max(dot(NORMAL, LIGHT) * 0.5 + 0.5, 0.0) * 0.18;
	DIFFUSE_LIGHT += ALBEDO * LIGHT_COLOR * ATTENUATION * (diff_q * 0.88 + wrap_l);

	vec3 h = normalize(LIGHT + VIEW);
	float ndh = max(dot(NORMAL, h), 0.0);
	float raw_s = pow(ndh, mix(24.0, 8.0, ROUGHNESS));
	// Crisp pixel-art antique brass specular bands (ZERO greasy continuous CG chrome smear!)
	float band = floor(clamp(raw_s * 1.45, 0.0, 0.999) * spec_steps) / spec_steps;
	vec3 brass_hi = mix(ALBEDO, vec3(1.0, 0.91, 0.66), 0.58);
	SPECULAR_LIGHT += brass_hi * LIGHT_COLOR * ATTENUATION * band * spec_strength * step(0.04, ndl);
}
