class_name Terrain
extends StaticBody3D
## Generates a flat-shaded low-poly moon surface with matching collision:
## rolling regolith, a few craters, hills that rise toward the edge to hide the
## map border, and an invisible wall that keeps the player on the map.
## A strip from the origin along +x is kept level so the ship can sit on it.

const Rocks := preload("res://scripts/world/rocks.gd")

const BOUNDARY_SEGMENTS: int = 32
const BOUNDARY_THICKNESS: float = 2.0
const BOUNDARY_HEIGHT: float = 60.0
## How far a crater's raised rim reaches, as a multiple of its radius.
const CRATER_REACH: float = 1.5

@export_group("Surface")
@export var size: float = 360.0
@export var cell_size: float = 3.0
@export var height: float = 3.0
@export var flat_radius: float = 14.0
## How far the level pad is stretched along +x from the origin, to lie under
## the ship's aft sections and engines. The ground is level within flat_radius
## of that line.
@export var flat_length: float = 12.0
@export var blend_distance: float = 25.0
@export var noise_seed: int = 7
@export var noise_frequency: float = 0.02
@export var material: Material

@export_group("Craters")
@export var crater_count: int = 9
@export var crater_min_radius: float = 6.0
@export var crater_max_radius: float = 18.0
## Bowl depth as a fraction of the crater radius. Above about 0.3 the walls
## get too steep to walk out of.
@export var crater_depth: float = 0.15
## Rim height as a fraction of the crater radius.
@export var crater_rim: float = 0.04
@export var crater_seed: int = 2

@export_group("Edge")
## The player cannot walk further than this from the origin.
@export var boundary_radius: float = 100.0
## Distance from the origin at which the ground starts rising into hills.
@export var hill_start: float = 90.0
@export var hill_height: float = 22.0
@export var hill_roughness: float = 8.0

var _noise := FastNoiseLite.new()
## One entry per crater: x and y are its position on the ground plane (world x
## and z), z is its radius.
var _craters: Array[Vector3] = []
var _heights := PackedFloat32Array()
var _cells: int = 0

@onready var _rocks: Rocks = $Rocks


func _ready() -> void:
	_noise.seed = noise_seed
	_noise.frequency = noise_frequency
	_noise.fractal_octaves = 3

	_place_craters()
	_sample_heights()

	var mesh := _build_mesh()

	var mesh_instance := MeshInstance3D.new()
	mesh_instance.mesh = mesh
	mesh_instance.material_override = material
	add_child(mesh_instance)

	var collision := CollisionShape3D.new()
	collision.shape = mesh.create_trimesh_shape()
	add_child(collision)

	_build_boundary()
	_rocks.scatter(get_height)


## Height of the generated mesh at a world position (not the smooth underlying
## surface), so anything placed with it sits exactly on the visible ground.
func get_height(x: float, z: float) -> float:
	var half := size / 2.0
	var grid_x := (x + half) / cell_size
	var grid_z := (z + half) / cell_size
	var cell_x := clampi(int(floor(grid_x)), 0, _cells - 1)
	var cell_z := clampi(int(floor(grid_z)), 0, _cells - 1)
	var fx := clampf(grid_x - cell_x, 0.0, 1.0)
	var fz := clampf(grid_z - cell_z, 0.0, 1.0)

	var row := _cells + 1
	var a := _heights[cell_z * row + cell_x]
	var b := _heights[cell_z * row + cell_x + 1]
	var c := _heights[(cell_z + 1) * row + cell_x]
	var d := _heights[(cell_z + 1) * row + cell_x + 1]
	# Each cell is split along the a-d diagonal, the same way as in _build_mesh.
	if fx >= fz:
		return a + (b - a) * fx + (d - b) * fz
	return a + (c - a) * fz + (d - c) * fx


func _place_craters() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = crater_seed
	for i in crater_count:
		var radius := rng.randf_range(crater_min_radius, crater_max_radius)
		# Keep the whole crater, rim included, off the level pad under the ship.
		var min_distance := flat_radius + radius * CRATER_REACH + 2.0
		var distance := rng.randf_range(min_distance, maxf(min_distance, boundary_radius))
		var angle := rng.randf_range(0.0, TAU)
		_craters.append(Vector3(cos(angle) * distance, sin(angle) * distance, radius))


func _sample_heights() -> void:
	_cells = int(size / cell_size)
	var row := _cells + 1
	var half := size / 2.0
	_heights.resize(row * row)
	for z in row:
		for x in row:
			_heights[z * row + x] = _surface_height(x * cell_size - half, z * cell_size - half)


func _surface_height(x: float, z: float) -> float:
	var distance := Vector2(x, z).length()
	var pad_distance := Vector2(x - clampf(x, 0.0, flat_length), z).length()
	var level := smoothstep(flat_radius, flat_radius + blend_distance, pad_distance)
	var result := _noise.get_noise_2d(x, z) * height * level

	for crater in _craters:
		var radius := crater.z
		var t := Vector2(x - crater.x, z - crater.y).length() / radius
		if t < 1.0:
			# Parabolic bowl from the floor up to the rim crest.
			result += lerpf(-crater_depth, crater_rim, t * t) * radius
		elif t < CRATER_REACH:
			result += crater_rim * radius * (1.0 - smoothstep(1.0, CRATER_REACH, t))

	var edge := smoothstep(hill_start, size / 2.0, distance)
	var ridge := _noise.get_noise_2d(x + 1000.0, z - 1000.0) * hill_roughness
	result += edge * (hill_height + ridge)
	return result


func _build_mesh() -> ArrayMesh:
	var row := _cells + 1
	var half := size / 2.0
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)  # -1 gives each triangle its own normal: flat shading

	for z in _cells:
		for x in _cells:
			var x0 := x * cell_size - half
			var z0 := z * cell_size - half
			var x1 := x0 + cell_size
			var z1 := z0 + cell_size
			var a := Vector3(x0, _heights[z * row + x], z0)
			var b := Vector3(x1, _heights[z * row + x + 1], z0)
			var c := Vector3(x0, _heights[(z + 1) * row + x], z1)
			var d := Vector3(x1, _heights[(z + 1) * row + x + 1], z1)
			# Clockwise when seen from above, which is front-facing in Godot.
			st.add_vertex(a)
			st.add_vertex(b)
			st.add_vertex(d)
			st.add_vertex(a)
			st.add_vertex(d)
			st.add_vertex(c)

	st.generate_normals()
	return st.commit()


## A ring of invisible box walls at boundary_radius. The hills start just
## inside it, so the player meets rising ground and then stops.
func _build_boundary() -> void:
	var centre_radius := boundary_radius + BOUNDARY_THICKNESS / 2.0
	var shape := BoxShape3D.new()
	shape.size = Vector3(
		BOUNDARY_THICKNESS,
		BOUNDARY_HEIGHT,
		2.0 * (boundary_radius + BOUNDARY_THICKNESS) * tan(PI / BOUNDARY_SEGMENTS)
	)
	for i in BOUNDARY_SEGMENTS:
		var angle := TAU * i / BOUNDARY_SEGMENTS
		var wall := CollisionShape3D.new()
		wall.shape = shape
		# Rotating by -angle about Y points the box's local X axis outward.
		wall.transform = Transform3D(
			Basis(Vector3.UP, -angle),
			Vector3(cos(angle) * centre_radius, BOUNDARY_HEIGHT / 4.0, sin(angle) * centre_radius)
		)
		add_child(wall)
