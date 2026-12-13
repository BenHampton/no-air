class_name NightEvents
extends Node3D
## Plays positional noises at random intervals during the night: bangs and
## scrapes at a random point on the hull while the player is inside the ship,
## and noises out on the surface around the player while they are outside.
## Main calls setup() once and set_conditions() every frame.

signal event_played(on_hull: bool, at: Vector3)

## Height of a surface noise above the ground, so the terrain does not muffle it.
const SOURCE_HEIGHT: float = 1.0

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

var _hull_point: Callable
var _height_at: Callable
var _night: bool = false
var _player_inside: bool = false
var _countdown: float = 0.0

@onready var _emitter: AudioStreamPlayer3D = $Emitter


func _process(delta: float) -> void:
	if not _night:
		# A fresh wait starts with each night, so nothing fires right at sunset.
		_countdown = 0.0
		return
	if _countdown <= 0.0:
		_countdown = _next_wait()
		return

	_countdown -= delta
	if _countdown <= 0.0:
		_play_event()


## hull_point is called as hull_point() and must return a random world-space
## point on the ship's hull. height_at is called as height_at(x: float,
## z: float) and must return the ground height at that world position.
func setup(hull_point: Callable, height_at: Callable) -> void:
	_hull_point = hull_point
	_height_at = height_at


func set_conditions(conditions: GameConditions) -> void:
	_night = conditions.night
	_player_inside = conditions.inside


func _next_wait() -> float:
	return randf_range(min_wait_time, max_wait_time) * lerpf(1.0, intense_wait_scale, intensity)


func _play_event() -> void:
	var at: Vector3
	if _player_inside:
		at = _hull_point.call()
		_emitter.stream = hull_sounds.pick_random()
		_emitter.volume_db = hull_volume_db
		_emitter.unit_size = hull_unit_size
		_emitter.max_distance = hull_max_distance
	else:
		var listener := get_viewport().get_camera_3d().global_position
		var angle := randf_range(0.0, TAU)
		var distance := randf_range(surface_near, surface_far)
		distance *= lerpf(1.0, intense_distance_scale, intensity)
		at = listener + Vector3(cos(angle), 0.0, sin(angle)) * distance
		var ground: float = _height_at.call(at.x, at.z)
		at.y = ground + SOURCE_HEIGHT
		_emitter.stream = surface_sounds.pick_random()
		_emitter.volume_db = surface_volume_db
		_emitter.unit_size = surface_unit_size
		_emitter.max_distance = surface_max_distance

	_emitter.global_position = at
	_emitter.play()
	event_played.emit(_player_inside, at)
