class_name NightEvents
extends Node3D
## Plays positional noises at random intervals during the night: bangs and
## scrapes at a random point on the hull while the player is inside the ship,
## and noises out on the surface around the player while they are outside.
## With too little suit air the same noises also come by day: false events,
## nearer and more often, heard on the Suit bus so the muffling of the world
## does not reach them. Main calls setup() once and set_conditions() every
## frame.

signal event_played(on_hull: bool, at: Vector3)

enum Mode { QUIET, NIGHT, FALSE }

## Height of a surface noise above the ground, so the terrain does not muffle it.
const SOURCE_HEIGHT: float = 1.0
## Metres a surface noise keeps clear of the ship's hull, seen from above.
const HULL_CLEARANCE: float = 2.0
## Directions tried for a surface noise before the event is skipped, when each
## one lands on or beside the ship.
const SOURCE_TRIES: int = 12

## Raises the stakes from 0 to 1: events come more often and surface noises
## come from closer.
@export_range(0.0, 1.0) var intensity: float = 0.0
## Seconds between events at intensity 0.
@export var min_wait_time: float = 12.0
@export var max_wait_time: float = 40.0
## The waits are multiplied by this at intensity 1.
@export var intense_wait_scale: float = 0.35

@export_group("Hull")
@export var hull_sounds: Array[AudioStream] = []
@export var hull_volume_db: float = 0.0
## Distance in metres at which a hull sound has dropped by half.
@export var hull_unit_size: float = 5.0
@export var hull_max_distance: float = 40.0

@export_group("Surface")
@export var surface_sounds: Array[AudioStream] = []
@export var surface_volume_db: float = 0.0
@export var surface_unit_size: float = 25.0
@export var surface_max_distance: float = 150.0
## How far from the player a surface noise comes from at intensity 0.
@export var surface_near: float = 30.0
@export var surface_far: float = 80.0
## The two distances above are multiplied by this at intensity 1.
@export var intense_distance_scale: float = 0.4

@export_group("Hypoxia")
## Hypoxia from which false events come by day.
@export_range(0.0, 1.0) var false_event_hypoxia: float = 0.3
## Seconds between false events, before hypoxia_rate_scale.
@export var false_min_wait_time: float = 3.0
@export var false_max_wait_time: float = 9.0
## How far from the player a false surface noise comes from.
@export var false_near: float = 8.0
@export var false_far: float = 20.0
## The wait before any event, real or false, runs down this many times faster
## at full hypoxia.
@export var hypoxia_rate_scale: float = 3.0

var _hull_point: Callable
var _height_at: Callable
var _near_hull: Callable
var _night: bool = false
var _player_inside: bool = false
var _hypoxia: float = 0.0
var _mode: Mode = Mode.QUIET
var _countdown: float = 0.0

@onready var _emitter: AudioStreamPlayer3D = $Emitter


func _process(delta: float) -> void:
	var mode := _get_mode()
	if mode != _mode:
		# A fresh wait starts with each night and each bout of hypoxia, so
		# nothing fires right at sunset.
		_mode = mode
		_countdown = _next_wait()
	if _mode == Mode.QUIET:
		return

	_countdown -= delta * lerpf(1.0, hypoxia_rate_scale, _hypoxia)
	if _countdown <= 0.0:
		_play_event()
		_countdown = _next_wait()


## hull_point is called as hull_point() and must return a random world-space
## point on the ship's hull. height_at is called as height_at(x: float,
## z: float) and must return the ground height at that world position.
## near_hull is called as near_hull(point: Vector3, margin: float) and must
## return whether that world-space point is over the hull, seen from above, or
## within margin metres of it.
func setup(hull_point: Callable, height_at: Callable, near_hull: Callable) -> void:
	_hull_point = hull_point
	_height_at = height_at
	_near_hull = near_hull


func set_conditions(conditions: GameConditions) -> void:
	_night = conditions.night
	_player_inside = conditions.inside
	_hypoxia = conditions.hypoxia


## The night's events are real whatever the suit air is; by day there are
## only the false ones.
func _get_mode() -> Mode:
	if _night:
		return Mode.NIGHT
	if _hypoxia >= false_event_hypoxia:
		return Mode.FALSE
	return Mode.QUIET


func _next_wait() -> float:
	if _mode == Mode.FALSE:
		return randf_range(false_min_wait_time, false_max_wait_time)
	return randf_range(min_wait_time, max_wait_time) * lerpf(1.0, intense_wait_scale, intensity)


func _play_event() -> void:
	var is_false := _mode == Mode.FALSE
	var at: Vector3
	if _player_inside:
		at = _hull_point.call()
		_emitter.stream = hull_sounds.pick_random()
		_emitter.volume_db = hull_volume_db
		_emitter.unit_size = hull_unit_size
		_emitter.max_distance = hull_max_distance
	else:
		var found := false
		for i in SOURCE_TRIES:
			at = _random_surface_point(is_false)
			if not _near_hull.call(at, HULL_CLEARANCE):
				found = true
				break
		# Better no noise than one from inside the ship.
		if not found:
			return
		_emitter.stream = surface_sounds.pick_random()
		_emitter.volume_db = surface_volume_db
		_emitter.unit_size = surface_unit_size
		_emitter.max_distance = surface_max_distance

	# A false event is in the player's head: inside the helmet, not muffled.
	_emitter.bus = AudioBuses.SUIT if is_false else AudioBuses.WORLD
	_emitter.global_position = at
	_emitter.play()
	event_played.emit(_player_inside, at)


## A random point on the ground around the listener, at the distance for the
## kind of event, lifted by SOURCE_HEIGHT.
func _random_surface_point(is_false: bool) -> Vector3:
	var listener := get_viewport().get_camera_3d().global_position
	var angle := randf_range(0.0, TAU)
	var distance := randf_range(false_near, false_far)
	if not is_false:
		distance = randf_range(surface_near, surface_far)
		distance *= lerpf(1.0, intense_distance_scale, intensity)
	var at := listener + Vector3(cos(angle), 0.0, sin(angle)) * distance
	var ground: float = _height_at.call(at.x, at.z)
	at.y = ground + SOURCE_HEIGHT
	return at
