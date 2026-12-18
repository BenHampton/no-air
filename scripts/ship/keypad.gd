class_name Keypad
extends StaticBody3D
## The keypad beside the lab door. Using it asks for the on-screen keypad;
## whoever shows that passes each key press and the finished code back. The
## right code unlocks it for good. It only reports: Sections opens the door.

signal used
signal unlocked

const PROMPT_TEXT: String = "Use keypad"
const LOCKED_COLOR := Color(1.0, 0.15, 0.1)
const UNLOCKED_COLOR := Color(0.2, 1.0, 0.3)

@export var code: String = "7719"

## What `interact` would do, for the interactor.
var prompt: String = PROMPT_TEXT
var is_unlocked: bool = false

var _screen_material: StandardMaterial3D

# The model is swapped for an imported scene, so its parts are reached by path.
@onready var _screen: MeshInstance3D = $Model/Keypad/Screen
@onready var _beep: AudioStreamPlayer3D = $Beep
@onready var _deny: AudioStreamPlayer3D = $Deny
@onready var _accept: AudioStreamPlayer3D = $Accept


func _ready() -> void:
	_screen_material = _screen.get_active_material(0).duplicate()
	_screen.material_override = _screen_material
	_show_state()


func interact() -> void:
	if not is_unlocked:
		used.emit()


## Sounds one key press.
func press_key() -> void:
	_beep.play()


## Checks a finished code. Returns whether it was right, which unlocks the
## keypad; a wrong one only sounds the refusal.
func try_code(entry: String) -> bool:
	if is_unlocked:
		return true

	if entry != code:
		_deny.play()
		return false

	_accept.play()
	_set_unlocked()
	unlocked.emit()
	return true


## Unlocks the keypad with no sound and no signal, for a run saved after the
## code was entered.
func restore_unlocked() -> void:
	_set_unlocked()


func _set_unlocked() -> void:
	is_unlocked = true
	prompt = ""
	_show_state()


func _show_state() -> void:
	var color := UNLOCKED_COLOR if is_unlocked else LOCKED_COLOR
	_screen_material.albedo_color = color
	_screen_material.emission = color
