class_name CreatureGlimpses
extends Node3D
## Shows the creature at a distance now and then while the player is out on
## the surface at night. It stands still facing the player and is gone when
## they come close, when they look away after having seen it, when they aim
## the flashlight at it, or at dawn. It is nearly black, so it prefers spots
## where the player sees it against the ground and not against the sky.
## It never moves and has no collision. Main calls setup() once and
## set_conditions() every frame.

signal appeared(at: Vector3)
signal vanished

const PLACEMENT_TRIES: int = 16
## Seconds before trying again when no valid spot was found.
const RETRY_TIME: float = 1.0
## How far past the creature to look for ground rising behind its head, and
## the spacing of the height samples along the way.
const BACKDROP_DISTANCE: float = 90.0
const BACKDROP_STEP: float = 6.0

## Raises the stakes from 0 to 1: glimpses come more often and from closer.
@export_range(0.0, 1.0) var intensity: float = 0.0
## Seconds between glimpses at intensity 0, counted while none is showing.
@export var min_wait_time: float = 20.0
@export var max_wait_time: float = 50.0
## The waits are multiplied by this at intensity 1.
@export var intense_wait_scale: float = 0.4
## How far from the player the creature appears at intensity 0.
@export var min_distance: float = 40.0
@export var max_distance: float = 70.0
## The two distances above are multiplied by this at intensity 1.
@export var intense_distance_scale: float = 0.8
## The creature is gone once the player is closer than this, and never
## appears closer than this.
@export var vanish_distance: float = 30.0
## Half-angle of the player's view, in degrees from where the camera points.
## The creature only appears outside it and counts as seen inside it.
@export var view_half_angle_degrees: float = 62.0
## Once it has been in view for this many seconds, looking away removes it.
@export var seen_time: float = 2.5
## With the flashlight on, the creature is gone once it is within this many
## degrees of where the camera points. Keep it narrower than the beam, so the
## light never lands on it.
@export var beam_half_angle_degrees: float = 8.0
## Height of the creature model, used to find spots with ground behind it.
@export var silhouette_height: float = 2.7
## The creature stays within this distance of the map's centre. Keep it
## inside the terrain's hill_start so it stands on ground the player can reach.
@export var map_radius: float = 90.0
## The creature stays at least this far from the map's centre, clear of the ship.
@export var ship_clearance: float = 12.0

var _height_at: Callable
var _night: bool = false
var _player_outside: bool = false
var _flashlight_on: bool = false
var _countdown: float = 0.0
var _seen_for: float = 0.0

@onready var _creature: Node3D = $Creature


func _ready() -> void:
	_countdown = _next_wait()


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if _creature.visible:
		_update_shown(camera, delta)
	elif _night and _player_outside:
		_countdown -= delta
		if _countdown <= 0.0:
			_countdown = _next_wait() if _try_appear(camera) else RETRY_TIME


## height_at is called as height_at(x: float, z: float) and must return the
## ground height at that world position.
func setup(height_at: Callable) -> void:
	_height_at = height_at


func set_conditions(conditions: GameConditions) -> void:
	_night = conditions.night
	_player_outside = not conditions.inside
	_flashlight_on = conditions.flashlight_on


func _update_shown(camera: Camera3D, delta: float) -> void:
	var at := _creature.global_position
	var in_view := _angle_from_view(camera, at) < deg_to_rad(view_half_angle_degrees)
	if in_view:
		_seen_for += delta

	var close := camera.global_position.distance_to(at) < vanish_distance
	var looked_away := _seen_for >= seen_time and not in_view
	var in_beam := (
		_flashlight_on
		and _angle_from_view(camera, at) < deg_to_rad(beam_half_angle_degrees)
	)
	if close or looked_away or in_beam or not _night:
		_creature.visible = false
		_countdown = _next_wait()
		vanished.emit()


func _try_appear(camera: Camera3D) -> bool:
	var viewer := camera.global_position
	var scale_by := lerpf(1.0, intense_distance_scale, intensity)
	var found := false
	var best := Vector3.ZERO
	for i in PLACEMENT_TRIES:
		var angle := randf_range(0.0, TAU)
		var distance := maxf(randf_range(min_distance, max_distance) * scale_by, vanish_distance)
		var at := viewer + Vector3(cos(angle), 0.0, sin(angle)) * distance
		var from_center := Vector2(at.x, at.z).length()
		if from_center > map_radius or from_center < ship_clearance:
			continue
		at.y = _height_at.call(at.x, at.z)
		if _angle_from_view(camera, at) < deg_to_rad(view_half_angle_degrees):
			continue

		# Any valid spot will do, but the first one with a backdrop wins.
		found = true
		best = at
		if _has_ground_behind(viewer, at):
			break

	if not found:
		return false
	_creature.global_position = best
	# Turn to face the player, staying upright. The model's front is +Z.
	_creature.look_at(Vector3(viewer.x, best.y, viewer.z), Vector3.UP, true)
	_creature.visible = true
	_seen_for = 0.0
	appeared.emit(best)
	return true


## Whether the line from the viewer over the creature's head runs into the
## ground further on, so that the whole creature is seen against terrain.
func _has_ground_behind(viewer: Vector3, at: Vector3) -> bool:
	var head := at + Vector3.UP * silhouette_height
	var direction := viewer.direction_to(head)
	var travelled := viewer.distance_to(head) + BACKDROP_STEP
	var limit := travelled + BACKDROP_DISTANCE
	while travelled < limit:
		var point := viewer + direction * travelled
		var ground: float = _height_at.call(point.x, point.z)
		if ground > point.y:
			return true
		travelled += BACKDROP_STEP
	return false


## Angle in radians between where the camera points and a world-space point.
func _angle_from_view(camera: Camera3D, point: Vector3) -> float:
	var forward := -camera.global_basis.z
	return forward.angle_to(camera.global_position.direction_to(point))


func _next_wait() -> float:
	return randf_range(min_wait_time, max_wait_time) * lerpf(1.0, intense_wait_scale, intensity)
