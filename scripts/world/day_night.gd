class_name DayNight
extends Node3D
## Owns the time of day. Moves the sun across the sky, fades its light out
## through dusk and in through dawn, and darkens the ambient light at night.
## The sun stays enabled below the horizon with no energy, so the sky shader
## still knows where it is and keeps the planet lit.

signal night_started
signal day_started

## Seconds from sunrise to sunset.
@export var day_length: float = 240.0
## Seconds from sunset to sunrise.
@export var night_length: float = 180.0
## Seconds the sunlight takes to fade in after sunrise and out before sunset.
## Both fades are part of the day.
@export var transition_time: float = 20.0
## Where in the day a run starts: 0 is sunrise, 0.5 is noon, 1 is sunset.
@export_range(0.0, 1.0) var start_day_fraction: float = 0.25
## Height of the sun at noon. Below 90 it never passes overhead, which keeps
## the shadows long.
@export_range(5.0, 85.0) var noon_elevation_degrees: float = 55.0
@export var sun_energy: float = 2.0
@export var day_ambient_energy: float = 0.25
@export var night_ambient_energy: float = 0.08

## Seconds since the last sunrise. Night starts at day_length.
var time: float = 0.0
var is_night: bool = false
## 1 in full daylight, 0 at night, in between during dusk and dawn.
var daylight: float = 1.0

@onready var _sun: DirectionalLight3D = $Sun
@onready var _world_environment: WorldEnvironment = $WorldEnvironment


func _ready() -> void:
	time = day_length * start_day_fraction
	_apply()


func _process(delta: float) -> void:
	time = fmod(time + delta, day_length + night_length)
	var was_night := is_night
	_apply()
	if is_night and not was_night:
		night_started.emit()
	elif was_night and not is_night:
		day_started.emit()


## Jumps to a time of day, in seconds since sunrise.
func set_time(value: float) -> void:
	time = fposmod(value, day_length + night_length)
	_apply()


## How much of the current day or night is left, from 1 at its start to 0 at
## its end.
func get_phase_remaining() -> float:
	if is_night:
		return 1.0 - (time - day_length) / night_length
	return 1.0 - time / day_length


func _apply() -> void:
	is_night = time >= day_length
	if is_night:
		daylight = 0.0
	else:
		daylight = clampf(minf(time, day_length - time) / transition_time, 0.0, 1.0)

	# Half a turn above the horizon during the day, the other half below it at
	# night. The sun rises at +X and sets at -X, leaning toward +Z.
	var angle := PI * time / day_length
	if is_night:
		angle = PI + PI * (time - day_length) / night_length
	var elevation := deg_to_rad(noon_elevation_degrees)
	var to_sun := Vector3(cos(angle), sin(angle) * sin(elevation), sin(angle) * cos(elevation))
	_sun.global_basis = Basis.looking_at(-to_sun)
	_sun.light_energy = sun_energy * daylight
	_sun.shadow_enabled = daylight > 0.0

	_world_environment.environment.ambient_light_energy = lerpf(
		night_ambient_energy,
		day_ambient_energy,
		daylight
	)
