shader_type sky;
// Airless sky: black, with procedural stars, a hard sun disc where the first
// DirectionalLight3D is, and one distant planet lit by that same sun.

uniform float star_density = 90.0;
uniform float star_fraction : hint_range(0.0, 1.0) = 0.3;
uniform float star_size : hint_range(0.01, 0.4) = 0.12;
uniform float star_brightness = 1.5;

uniform float sun_radius_degrees = 0.6;
uniform float sun_brightness = 12.0;

uniform vec3 planet_direction = vec3(-0.7, 0.5, 0.45);
uniform float planet_radius_degrees = 6.0;
uniform vec3 planet_color : source_color = vec3(0.3, 0.42, 0.6);
uniform float planet_brightness = 1.2;

float hash(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

// Splits space into cells and puts at most one star in each; the view
// direction cuts through the cells, so stars are spread evenly over the sky
// with no pinching at the poles.
vec3 stars(vec3 dir) {
	vec3 p = dir * star_density;
	vec3 cell = floor(p);
	float seed = hash(cell);
	if (seed > star_fraction) {
		return vec3(0.0);
	}
	vec3 offset = vec3(hash(cell + 17.0), hash(cell + 31.0), hash(cell + 59.0)) - 0.5;
	float d = length(fract(p) - 0.5 - offset * (1.0 - 2.0 * star_size));
	float glow = 1.0 - smoothstep(0.0, star_size, d);
	// Most stars are faint, a few are bright.
	float magnitude = mix(0.15, 1.0, pow(seed / max(star_fraction, 0.0001), 3.0));
	vec3 tint = mix(vec3(0.8, 0.87, 1.0), vec3(1.0, 0.93, 0.8), hash(cell + 7.0));
	return tint * glow * magnitude * star_brightness;
}

void sky() {
	vec3 color = stars(EYEDIR);

	// The planet is drawn as a disc but shaded as a sphere, so it shows a phase.
	vec3 planet_dir = normalize(planet_direction);
	float planet_radius = radians(planet_radius_degrees);
	float planet_angle = acos(clamp(dot(EYEDIR, planet_dir), -1.0, 1.0));
	if (planet_angle < planet_radius) {
		vec3 across = EYEDIR - planet_dir * dot(EYEDIR, planet_dir);
		float s = clamp(sin(planet_angle) / sin(planet_radius), 0.0, 1.0);
		vec3 normal = normalize(across / max(length(across), 0.00001) * s - planet_dir * sqrt(1.0 - s * s));
		float lit = LIGHT0_ENABLED ? max(dot(normal, LIGHT0_DIRECTION), 0.0) : 0.0;
		float mask = 1.0 - smoothstep(planet_radius * 0.97, planet_radius, planet_angle);
		color = mix(color, planet_color * lit * planet_brightness, mask);
	}

	if (LIGHT0_ENABLED) {
		float sun_angle = acos(clamp(dot(EYEDIR, LIGHT0_DIRECTION), -1.0, 1.0));
		// Nothing is drawn below the horizon, so the sun cannot show under the
		// edge of the terrain while it is down for the night.
		if (sun_angle < radians(sun_radius_degrees) && EYEDIR.y > 0.0) {
			color = vec3(sun_brightness);
		}
	}

	COLOR = color;
}
