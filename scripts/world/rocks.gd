extends StaticBody3D
## Scatters flat-shaded low-poly boulders over the moon surface. The parent
## terrain calls scatter() once its heightfield is ready.
## Each rock collides as an upright cylinder around it: a hull that follows
## the rounded rock overhangs the ground, and the player's foot wedges under
## it for good.

## How far a rock's collision reaches below the ground at its centre, so that
## it meets sloping ground all round.
const COLLISION_DEPTH: float = 1.0

@export var count: int = 90
## No rocks closer to the origin than this, to keep the ship's pad clear.
@export var inner_radius: float = 18.0
@export var outer_radius: float = 130.0
## The ship's footprint on the ground plane (world x and z), which reaches
## further aft than inner_radius. No rock's outline reaches into it.
@export var keep_clear := Rect2(-6.0, -3.0, 27.0, 6.0)
## Rock size is roughly its radius in metres.
@export var min_size: float = 0.4
@export var max_size: float = 2.5
## Number of distinct rock shapes shared between all rocks.
@export var variants: int = 5
## How lumpy the rocks are: 0 is a plain faceted ball.
@export var roughness: float = 0.5
## Height of a rock's centre above the ground, as a fraction of its size.
## Lower values bury the rock deeper.
@export var rest_height: float = 0.25
@export var rock_seed: int = 11
@export var material: Material

var _meshes: Array[ArrayMesh] = []
## Per variant, at unit size: the furthest any of its points is from the
## vertical axis, and the height of its top above its centre.
var _radii: Array[float] = []
var _tops: Array[float] = []


## height_at is called as height_at(x: float, z: float) and must return the
## ground height at that world position.
func scatter(height_at: Callable) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = rock_seed

	for i in variants:
		_add_variant(rng)

	for i in count:
		var angle := rng.randf_range(0.0, TAU)
		var distance := rng.randf_range(inner_radius, outer_radius)
		var x := cos(angle) * distance
		var z := sin(angle) * distance
		var ground: float = height_at.call(x, z)
		# Cubing the random value makes small rocks common and boulders rare.
		var rock_size := lerpf(min_size, max_size, pow(rng.randf(), 3.0))
		var index := rng.randi_range(0, _meshes.size() - 1)
		var yaw := rng.randf_range(0.0, TAU)
		# Checked only after every random value for this rock has been drawn, so
		# leaving one out does not move the others.
		if keep_clear.grow(_radii[index] * rock_size).has_point(Vector2(x, z)):
			continue

		# The size is baked into the cylinder, so the shape node itself stays
		# unscaled; only the visual mesh is scaled.
		var center := ground + rock_size * rest_height
		var top := center + _tops[index] * rock_size
		var bottom := ground - COLLISION_DEPTH
		var shape := CylinderShape3D.new()
		shape.radius = _radii[index] * rock_size
		shape.height = top - bottom

		var collision := CollisionShape3D.new()
		collision.shape = shape
		collision.transform = Transform3D(
			Basis(Vector3.UP, yaw),
			Vector3(x, (top + bottom) * 0.5, z)
		)
		add_child(collision)

		var mesh_instance := MeshInstance3D.new()
		mesh_instance.mesh = _meshes[index]
		mesh_instance.material_override = material
		mesh_instance.scale = Vector3.ONE * rock_size
		mesh_instance.position.y = center - collision.position.y
		collision.add_child(mesh_instance)


## Builds one rock shape of roughly unit radius: a coarse sphere, pushed in and
## out by noise and squashed so it sits low on the ground.
func _add_variant(rng: RandomNumberGenerator) -> void:
	var sphere := SphereMesh.new()
	sphere.radius = 1.0
	sphere.height = 2.0
	sphere.radial_segments = 7
	sphere.rings = 3
	var arrays := sphere.get_mesh_arrays()
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]

	var noise := FastNoiseLite.new()
	noise.seed = rng.randi()
	noise.frequency = 0.7
	noise.fractal_octaves = 2
	var stretch := Vector3(
		rng.randf_range(0.8, 1.2),
		rng.randf_range(0.5, 0.8),
		rng.randf_range(0.8, 1.2)
	)
	# Displacing by position (not by vertex index) keeps the duplicated vertices
	# along the sphere's seam and poles together, so the rock has no cracks.
	for i in vertices.size():
		var v := vertices[i]
		vertices[i] = v * (1.0 + noise.get_noise_3dv(v) * roughness) * stretch

	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)  # flat shading, as in terrain.gd
	for i in range(0, indices.size(), 3):
		var a := vertices[indices[i]]
		var b := vertices[indices[i + 1]]
		var c := vertices[indices[i + 2]]
		# The sphere's pole rows contain zero-area triangles; skip them.
		if (b - a).cross(c - a).length_squared() < 0.000001:
			continue
		st.add_vertex(a)
		st.add_vertex(b)
		st.add_vertex(c)
	st.generate_normals()

	_meshes.append(st.commit())
	var radius := 0.0
	var top := 0.0
	for v in vertices:
		radius = maxf(radius, Vector2(v.x, v.z).length())
		top = maxf(top, v.y)
	_radii.append(radius)
	_tops.append(top)

