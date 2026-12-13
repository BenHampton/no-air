class_name DishAlignment
extends RepairPoint
## The dish alignment repair: turn the dish here, check the signal reading in
## the cockpit, and repeat until the relay locks. Progress within the repair
## starts again with each run.

signal reading_changed(text: String)

const READING_FORMAT: String = "SIGNAL %d%%"
const LOCKED_TEXT: String = "RELAY LOCKED"

## How many turns, each followed by a reading, complete the repair.
@export var turns_required: int = 3
## The part of the antenna that turns.
@export var dish: Node3D
@export var turn_degrees: float = 25.0
## Seconds the dish takes to make one turn.
@export var turn_time: float = 1.5
## Shown when the dish is turned again before the last turn has been read.
@export var unread_text: String = "Check the signal reading in the cockpit first"

var _turns: int = 0
var _awaiting_reading: bool = false
var _dish_yaw: float = 0.0
var _turn_tween: Tween


func _ready() -> void:
	super()
	assert(dish != null, "DishAlignment needs its dish assigned")
	_dish_yaw = dish.rotation.y


func interact() -> void:
	if state != State.ACTIVE:
		return

	if night_only and not _night:
		refused.emit(day_text)
		return

	if _awaiting_reading:
		refused.emit(unread_text)
		return

	_turns += 1
	_awaiting_reading = true
	_dish_yaw += deg_to_rad(turn_degrees)

	if _turn_tween:
		_turn_tween.kill()
	_turn_tween = create_tween()
	_turn_tween.tween_property(dish, "rotation:y", _dish_yaw, turn_time)


## Takes the reading for the last turn and reports it through reading_changed.
## Does nothing unless the dish has been turned since the last reading.
func read_signal() -> void:
	if state != State.ACTIVE or not _awaiting_reading:
		return

	_awaiting_reading = false
	if _turns < turns_required:
		reading_changed.emit(READING_FORMAT % roundi(100.0 * _turns / turns_required))
		return

	reading_changed.emit(LOCKED_TEXT)
	completed.emit(repair_index)
