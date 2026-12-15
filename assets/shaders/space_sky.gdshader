shader_type sky;
// Airless sky: black, with procedural stars over faint clouds of coloured gas,
// a hard sun disc where the first DirectionalLight3D is, and four bodies lit
// by that same sun: a banded giant, a ringed planet, a small red moon and a
// dark moon that shows mostly as a glowing rim.

uniform float star_density = 90.0;
uniform float star_fraction : hint_range(0.0, 1.0) = 0.3;
uniform float star_size : hint_range(0.01, 0.4) = 0.12;
uniform float star_brightness = 1.5;

uniform float sun_radius_degrees = 0.6;
uniform float sun_brightness = 12.0;

uniform float nebula_brightness = 0.13;
uniform float nebula_scale = 2.2;
uniform vec3 nebula_violet : source_color = vec3(0.42, 0.1, 0.55);
uniform vec3 nebula_green : source_color = vec3(0.1, 0.5, 0.3);
uniform vec3 nebula_red : source_color = vec3(0.6, 0.06, 0.08);

// How bright a body's night side is, as a share of its lit side. Above zero
// the unlit part still hides the stars behind it and reads as a dark disc.
uniform float night_side : hint_range(0.0, 0.2) = 0.02;

uniform vec3 giant_direction = vec3(-0.7, 0.5, 0.45);
uniform float giant_radius_degrees = 11.0;
uniform vec3 giant_color : source_color = vec3(0.32, 0.24, 0.5);
uniform vec3 giant_band_color : source_color = vec3(0.16, 0.42, 0.4);
uniform float giant_bands = 9.0;
uniform vec3 giant_rim_color : source_color = vec3(0.45, 0.3, 0.9);

uniform vec3 ringed_direction = vec3(0.25, 0.7, 0.6);
uniform float ringed_radius_degrees = 3.2;
uniform vec3 ringed_color : source_color = vec3(0.62, 0.66, 0.3);
uniform vec3 ringed_band_color : source_color = vec3(0.42, 0.5, 0.24);
uniform vec3 ring_color : source_color = vec3(0.5, 0.52, 0.34);
uniform vec3 ring_axis = vec3(0.35, 0.9, -0.25);

uniform vec3 red_moon_direction = vec3(0.5, 0.4, -0.8);
uniform float red_moon_radius_degrees = 2.2;
uniform vec3 red_moon_color : source_color = vec3(0.75, 0.1, 0.07);

uniform vec3 dark_moon_direction = vec3(0.85, 0.42, 0.38);
uniform float dark_moon_radius_degrees = 4.5;
uniform vec3 dark_moon_color : source_color = vec3(0.05, 0.04, 0.05);
uniform vec3 dark_moon_rim_color : source_color = vec3(0.9, 0.12, 0.08);

// The axis every banded body spins about, so the bands all tilt the same way.
const vec3 BAND_AXIS = vec3(0.3, 0.93, 0.2);
// How far a body's glow reaches past its edge, as a multiple of its radius.
const float HALO_REACH = 0.35;
const float RING_INNER = 1.35;
const float RING_OUTER = 2.3;

float hash(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float value_noise(vec3 p) {
	vec3 cell = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float x00 = mix(hash(cell), hash(cell + vec3(1.0, 0.0, 0.0)), f.x);
	float x10 = mix(hash(cell + vec3(0.0, 1.0, 0.0)), hash(cell + vec3(1.0, 1.0, 0.0)), f.x);
	float x01 = mix(hash(cell + vec3(0.0, 0.0, 1.0)), hash(cell + vec3(1.0, 0.0, 1.0)), f.x);
	float x11 = mix(hash(cell + vec3(0.0, 1.0, 1.0)), hash(cell + vec3(1.0, 1.0, 1.0)), f.x);
	return mix(mix(x00, x10, f.y), mix(x01, x11, f.y), f.z);
}

float fbm(vec3 p) {
	float total = 0.0;
	float amplitude = 0.5;
	for (int i = 0; i < 4; i++) {
		total += value_noise(p) * amplitude;
		p = p * 2.03 + 11.7;
		amplitude *= 0.5;
	}
	return total / 0.9375;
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
	// Mostly blue-white to yellow-white, with the odd red one.
	float warmth = hash(cell + 7.0);
	vec3 tint = mix(vec3(0.8, 0.87, 1.0), vec3(1.0, 0.93, 0.8), warmth);
	tint = mix(tint, vec3(1.0, 0.35, 0.25), step(0.9, warmth));
	return tint * glow * magnitude * star_brightness;
}

// Thin clouds of gas in three colours, each on its own noise so they overlap
// in places and leave most of the sky black.
vec3 nebula(vec3 dir) {
	vec3 p = dir * nebula_scale;
	float violet = smoothstep(0.56, 0.88, fbm(p + 5.0));
	float green = smoothstep(0.6, 0.9, fbm(p * 1.3 - 9.0));
	float red = smoothstep(0.62, 0.92, fbm(p * 0.8 + 20.0));
	return (nebula_violet * violet + nebula_green * green + nebula_red * red) * nebula_brightness;
}

// Draws one body over color. It is a disc shaded as a sphere, so it shows a
// phase; bands of band_color run around BAND_AXIS when bands is above zero;
// rim_color glows at its edge and a little way past it, lit or not.
void body(
		inout vec3 color,
		vec3 eye,
		vec3 direction,
		float radius_degrees,
		vec3 base_color,
		vec3 band_color,
		float bands,
		vec3 rim_color,
		vec3 to_sun,
		float sun_on) {
	vec3 center = normalize(direction);
	float radius = radians(radius_degrees);
	float angle = acos(clamp(dot(eye, center), -1.0, 1.0));
	if (angle > radius * (1.0 + HALO_REACH)) {
		return;
	}
	if (angle >= radius) {
		float halo = 1.0 - (angle - radius) / (radius * HALO_REACH);
		color += rim_color * halo * halo * halo * 0.3;
		return;
	}

	vec3 across = eye - center * dot(eye, center);
	float s = clamp(sin(angle) / sin(radius), 0.0, 1.0);
	vec3 normal = normalize(across / max(length(across), 0.00001) * s - center * sqrt(1.0 - s * s));

	vec3 surface = base_color;
	if (bands > 0.0) {
		float latitude = dot(normal, normalize(BAND_AXIS)) * bands;
		float stripe = sin(latitude + 1.6 * sin(latitude * 0.37));
		surface = mix(base_color, band_color, smoothstep(-0.25, 0.25, stripe));
	}
	float lit = max(dot(normal, to_sun), 0.0) * sun_on;
	vec3 shaded = surface * (lit + night_side) + rim_color * pow(s, 8.0) * 0.5;
	float mask = 1.0 - smoothstep(radius * 0.97, radius, angle);
	color = mix(color, shaded, mask);
}

// The ring of the ringed planet: a flat band around ring_axis. Returns how
// much of it covers this direction; in_front is set when that part of the
// ring is nearer than the planet's centre.
float ring(vec3 eye, vec3 direction, float radius_degrees, out bool in_front) {
	vec3 center = normalize(direction);
	vec3 axis = normalize(ring_axis);
	float facing = dot(eye, axis);
	in_front = false;
	if (abs(facing) < 0.00001) {
		return 0.0;
	}
	// The planet sits one unit away; where this direction crosses its ring plane.
	float t = dot(center, axis) / facing;
	if (t <= 0.0) {
		return 0.0;
	}
	in_front = t < 1.0;
	float distance_out = length(eye * t - center) / sin(radians(radius_degrees));
	float band = smoothstep(RING_INNER, RING_INNER + 0.05, distance_out)
			* (1.0 - smoothstep(RING_OUTER - 0.05, RING_OUTER, distance_out));
	// A dark gap part of the way out.
	band *= 1.0 - 0.8 * smoothstep(0.04, 0.0, abs(distance_out - 1.85));
	return band;
}

void sky() {
	vec3 to_sun = LIGHT0_ENABLED ? LIGHT0_DIRECTION : vec3(0.0, 1.0, 0.0);
	float sun_on = LIGHT0_ENABLED ? 1.0 : 0.0;

	vec3 color = nebula(EYEDIR) + stars(EYEDIR);

	body(color, EYEDIR, giant_direction, giant_radius_degrees, giant_color, giant_band_color,
			giant_bands, giant_rim_color, to_sun, sun_on);
	body(color, EYEDIR, red_moon_direction, red_moon_radius_degrees, red_moon_color, red_moon_color,
			0.0, vec3(0.0), to_sun, sun_on);
	body(color, EYEDIR, dark_moon_direction, dark_moon_radius_degrees, dark_moon_color, dark_moon_color,
			0.0, dark_moon_rim_color, to_sun, sun_on);

	// The far half of the ring goes behind the planet and the near half in front.
	bool ring_in_front;
	float ring_cover = ring(EYEDIR, ringed_direction, ringed_radius_degrees, ring_in_front);
	vec3 ring_shade = ring_color * (0.25 + 0.5 * sun_on);
	if (!ring_in_front) {
		color = mix(color, ring_shade, ring_cover * 0.8);
	}
	body(color, EYEDIR, ringed_direction, ringed_radius_degrees, ringed_color, ringed_band_color,
			14.0, vec3(0.0), to_sun, sun_on);
	if (ring_in_front) {
		color = mix(color, ring_shade, ring_cover * 0.8);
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
