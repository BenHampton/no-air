shader_type spatial;
// A painted hull that has crashed and sat on the moon, kept clean: each panel a touch different
// in tone, regolith dust up the lower hull and on top faces, and scorching toward the nose and
// the engines. Model space with +Y up and the nose toward -Z, as the ship exterior model is laid
// out, so the wear moves with the model. Debris pieces set scorch_strength to 0.

#include "res://assets/shaders/noise.gdshaderinc"

uniform vec3 paint_color : source_color = vec3(0.769, 0.757, 0.714);
uniform float paint_roughness : hint_range(0.0, 1.0) = 0.7;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform float panel_tint : hint_range(0.0, 0.3) = 0.06;
// Size of the cells that each get their own tint, in metres.
uniform float panel_size = 2.8;

uniform vec3 dust_color : source_color = vec3(0.36, 0.355, 0.35);
// Metres above the model's base that thrown-up dust reaches.
uniform float dust_height = 1.4;
uniform float dust_strength : hint_range(0.0, 1.0) = 0.8;
uniform float top_dust_strength : hint_range(0.0, 1.0) = 0.35;

uniform vec3 scorch_color : source_color = vec3(0.06, 0.055, 0.05);
uniform float scorch_strength : hint_range(0.0, 1.0) = 0.8;
// Model-space Z of the nose and the engine end, and how far scorching reaches from each.
uniform float nose_z = -6.0;
uniform float tail_z = 18.0;
uniform float scorch_reach = 6.0;

varying vec3 model_position;
varying vec3 model_normal;

void vertex() {
	model_position = VERTEX;
	model_normal = NORMAL;
}

void fragment() {
	vec3 p = model_position;
	vec3 n = normalize(model_normal);
	float footprint = length(fwidth(p));

	vec3 color = paint_color * (1.0 + (hash_13(floor(p / panel_size)) - 0.5) * panel_tint * 2.0);

	float mottle = fbm_3d(p * 0.3, 3, footprint * 0.3);
	float grain = fbm_3d(p * 4.0, 3, footprint * 4.0);
	float low = 1.0 - smoothstep(0.0, dust_height, p.y + (mottle - 0.5) * 0.8);
	float top = smoothstep(0.6, 0.95, n.y) * smoothstep(0.45, 0.7, mottle);
	float dust = max(low * dust_strength, top * top_dust_strength);

	float near_nose = 1.0 - smoothstep(0.0, scorch_reach, p.z - nose_z);
	float near_tail = smoothstep(tail_z - scorch_reach, tail_z, p.z);
	float scorch = clamp((near_nose + near_tail) * mix(0.4, 1.4, mottle), 0.0, 1.0);
	scorch *= scorch_strength;
	dust *= 1.0 - scorch;

	vec3 albedo = mix(color, dust_color * mix(0.9, 1.1, grain), dust);
	ALBEDO = mix(albedo, scorch_color * mix(0.7, 1.3, grain), scorch);
	METALLIC = metallic * (1.0 - max(dust, scorch));
	ROUGHNESS = mix(paint_roughness, 1.0, max(dust, scorch * 0.6));
}
