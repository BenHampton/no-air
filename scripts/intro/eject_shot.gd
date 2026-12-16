class_name EjectShot
extends IntroShot
## The intro's sixth shot, close and low on the ground, side on to the ship:
## the Kestrel comes down into the frame and hits. The blow tears the captain
## loose from the breach they were pinned in and throws them out of it, across
## the frame and past the camera, tumbling, low over the dust. The ship goes
## on out of the frame. The captain is not seen to land.

## Emitted once, when the ship hits the ground.
signal hit

@export_group("Ship")
@export var hit_time: float = 0.6
## Where the ship is at the cut and where it hits, in the shot's space. The
## ship's origin is the middle of its belly and its nose points along -X.
@export var approach_start := Vector3(30.0, 9.0, -15.0)
@export var hit_point := Vector3(6.0, 0.0, -15.0)
## Metres per second along the ground after the hit.
@export var bounce_speed: float = 30.0
## The bounce: how high, and how long until the ship is down again.
@export var hop_height: float = 2.2
@export var hop_time: float = 1.5
@export var approach_pitch_degrees: float = 9.0
## How far the nose is thrown up by the hit.
@export var bounce_pitch_degrees: float = 14.0

@export_group("Captain")
## Seconds after the hit at which the captain comes out, and how long they
## are in the frame.
@export var eject_delay: float = 0.04
@export var eject_flight_time: float = 1.15
## Where the breach is, from the ship's origin.
@export var breach_offset := Vector3(-3.4, 1.75, 2.9)
## Where the flight ends: past the camera's left shoulder, still in the air.
@export var eject_end := Vector3(-4.6, 1.15, -3.0)
## How far above the straight line the flight rises at its middle.
@export var eject_rise: float = 0.9
@export var tumble_axis := Vector3(0.35, 0.3, 1.0)
## Radians the captain turns over on the way.
@export var tumble_angle: float = 8.5

@export_group("Camera")
@export var hit_shake_amount: float = 0.1
@export var hit_shake_time: float = 1.2
## How far the camera turns after the captain, in radians.
@export var camera_turn: float = 0.1

var _hit: bool = false
var _camera_rest := Transform3D.IDENTITY

@onready var _ship: Node3D = $Ship
@onready var _captain: CrewFigure = $Captain
@onready var _dust: CPUParticles3D = $HitDust
@onready var _plates: CPUParticles3D = $HitPlates


func _ready() -> void:
	_camera_rest = _camera.transform


func animate(time: float) -> void:
	_ship.transform = _get_ship_transform(time)
	_animate_captain(time)

	var since_hit := time - hit_time
	var jolt := hit_shake_amount * (1.0 - progress(since_hit, 0.0, hit_shake_time))
	var turn := camera_turn * smoothstep(0.0, eject_flight_time, since_hit)
	var turned := _camera_rest * Transform3D(Basis(Vector3.UP, turn), Vector3.ZERO)
	_camera.transform = turned.translated_local(shake(time, jolt if since_hit >= 0.0 else 0.0))

	if since_hit >= 0.0 and not _hit:
		_hit = true
		_dust.position = hit_point
		_dust.restart()
		_plates.position = hit_point + breach_offset
		_plates.restart()
		hit.emit()


func _begin() -> void:
	_hit = false


func _get_ship_transform(time: float) -> Transform3D:
	if time < hit_time:
		var approach := time / hit_time
		return Transform3D(
			Basis(Vector3.BACK, deg_to_rad(approach_pitch_degrees)),
			approach_start.lerp(hit_point, approach)
		)

	var since_hit := time - hit_time
	var hop := progress(since_hit, 0.0, hop_time)
	var origin := hit_point + Vector3.LEFT * bounce_speed * since_hit
	origin.y += hop_height * 4.0 * hop * (1.0 - hop)
	# The nose kicks up and comes down again with the ship.
	var pitch := -deg_to_rad(bounce_pitch_degrees) * sin(PI * hop)
	return Transform3D(Basis(Vector3.BACK, pitch), origin)


## Out of the breach at the hit and across the frame, tumbling.
func _animate_captain(time: float) -> void:
	var flight := (time - hit_time - eject_delay) / eject_flight_time
	_captain.visible = flight >= 0.0 and flight < 1.0
	if not _captain.visible:
		return

	var origin := (hit_point + breach_offset).lerp(eject_end, flight)
	origin.y += eject_rise * 4.0 * flight * (1.0 - flight)
	_captain.transform = Transform3D(
		Basis(tumble_axis.normalized(), tumble_angle * flight),
		origin
	)
	_captain.blend(
		CrewFigure.Pose.FLAIL_OPEN,
		CrewFigure.Pose.FLAIL_TUCKED,
		0.5 - 0.5 * cos(TAU * 1.5 * flight)
	)
