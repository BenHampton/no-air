class_name Airlock
extends Node3D
## The chamber between the main bay and the outside, with a door at each end.
## Using the closed door shuts the open one, pumps the chamber down or up and
## then opens the other, so only one door is ever open. The chamber counts as
## pressurised only while it is open to the bay. It runs on its own power and
## never looks at the generator.

signal cycle_finished(pressurised: bool)

enum State { PRESSURISED, VACUUM, CLOSING, CYCLING }

const CYCLE_PROMPT: String = "Cycle airlock"
const CYCLING_PROMPT: String = "Cycling..."
const OPEN_COLOR := Color(0.2, 1.0, 0.3)
const CYCLING_COLOR := Color(1.0, 0.65, 0.1)
const LOCKED_COLOR := Color(1.0, 0.15, 0.1)

## Seconds the chamber takes to pump down or up.
@export var cycle_time: float = 4.0
## How far the middle of the player has to be from a door's opening before
## the door shuts: a little more than the radius of the player's body.
@export var doorway_clearance: float = 0.4

var state: State = State.PRESSURISED
## Air in the chamber, from 0.0 (vacuum) to 1.0.
var pressure: float = 1.0
## Whether the chamber can be breathed in. False from the moment the inner
## door shuts to pump down until the chamber has been pumped back up.
var pressurised: bool = true

## Which way the current cycle is going.
var _pressurising: bool = false
var _cycle_elapsed: float = 0.0
var _player_position := Vector3.ZERO

@onready var _inner_door: AirlockDoor = $InnerDoor
@onready var _outer_door: AirlockDoor = $OuterDoor
@onready var _gauge: Node3D = $PressureGaugePivot
@onready var _cycle_sound: AudioStreamPlayer3D = $CycleSound


func _ready() -> void:
	assert(cycle_time > 0.0, "cycle_time must be positive")
	_inner_door.used.connect(_on_door_used.bind(_inner_door))
	_outer_door.used.connect(_on_door_used.bind(_outer_door))
	_inner_door.open(true)
	_show_state()


func _process(delta: float) -> void:
	match state:
		State.CLOSING:
			var open_door := _outer_door if _pressurising else _inner_door
			if open_door.is_clear_of(_player_position, doorway_clearance):
				_start_cycle(open_door)
		State.CYCLING:
			_cycle_elapsed = minf(_cycle_elapsed + delta, cycle_time)
			var progress := _cycle_elapsed / cycle_time
			pressure = progress if _pressurising else 1.0 - progress
			if _cycle_elapsed == cycle_time:
				_finish_cycle()

	# A scale of exactly zero makes the transform singular.
	_gauge.scale.y = maxf(pressure, 0.001)


## Where the player's feet are, in the airlock's local space. Set by Ship
## every frame; a door waits to close while the player stands in it.
func set_player_position(local: Vector3) -> void:
	_player_position = local


func _start_cycle(open_door: AirlockDoor) -> void:
	open_door.close()
	state = State.CYCLING
	pressurised = false
	_cycle_elapsed = 0.0
	_cycle_sound.play()


func _finish_cycle() -> void:
	state = State.PRESSURISED if _pressurising else State.VACUUM
	pressurised = _pressurising
	if _pressurising:
		_inner_door.open()
	else:
		_outer_door.open()
	_show_state()
	cycle_finished.emit(pressurised)


## Sets both doors' prompts and status lights for the current state.
func _show_state() -> void:
	for door: AirlockDoor in [_inner_door, _outer_door]:
		if state == State.CLOSING or state == State.CYCLING:
			door.prompt = CYCLING_PROMPT
			door.set_status(CYCLING_COLOR)
		elif door.is_open:
			door.prompt = ""
			door.set_status(OPEN_COLOR)
		else:
			door.prompt = CYCLE_PROMPT
			door.set_status(LOCKED_COLOR)


func _on_door_used(door: AirlockDoor) -> void:
	if door.is_open or state == State.CLOSING or state == State.CYCLING:
		return

	# The closed door is the outer one exactly when the chamber has air in it.
	_pressurising = state == State.VACUUM
	state = State.CLOSING
	_show_state()
