// Hash-based value and cell noise for the surface shaders, so they need no texture files.
// fbm_3d takes the footprint of one pixel in noise units (from fwidth) and fades each
// octave to its mean once it is finer than a pixel, so distant surfaces do not shimmer.

float hash_12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float hash_13(vec3 p) {
	vec3 p3 = fract(p * 0.1031);
	p3 += dot(p3, p3.zyx + 31.32);
	return fract((p3.x + p3.y) * p3.z);
}

vec2 hash_22(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.xx + p3.yz) * p3.zy);
}

float value_noise_3d(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	vec3 u = f * f * (3.0 - 2.0 * f);
	float a = mix(hash_13(i), hash_13(i + vec3(1.0, 0.0, 0.0)), u.x);
	float b = mix(hash_13(i + vec3(0.0, 1.0, 0.0)), hash_13(i + vec3(1.0, 1.0, 0.0)), u.x);
	float c = mix(hash_13(i + vec3(0.0, 0.0, 1.0)), hash_13(i + vec3(1.0, 0.0, 1.0)), u.x);
	float d = mix(hash_13(i + vec3(0.0, 1.0, 1.0)), hash_13(i + vec3(1.0, 1.0, 1.0)), u.x);
	return mix(mix(a, b, u.y), mix(c, d, u.y), u.z);
}

// Weight of an octave whose features are `frequency` times finer than the base, given the
// pixel footprint in base noise units: 1 while it is resolved, 0 once it is below a pixel.
float octave_weight(float footprint, float frequency) {
	return 1.0 - smoothstep(0.25, 0.5, footprint * frequency);
}

float fbm_3d(vec3 p, int octaves, float footprint) {
	float sum = 0.0;
	float total = 0.0;
	float amplitude = 0.5;
	float frequency = 1.0;
	for (int i = 0; i < octaves; i++) {
		float w = octave_weight(footprint, frequency);
		sum += amplitude * mix(0.5, value_noise_3d(p * frequency), w);
		total += amplitude;
		amplitude *= 0.5;
		frequency *= 2.03;
	}
	return sum / total;
}

// Nearest of one jittered point per unit cell (Worley F1): x is the distance from p, 0 to about 1,
// and y a random value from 0 to 1 fixed for that point, for giving each one its own size.
vec2 nearest_cell_2d(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	float nearest = 8.0;
	float id = 0.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 cell = vec2(float(x), float(y));
			vec2 offset = cell + hash_22(i + cell) - f;
			float d = dot(offset, offset);
			if (d < nearest) {
				nearest = d;
				id = hash_12(i + cell + 17.0);
			}
		}
	}
	return vec2(sqrt(nearest), id);
}
