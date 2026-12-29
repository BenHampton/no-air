shader_type spatial;
// Lunar soil: dark grey mottled at the metre scale and grainy up close, with ripples and a
// scatter of small shallow pits as bump detail that catches a low sun. World space, so it needs
// no UVs and runs across the terrain, rocks and mounds without seams. The material supplies two
// tiling noise textures (NoiseTexture2D, so no image files), which get mipmaps and anisotropic
// filtering and so stay sharp at grazing angles. Rocks set pit_depth to 0.

#include "res://assets/shaders/noise.gdshaderinc"

uniform sampler2D mottle_noise : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D detail_noise : repeat_enable, filter_linear_mipmap_anisotropic;

uniform vec3 base_color : source_color = vec3(0.36, 0.355, 0.35);
uniform float mottle_strength : hint_range(0.0, 1.0) = 0.45;
uniform float grain_strength : hint_range(0.0, 1.0) = 0.15;
uniform float slope_lightening : hint_range(0.0, 0.5) = 0.08;

// Texture repeats per metre.
uniform float mottle_scale = 0.04;
uniform float ripple_scale = 0.6;
uniform float grain_scale = 11.0;
// Pit cells per metre.
uniform float pit_scale = 0.9;

// Bump heights in metres. pit_radius is the largest pit as a fraction of the spacing between
// pits; pit_density is the share of cells that have one.
uniform float ripple_depth = 0.006;
uniform float pit_depth = 0.015;
uniform float pit_radius : hint_range(0.05, 0.5) = 0.4;
uniform float pit_density : hint_range(0.0, 1.0) = 0.35;

varying vec3 world_position;
varying vec3 world_normal;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float triplanar(sampler2D tex, vec3 p, vec3 blend) {
	return texture(tex, p.yz).r * blend.x + texture(tex, p.xz).r * blend.y
		+ texture(tex, p.xy).r * blend.z;
}

// Height in metres of the bump detail at a ground position, as seen from above.
float height_at(vec2 p, float pit_fade) {
	float ripple = texture(detail_noise, p * ripple_scale).r;
	vec2 pit = nearest_cell_2d(p * pit_scale);
	float radius = pit_radius * mix(0.3, 1.0, fract(pit.y * 7.0));
	float pit_shape = (smoothstep(0.0, radius, pit.x) - 1.0) * step(1.0 - pit_density, pit.y);
	return ripple * ripple_depth + pit_shape * pit_depth * pit_fade;
}

void fragment() {
	vec3 p = world_position;
	vec3 n = normalize(world_normal);
	vec3 blend = pow(abs(n), vec3(4.0));
	blend /= blend.x + blend.y + blend.z;

	float mottle = triplanar(mottle_noise, p * mottle_scale, blend);
	float ripple = triplanar(detail_noise, p * ripple_scale, blend);
	float grain = triplanar(detail_noise, p * grain_scale, blend);
	vec3 color = base_color;
	color *= 1.0 + (mottle - 0.5) * mottle_strength * 2.0;
	color *= 1.0 + (ripple - 0.5) * grain_strength;
	color *= 1.0 + (grain - 0.5) * grain_strength * 1.5;
	// Steeper faces show fresher material.
	color *= 1.0 + (1.0 - clamp(n.y, 0.0, 1.0)) * slope_lightening * 2.0;
	ALBEDO = color;
	ROUGHNESS = 1.0;
	SPECULAR = 0.2;

	// The bump is cut from above, so it fades out on steep faces; pits also fade once they are
	// smaller than a pixel. The gradient is taken over a few centimetres.
	float footprint = length(fwidth(p));
	float pit_fade = octave_weight(footprint * pit_scale, 1.0);
	float step_size = 0.02;
	float h = height_at(p.xz, pit_fade);
	float dh_dx = (height_at(p.xz + vec2(step_size, 0.0), pit_fade) - h) / step_size;
	float dh_dz = (height_at(p.xz + vec2(0.0, step_size), pit_fade) - h) / step_size;
	vec3 bumped = normalize(n - vec3(dh_dx, 0.0, dh_dz) * blend.y);
	NORMAL = normalize((VIEW_MATRIX * vec4(bumped, 0.0)).xyz);
}
