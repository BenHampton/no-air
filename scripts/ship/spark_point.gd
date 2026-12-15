class_name SparkPoint
extends Node3D
## A live fault in the wreck: at random intervals it throws a short burst of
## sparks along its local +Z, with a flash of light and an electrical fizz.
## It does nothing once the ship has no power.

## Emitted at the start of each burst.
signal sparked

## The shortest and longest wait between bursts, in seconds.
@export var min_wait_time: float = 2.5
@export var max_wait_time: float = 9.0
## The chance that a burst is followed almost at once by another.
@export_range(0.0, 1.0) var stutter_chance: float = 0.3
## The shortest and longest wait before that second burst, in seconds.
@export var stutter_min_time: float = 0.08
@export var stutter_max_time: float = 0.3
## Energy of the flash at the start of a burst, and the seconds it takes to
## fade out.
@export var flash_energy: float = 1.6
@export var flash_time: float = 0.14
## The fizz played with a burst is picked from these at random.
@export var sounds: Array[AudioStream] = []
## The lowest and highest pitch a fizz is played at.
@export var min_pitch: float = 0.85
@export var max_pitch: float = 1.25
## Whether this fault also buzzes quietly all the time it has power.
@export var buzzes: bool = false

var _wait_time: float = 0.0
var _flash_left: float = 0.0

@onready var _sparks: CPUParticles3D = $Sparks
@onready var _flash: OmniLight3D = $Flash
@onready var _fizz: AudioStreamPlayer3D = $Fizz
@onready var _buzz: AudioStreamPlayer3D = $Buzz


func _ready() -> void:
	assert(min_wait_time > 0.0 and max_wait_time >= min_wait_time, "wait times must be positive")
	assert(flash_time > 0.0, "flash_time must be positive")
	_wait_time = randf_range(min_wait_time, max_wait_time)
	_flash.light_energy = 0.0
	if buzzes:
		_buzz.play()


func _process(delta: float) -> void:
	_flash_left = maxf(_flash_left - delta, 0.0)
	_flash.light_energy = flash_energy * _flash_left / flash_time

	_wait_time -= delta
	if _wait_time <= 0.0:
		_burst()


## Turns the fault on or off with the ship's power. Off stops the sparks, the
## flash and the sounds at once.
func set_powered(powered: bool) -> void:
	set_process(powered)
	if powered:
		_wait_time = randf_range(min_wait_time, max_wait_time)
		if buzzes:
			_buzz.play()
		return

	_sparks.emitting = false
	_flash_left = 0.0
	_flash.light_energy = 0.0
	_fizz.stop()
	_buzz.stop()


func _burst() -> void:
	if randf() < stutter_chance:
		_wait_time = randf_range(stutter_min_time, stutter_max_time)
	else:
		_wait_time = randf_range(min_wait_time, max_wait_time)

	_sparks.restart()
	_flash_left = flash_time
	_flash.light_energy = flash_energy
	if not sounds.is_empty():
		_fizz.stream = sounds.pick_random()
		_fizz.pitch_scale = randf_range(min_pitch, max_pitch)
		_fizz.play()
	sparked.emit()
