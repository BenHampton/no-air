class_name RepairPoint
extends StaticBody3D
## A place where one of the repairs is done by bringing the right part to it.
## It waits until the repairs before it are done, and shows its `Installed`
## child once its own is. It only reports; Main counts the repairs.

signal completed(index: int)
signal refused(message: String)

enum State { WAITING, ACTIVE, DONE }

## Which repair this is, counting from 0, in the order they have to be done.
@export var repair_index: int = 0
## The item_id of the part to carry here. Empty if nothing is needed.
@export var required_item: StringName = &""
## Whether the repair can only be done at night.
@export var night_only: bool = false
@export var prompt_text: String = "Install part"
## Shown when the player has not brought the part.
@export var missing_text: String = "You need the part for this"
## Shown when a night-only repair is tried by day.
@export var day_text: String = "This can only be done after dark"

var prompt: String = ""
var state: State = State.WAITING

var _night: bool = false
var _carried_id: StringName = &""

@onready var _installed: Node3D = $Installed


func _ready() -> void:
	_installed.visible = false


func set_conditions(conditions: GameConditions) -> void:
	_night = conditions.night
	_carried_id = conditions.carried_id

	if conditions.repairs_completed > repair_index:
		state = State.DONE
	elif conditions.repairs_completed == repair_index:
		state = State.ACTIVE
	else:
		state = State.WAITING

	prompt = prompt_text if state == State.ACTIVE else ""
	_installed.visible = state == State.DONE


func interact() -> void:
	if state != State.ACTIVE:
		return

	if night_only and not _night:
		refused.emit(day_text)
	elif required_item != &"" and _carried_id != required_item:
		refused.emit(missing_text)
	else:
		completed.emit(repair_index)
