class_name CreatureGlimpses
extends Node3D
## Shows the creature at a distance now and then while the player is out on
## the surface at night. It stands still facing the player and is gone when
## they come close, when they look away after having seen it, when they aim
## the flashlight at it, or at dawn. It is nearly black, so it prefers spots
## where the player sees it against the ground and not against the sky.
## It reacts to the flashlight: with the light on it keeps further away and
## shows itself less often, with the light off it comes nearer and more often,
## and each time the beam finds it, it is back soon after, further off.
## With too little suit air it is also there by day for a moment, at the side
## of the view: a false glimpse, gone almost as soon as it is noticed.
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
## Half the creature's width, for keeping it out of rocks.
const FOOTPRINT_RADIUS: float = 0.5
## The rock check starts this far above the ground at the spot, so the ground
## it stands on does not count.
const FOOTPRINT_LIFT: float = 0.5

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
@export var ship_clearance: float = 24.0

@export_group("Light")
## The appear distance is multiplied by these with the flashlight on and off.
@export var light_on_distance_scale: float = 1.25
@export var light_off_distance_scale: float = 0.8
## The wait between glimpses is multiplied by these with the flashlight on and
## off. They set how fast the wait runs down, so switching the light in the
## middle of a wait counts only for the time that is left.
@export var light_on_wait_scale: float = 1.4
@export var light_off_wait_scale: float = 0.6
## After the beam has found it, the creature comes back this much further
## away than it stood, and further again each time the beam finds it.
@export var beam_retreat_distance: float = 15.0
## The most the creature backs off from the beam in all.
@export var max_retreat_distance: float = 40.0
## Seconds before the creature is back after the beam has found it.
@export var beam_return_min_time: float = 4.0
@export var beam_return_max_time: float = 8.0

@export_group("Hypoxia")
## Hypoxia from which false glimpses come by day.
@export_range(0.0, 1.0) var false_glimpse_hypoxia: float = 0.3
## Seconds between false glimpses, counted while none is showing.
@export var false_min_wait_time: float = 4.0
@export var false_max_wait_time: float = 12.0
## A false glimpse appears this far to the left or right of where the camera
## points, inside the view.
@export var false_min_yaw_degrees: float = 14.0
@export var false_max_yaw_degrees: float = 32.0
## How far from the player a false glimpse appears; never closer than
## vanish_distance.
@export var false_min_distance: float = 35.0
@export var false_max_distance: float = 60.0
## A false glimpse is gone once it has been in view for this many seconds.
@export var false_seen_time: float = 0.6
## A false glimpse is gone at once when it is within this many degrees of
## where the camera points.
@export var false_look_half_angle_degrees: float = 8.0

var _height_at: Callable
var _night: bool = false
var _player_outside: bool = false
var _flashlight_on: bool = false
var _hypoxia: float = 0.0
var _countdown: float = 0.0
var _false_countdown: float = 0.0
var _seen_for: float = 0.0
## Whether the glimpse showing now is a false one.
var _showing_false: bool = false
## How far the creature has backed off from the beam so far, on top of
## _retreat_from. Zero when the beam did not end the last glimpse.
var _retreat: float = 0.0
## The distance the creature appeared at before the beam first found it.
var _retreat_from: float = 0.0
## Whether the current wait is the short one after the beam found it.
var _returning: bool = false
var _footprint_query := PhysicsShapeQueryParameters3D.new()

@onready var _creature: Node3D = $Creature


func _ready() -> void:
	var footprint := CylinderShape3D.new()
	footprint.radius = FOOTPRINT_RADIUS
	footprint.height = silhouette_height - FOOTPRINT_LIFT
	_footprint_query.shape = footprint
	_countdown = _next_wait()
	_false_countdown = _next_false_wait()


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if _creature.visible:
		if _showing_false:
			_update_false(camera, delta)
		else:
			_update_shown(camera, delta)
	elif not _night:
		# The creature starts each night with no memory of the beam.
		_retreat = 0.0
		if _returning:
			_returning = false
			_countdown = _next_wait()
		if _player_outside and _hypoxia >= false_glimpse_hypoxia:
			_count_down_false(camera, delta)
	elif _player_outside:
		_count_down(camera, delta)


## height_at is called as height_at(x: float, z: float) and must return the
## ground height at that world position.
func setup(height_at: Callable) -> void:
	_height_at = height_at


func set_conditions(conditions: GameConditions) -> void:
	_night = conditions.night
	_player_outside = not conditions.inside
	_flashlight_on = conditions.flashlight_on
	_hypoxia = conditions.hypoxia


func _count_down(camera: Camera3D, delta: float) -> void:
	var wait_scale := light_on_wait_scale if _flashlight_on else light_off_wait_scale
	# The return after the beam found it takes the same time whatever the light.
	_countdown -= delta if _returning else delta / wait_scale
	if _countdown > 0.0:
		return

	if _try_appear(camera):
		_returning = false
		_countdown = _next_wait()
	else:
		_countdown = RETRY_TIME


func _count_down_false(camera: Camera3D, delta: float) -> void:
	_false_countdown -= delta
	if _false_countdown > 0.0:
		return

	_false_countdown = _next_false_wait() if _try_appear_false(camera) else RETRY_TIME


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
	if close or looked_away or not _night:
		_retreat = 0.0
		_countdown = _next_wait()
		_vanish()
	elif in_beam:
		if _retreat <= 0.0:
			_retreat_from = _flat_distance(camera.global_position, at)
		_retreat = minf(_retreat + beam_retreat_distance, max_retreat_distance)
		_returning = true
		_countdown = randf_range(beam_return_min_time, beam_return_max_time)
		_vanish()


func _update_false(camera: Camera3D, delta: float) -> void:
	var at := _creature.global_position
	var angle := _angle_from_view(camera, at)
	if angle < deg_to_rad(view_half_angle_degrees):
		_seen_for += delta

	var close := camera.global_position.distance_to(at) < vanish_distance
	var looked_at := angle < deg_to_rad(false_look_half_angle_degrees)
	var cleared := _night or _hypoxia < false_glimpse_hypoxia
	if close or looked_at or cleared or _seen_for >= false_seen_time:
		_false_countdown = _next_false_wait()
		_vanish()


func _vanish() -> void:
	_creature.visible = false
	vanished.emit()


func _try_appear(camera: Camera3D) -> bool:
	var viewer := camera.global_position
	var distance := _retreat_from + _retreat
	if _retreat <= 0.0:
		var scale_by := lerpf(1.0, intense_distance_scale, intensity)
		scale_by *= light_on_distance_scale if _flashlight_on else light_off_distance_scale
		distance = randf_range(min_distance, max_distance) * scale_by
	distance = maxf(distance, vanish_distance)

	var found := false
	var best := Vector3.ZERO
	var best_reach := 0.0
	for i in PLACEMENT_TRIES:
		# Near the edge of the map a spot can be short of the distance; the
		# furthest one found is kept.
		var angle := randf_range(0.0, TAU)
		var reach := minf(distance, _get_map_reach(viewer, angle))
		if found and reach < best_reach:
			continue

		var at := _find_spot(viewer, angle, reach)
		if at == Vector3.INF:
			continue
		if _angle_from_view(camera, at) < deg_to_rad(view_half_angle_degrees):
			continue

		found = true
		best = at
		best_reach = reach
		# Any spot at the full distance will do, but the first one with a
		# backdrop wins.
		if reach == distance and _has_ground_behind(viewer, at):
			break

	if not found:
		return false
	_show_at(best, viewer, false)
	return true


## Puts a false glimpse inside the view, to one side of where the camera points.
func _try_appear_false(camera: Camera3D) -> bool:
	var viewer := camera.global_position
	var heading := -camera.global_basis.z
	heading.y = 0.0
	if heading.is_zero_approx():
		# Looking straight up or down: there is no side of the view to stand at.
		return false

	var heading_angle := atan2(heading.z, heading.x)
	for i in PLACEMENT_TRIES:
		var yaw := deg_to_rad(randf_range(false_min_yaw_degrees, false_max_yaw_degrees))
		if randf() < 0.5:
			yaw = -yaw
		var distance := randf_range(false_min_distance, false_max_distance)
		distance = minf(distance, _get_map_reach(viewer, heading_angle + yaw))
		var at := _find_spot(viewer, heading_angle + yaw, distance)
		if at == Vector3.INF:
			continue

		# Looking steeply up or down can still leave it out of view.
		var angle := _angle_from_view(camera, at)
		var seen := angle < deg_to_rad(view_half_angle_degrees)
		if seen and angle >= deg_to_rad(false_look_half_angle_degrees):
			_show_at(at, viewer, true)
			return true

	return false


## How far the map goes from the viewer in a direction, given as an angle
## about the vertical. Negative for a viewer outside the map looking away.
func _get_map_reach(viewer: Vector3, angle: float) -> float:
	var direction := Vector2(cos(angle), sin(angle))
	var from := Vector2(viewer.x, viewer.z)

	# Where the line from the viewer leaves the circle of map_radius.
	var along := from.dot(direction)
	var discriminant := along * along - from.length_squared() + map_radius * map_radius
	if discriminant < 0.0:
		return -1.0
	return sqrt(discriminant) - along


## The spot on the ground at a distance from the viewer in a direction, given
## as an angle about the vertical. Returns Vector3.INF if that is closer than
## vanish_distance, too close to the ship or taken by a rock.
func _find_spot(viewer: Vector3, angle: float, distance: float) -> Vector3:
	if distance < vanish_distance:
		return Vector3.INF

	var spot := Vector2(viewer.x, viewer.z) + Vector2(cos(angle), sin(angle)) * distance
	if spot.length() < ship_clearance:
		return Vector3.INF

	var ground: float = _height_at.call(spot.x, spot.y)
	var at := Vector3(spot.x, ground, spot.y)
	if _is_blocked(at):
		return Vector3.INF
	return at


## Whether anything solid stands where the creature would, above the ground at
## a spot. Called from _process: it only meets static bodies (rocks, props), whose
## collision state does not change between physics steps.
func _is_blocked(at: Vector3) -> bool:
	var footprint: CylinderShape3D = _footprint_query.shape
	var center := at + Vector3.UP * (FOOTPRINT_LIFT + footprint.height * 0.5)
	_footprint_query.transform = Transform3D(Basis.IDENTITY, center)
	var space := get_world_3d().direct_space_state
	return not space.intersect_shape(_footprint_query, 1).is_empty()


func _show_at(at: Vector3, viewer: Vector3, is_false: bool) -> void:
	_creature.global_position = at
	# Turn to face the player, staying upright. The model's front is +Z.
	_creature.look_at(Vector3(viewer.x, at.y, viewer.z), Vector3.UP, true)
	_creature.visible = true
	_seen_for = 0.0
	_showing_false = is_false
	appeared.emit(at)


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


## Distance between two points, ignoring their heights.
func _flat_distance(from: Vector3, to: Vector3) -> float:
	return Vector2(from.x - to.x, from.z - to.z).length()


func _next_false_wait() -> float:
	return randf_range(false_min_wait_time, false_max_wait_time)


func _next_wait() -> float:
	return randf_range(min_wait_time, max_wait_time) * lerpf(1.0, intense_wait_scale, intensity)
