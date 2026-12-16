class_name ImpactShot
extends IntroShot
## The intro's last shot, from the ground and further off: the Kestrel comes
## down again from the bounce that threw the captain out, with only the
## flight engineer left in it. It ploughs a trench towards the camera and
## loses a wing, and the shot ends as a piece of the hull hits the lens.

## Emitted once, when the ship comes down for good.
signal touched_down

@export_group("Ship")
@export var touchdown_time: float = 1.0
## Where the ship is at the cut, where it first hits, and where it stops, in
## the shot's space. The ship's origin is the middle of its belly.
@export var approach_start := Vector3(-13.0, 11.0, -136.0)
@export var touchdown_point := Vector3(-12.0, 0.0, -75.0)
@export var slide_end := Vector3(-13.0, 0.0, -24.0)
@export var slide_time: float = 5.0
## How far the ship has turned off its heading by the time it stops.
@export var slide_yaw_degrees: float = -24.0
@export var approach_pitch_degrees: float = 7.0
## The bounce after the first hit.
@export var hop_height: float = 1.6
@export var hop_time: float = 1.0
@export var wing_tear_time: float = 1.8
## Velocity the wing leaves with, and the spin it has, in radians per second.
@export var wing_velocity := Vector3(-9.0, 7.0, 12.0)
@export var wing_spin: float = 3.2
## Downward acceleration of everything thrown. Stronger than the moon's 1.62,
## so the arcs fit in the shot.
@export var fall_acceleration: float = 6.0

@export_group("Camera")
@export var touchdown_shake_amount: float = 0.09
@export var touchdown_shake_time: float = 1.4
@export var slide_shake_amount: float = 0.012
## Seconds the piece of hull takes to reach the lens; it arrives as the shot
## ends.
@export var lens_plate_time: float = 0.8
## How far in front of the camera the piece is when the shot ends: close
## enough to fill the frame.
@export var lens_plate_stop_distance: float = 1.2
@export var lens_plate_start := Vector3(-5.0, 7.0, -26.0)

var _touched_down: bool = false
var _wing_torn: bool = false
var _camera_rest := Transform3D.IDENTITY
## Relative to the ship.
var _wing_rest := Transform3D.IDENTITY

@onready var _ship: Node3D = $Ship
@onready var _wing: Node3D = $Ship/Model/ShipFlight/TornWing
@onready var _plough_dust: CPUParticles3D = $Ship/PloughDust
@onready var _touchdown_dust: CPUParticles3D = $TouchdownDust
@onready var _wing_debris: CPUParticles3D = $WingDebris
@onready var _trench: MeshInstance3D = $Trench
@onready var _lens_plate: MeshInstance3D = $LensPlate


func _ready() -> void:
	_camera_rest = _camera.transform
	_wing_rest = _ship.transform.affine_inverse() * _get_local_transform(_wing)


func animate(time: float) -> void:
	_ship.transform = _get_ship_transform(time)
	_animate_wing(time)
	_animate_ground(time)

	var plate := progress(time, duration - lens_plate_time, lens_plate_time)
	_lens_plate.visible = plate > 0.0
	var lens := _camera_rest.origin - _camera_rest.basis.z * lens_plate_stop_distance
	_lens_plate.position = lens_plate_start.lerp(lens, plate)
	# About two turns on the way in, ending flat against the lens.
	var flat := _camera_rest.basis * Basis(Vector3.RIGHT, PI / 2.0)
	_lens_plate.basis = flat * Basis(Vector3(0.7, 0.2, 0.6).normalized(), 13.0 * (1.0 - plate))

	var settle := progress(time, touchdown_time, touchdown_shake_time)
	var jolt := touchdown_shake_amount * (1.0 - settle)
	var amount := slide_shake_amount + jolt if time >= touchdown_time else 0.0
	_camera.transform = _camera_rest.translated_local(shake(time, amount))

	if time >= touchdown_time and not _touched_down:
		_touched_down = true
		_touchdown_dust.position = touchdown_point
		_touchdown_dust.restart()
		touched_down.emit()


func _begin() -> void:
	_touched_down = false
	_wing_torn = false


## Where the ship is `time` seconds after the cut, in the shot's space.
func _get_ship_transform(time: float) -> Transform3D:
	if time < touchdown_time:
		var approach := time / touchdown_time
		return Transform3D(
			Basis(Vector3.RIGHT, deg_to_rad(approach_pitch_degrees) * (1.0 - approach)),
			approach_start.lerp(touchdown_point, approach)
		)

	# Fast at first and slowing all the way to the stop.
	var slide := 1.0 - pow(1.0 - progress(time, touchdown_time, slide_time), 3.0)
	var hop := progress(time, touchdown_time, hop_time)
	var origin := touchdown_point.lerp(slide_end, slide)
	origin.y += hop_height * 4.0 * hop * (1.0 - hop)
	# It shudders as it ploughs. The rate only has to look rough.
	var shudder := 0.02 * sin(time * 29.0) * (1.0 - slide)
	var turn := Basis(Vector3.UP, deg_to_rad(slide_yaw_degrees) * slide)
	return Transform3D(turn * Basis(Vector3.BACK, shudder), origin)


## The torn wing stays on the ship until it tears, then cartwheels away.
func _animate_wing(time: float) -> void:
	var flight_time := time - wing_tear_time
	if flight_time < 0.0:
		_set_local_transform(_wing, _ship.transform * _wing_rest)
		return

	var torn := _get_ship_transform(wing_tear_time) * _wing_rest
	# Falls until its edge is on the ground, and stays where it came down.
	var rest_height := 1.2
	var fall := wing_velocity.y / fall_acceleration
	var drop := torn.origin.y + 0.5 * wing_velocity.y * fall - rest_height
	var land_time := fall + sqrt(maxf(2.0 * drop / fall_acceleration, 0.0))
	var t := minf(flight_time, land_time)
	var origin := torn.origin + wing_velocity * t
	origin.y -= 0.5 * fall_acceleration * t * t
	var spin := Basis(Vector3(0.25, 0.15, 1.0).normalized(), wing_spin * t)
	_set_local_transform(_wing, Transform3D(spin * torn.basis, origin))

	if not _wing_torn:
		_wing_torn = true
		_wing_debris.position = torn.origin
		_wing_debris.restart()


## The trench behind the ship and the dust it throws up.
func _animate_ground(time: float) -> void:
	var sliding := time >= touchdown_time + hop_time and time < touchdown_time + slide_time
	_plough_dust.emitting = sliding

	# The trench starts where the ship comes down from its bounce.
	var trench_start := _get_ship_transform(touchdown_time + hop_time).origin
	var run := _ship.position - trench_start
	run.y = 0.0
	_trench.visible = time > touchdown_time + hop_time and run.length() > 1.0
	if _trench.visible:
		_trench.position = trench_start + run * 0.5
		_trench.basis = Basis.looking_at(run).scaled_local(Vector3(1.0, 1.0, run.length()))


## The transform of a node inside the ship's model, in the shot's space.
func _get_local_transform(node: Node3D) -> Transform3D:
	return global_transform.affine_inverse() * node.global_transform


func _set_local_transform(node: Node3D, local: Transform3D) -> void:
	node.global_transform = global_transform * local
