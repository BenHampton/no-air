shader_type canvas_item;
// Darkness closing in from the screen edges as the suit runs out of air.
// amount is 0 for a clear view and 1 for a small dim patch in the middle.
// Goes on a full-screen ColorRect.

uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 vignette_color : source_color = vec3(0.0, 0.0, 0.0);
uniform float max_opacity : hint_range(0.0, 1.0) = 0.95;

// Width of the fade from clear to fully dark.
uniform float softness = 0.9;
// Distance from the centre to the dark line at amount 0 (beyond the corners)
// and at amount 1.
uniform float clear_radius_max = 1.6;
uniform float clear_radius_min = 0.15;

void fragment() {
	// 0 at the centre, 1 at the middle of each edge, about 1.4 in the corners.
	float d = length(UV * 2.0 - 1.0);
	// The dark line starts beyond the corners and moves in as amount grows.
	float inner = mix(clear_radius_max, clear_radius_min, amount);
	COLOR = vec4(vignette_color, smoothstep(inner, inner + softness, d) * max_opacity);
}
