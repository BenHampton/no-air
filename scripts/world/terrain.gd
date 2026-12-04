extends StaticBody3D
## Generates a flat-shaded low-poly moon surface with matching collision.
## The area around the origin is kept level so the ship can sit on it.

@export var size: float = 240.0
@export var cell_size: float = 3.0
@export var height: float = 6.0
@export var flat_radius: float = 14.0
@export var blend_distance: float = 25.0
@export var noise_seed: int = 7
@export var noise_frequency: float = 0.02
@export var material: Material

var _noise := FastNoiseLite.new()


func _ready() -> void:
	_noise.seed = noise_seed
	_noise.frequency = noise_frequency

	var mesh := _build_mesh()

	var mesh_instance := MeshInstance3D.new()
	mesh_instance.mesh = mesh
	mesh_instance.material_override = material
	add_child(mesh_instance)

	var collision := CollisionShape3D.new()
	collision.shape = mesh.create_trimesh_shape()
	add_child(collision)


func _build_mesh() -> ArrayMesh:
	var cells := int(size / cell_size)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)  # -1 gives each triangle its own normal: flat shading

	for z in cells:
		for x in cells:
			var a := _point(x, z)
			var b := _point(x + 1, z)
			var c := _point(x, z + 1)
			var d := _point(x + 1, z + 1)
			# Clockwise when seen from above, which is front-facing in Godot.
			st.add_vertex(a)
			st.add_vertex(b)
			st.add_vertex(d)
			st.add_vertex(a)
			st.add_vertex(d)
			st.add_vertex(c)

	st.generate_normals()
	return st.commit()


func _point(grid_x: int, grid_z: int) -> Vector3:
	var x := grid_x * cell_size - size / 2.0
	var z := grid_z * cell_size - size / 2.0
	var distance := Vector2(x, z).length()
	var blend := smoothstep(flat_radius, flat_radius + blend_distance, distance)
	return Vector3(x, _noise.get_noise_2d(x, z) * height * blend, z)
