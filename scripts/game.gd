extends Node3D
## Runs the air loop for the player: suit air refills while breathing ship air
## and drains everywhere else. Running out restarts the scene.

## Seconds for a full suit to empty.
@export var suit_drain_time: float = 75.0
## Seconds for an empty suit to refill inside a ship that has air.
@export var suit_refill_time: float = 10.0

var suit_air: float = 1.0

var _dead: bool = false

@onready var _player: CharacterBody3D = $Player
@onready var _ship: Ship = $Ship
@onready var _hud: Hud = $Hud


func _ready() -> void:
	$Player/Head/Camera/Interactor.target_changed.connect(_hud.set_prompt)


func _process(delta: float) -> void:
	if _dead:
		return

	# Offset up from the feet so standing on the floor counts as inside.
	var inside := _ship.contains(_player.global_position + Vector3.UP)
	if inside and _ship.air > 0.0:
		suit_air = minf(suit_air + delta / suit_refill_time, 1.0)
	else:
		suit_air = maxf(suit_air - delta / suit_drain_time, 0.0)

	_hud.set_suit_air(suit_air)
	if suit_air == 0.0:
		_die()


func _die() -> void:
	_dead = true
	_player.set_physics_process(false)
	await _hud.fade_out("You ran out of air")
	get_tree().reload_current_scene()
