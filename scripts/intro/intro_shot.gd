class_name IntroShot
extends Node3D
## One camera set-up of the crash intro. CrashIntro shows one shot at a time
## and calls animate() every frame with the seconds since the cut to it, so a
## shot is posed from the time alone and plays the same on every run.

## Seconds the shot stays on screen.
@export var duration: float = 8.0
## Whether the camera is outside the ship, in vacuum, where nothing is heard
## but what comes through the hull.
@export var exterior: bool = true
## Whether the cockpit's master alarm sounds during the shot.
@export var alarm: bool = false
## Level of the hull rumble during the shot.
@export var rumble_db: float = -16.0

@onready var _camera: Camera3D = $Camera


## Shows the shot and cuts the view to its camera.
func start() -> void:
	visible = true
	_camera.make_current()
	_begin()
	animate(0.0)


func stop() -> void:
	visible = false


## Poses everything in the shot for `time` seconds after the cut.
func animate(_time: float) -> void:
	pass


## How much air is left to carry sound where the camera is, from 1 to 0.
func get_air() -> float:
	return 0.0 if exterior else 1.0


## How far `time` is through the `length` seconds that begin at `from`, from
## 0 to 1.
static func progress(time: float, from: float, length: float) -> float:
	return clampf((time - from) / length, 0.0, 1.0)


## A small offset that wanders with time, for a shaken camera. `amount` is its
## rough size in metres.
static func shake(time: float, amount: float) -> Vector3:
	# Two sines per axis at rates with no common period; the numbers only
	# have to look irregular.
	return amount * Vector3(
		sin(time * 31.0) + 0.5 * sin(time * 53.0 + 1.3),
		sin(time * 37.0 + 2.1) + 0.5 * sin(time * 61.0 + 0.4),
		0.0
	)


## Called by start() before the first animate(): rewinds whatever animate()
## triggers once.
func _begin() -> void:
	pass
