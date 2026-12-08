shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx;

// Gentle Gothic cathedral air draft swaying hanging tattered banners (pinned at top rod).
uniform sampler2D albedo_tex : source_color, filter_nearest;
uniform sampler2D normal_tex : filter_nearest;
uniform sampler2D rough_tex : filter_nearest;
uniform float sway_amp = 0.065;
uniform float sway_speed = 1.35;
uniform float phase_offset = 0.0;

void vertex() {
	// UV.y = 1 at top rod, 0 at tattered bottom hem
	float hang = clamp(1.0 - UV.y, 0.0, 1.0);
	float w = hang * hang;
	float t = TIME * sway_speed + phase_offset;
	VERTEX.z += (sin(t + VERTEX.y * 1.1) * 0.7 + cos(t * 1.7 + VERTEX.x * 2.5) * 0.3) * sway_amp * w;
	VERTEX.x += sin(t * 0.8 + VERTEX.y * 0.8) * sway_amp * 0.35 * w;
}

void fragment() {
	vec4 a = texture(albedo_tex, UV);
	if (a.a < 0.5) {
		discard;
	}
	ALBEDO = a.rgb;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = 0.8;
	ROUGHNESS = texture(rough_tex, UV).r;
	ALPHA = a.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
