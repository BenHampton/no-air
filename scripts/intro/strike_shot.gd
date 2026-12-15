class_name StrikeShot
extends IntroShot
## The intro's third shot, outside again: a comet comes in from off screen
## and hits the Kestrel's hull by the cockpit. The comet breaks up and the
## ship is left turning off its heading and shedding plates.

## Emitted once, when the comet hits.
signal struck

@export var strike_time: float = 1.4
## Where the ship's middle is at the cut, in the shot's space.
@export var ship_start := Vector3(6.0, 1.0, -27.0)
@export var ship_velocity := Vector3(-4.2, 0.0, 0.0)
## Extra velocity the hit gives the ship.
@export var knock_velocity := Vector3(0.0, -0.5, -1.2)
## How fast the hit sets the ship turning about each of its axes, in radians
## per second squared.
@export var tumble_rate := Vector3(0.012, 0.045, 0.02)
@export var comet_velocity := Vector3(-34.0, -13.0, -6.0)
@export var flash_energy: float = 30.0
@export var flash_time: float = 0.35
## How much of the ship's sideways travel the camera turns to follow.
@export_range(0.0, 1.0) var camera_follow: float = 0.75

var _struck: bool = false

@onready var _ship: Node3D = $Ship
@onready var _strike_point: Node3D = $Ship/StrikePoint
@onready var _flash: OmniLight3D = $Ship/StrikePoint/Flash
@onready var _flash_core: MeshInstance3D = $Ship/StrikePoint/FlashCore
@onready var _sparks: CPUParticles3D = $Ship/StrikePoint/Sparks
@onready var _plates: CPUParticles3D = $Ship/StrikePoint/Plates
@onready var _trail: CPUParticles3D = $Ship/StrikePoint/Trail
@onready var _ice: CPUParticles3D = $Ship/StrikePoint/Ice
@onready var _comet: Node3D = $Comet
@onready var _comet_tail: CPUParticles3D = $Comet/TailParticles


func _ready() -> void:
	# Nose first, so the tail streams back along the way the comet came.
	_comet.basis = Basis.looking_at(comet_velocity)


func animate(time: float) -> void:
	var since_strike := time - strike_time
	var tumble_time := maxf(since_strike, 0.0)

	_ship.position = ship_start + ship_velocity * time + knock_velocity * tumble_time
	_ship.rotation = tumble_rate * tumble_time * tumble_time

	# The comet is at the strike point at the moment of the strike, and is
	# gone after it.
	var hit_position := ship_start + ship_velocity * strike_time + _strike_point.position
	_comet.position = hit_position + comet_velocity * since_strike
	_comet.visible = since_strike < 0.0
	_comet_tail.emitting = since_strike < 0.0

	var flash := 1.0 - progress(time, strike_time, flash_time) if since_strike >= 0.0 else 0.0
	_flash.light_energy = flash_energy * flash
	_flash_core.scale = Vector3.ONE * maxf(flash, 0.001)
	_flash_core.visible = flash > 0.0

	if since_strike >= 0.0 and not _struck:
		_struck = true
		_sparks.restart()
		_plates.restart()
		_ice.restart()
		_trail.emitting = true
		struck.emit()

	var target := _ship.position * Vector3(camera_follow, 1.0, 1.0)
	_camera.look_at(to_global(target), global_basis.y)


func _begin() -> void:
	_struck = false
	_trail.emitting = false
	_comet_tail.restart()
