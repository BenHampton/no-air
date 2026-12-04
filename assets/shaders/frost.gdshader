shader_type canvas_item;
// Frost creeping in from the screen edges. amount is 0 for a clear view and 1
// for a small clear patch in the middle.

uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 frost_color : source_color = vec3(0.8, 0.9, 1.0);
uniform float max_opacity : hint_range(0.0, 1.0) = 0.7;

uniform float grain_scale = 28.0;
// How far the noise pushes the frost line in and out.
uniform float raggedness = 0.3;
// Width of the fade from clear to fully frosted.
uniform float softness = 0.6;
// Distance from the centre to the frost line at amount 0 (beyond the corners)
// and at amount 1.
uniform float clear_radius_max = 1.6;
uniform float clear_radius_min = 0.75;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
		mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x),
		f.y
	);
}

void fragment() {
	// 0 at the centre, 1 at the middle of each edge, about 1.4 in the corners.
	float d = length(UV * 2.0 - 1.0);
	// Two scales of noise make the frost line ragged instead of a clean oval.
	float grain = noise(UV * grain_scale) * 0.65 + noise(UV * grain_scale * 3.7) * 0.35;
	d += (grain - 0.5) * raggedness;
	// The frost line starts beyond the corners and moves in as amount grows.
	float inner = mix(clear_radius_max, clear_radius_min, amount);
	COLOR = vec4(frost_color, smoothstep(inner, inner + softness, d) * max_opacity);
}
