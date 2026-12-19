class_name Keypad
extends StaticBody3D
## The keypad beside the lab door. It is dead, with a dark screen, until
## Sections tells it the aft bus has power. Using it then asks for the
## on-screen keypad; whoever shows that passes each key press and the finished
## code back. The right code unlocks it for good. It only reports: Sections
## opens the door.

## Emitted when the on-screen keypad is asked for, with the number of digits
## in the code.
signal used(code_length: int)
signal unlocked
signal refused(message: String)

const PROMPT_TEXT: String = "Enter code"
const LOCKED_COLOR := Color(1.0, 0.15, 0.1)
# Dim amber: green would read as safe.
const UNLOCKED_COLOR := Color(0.9, 0.55, 0.15)
const DEAD_COLOR := Color(0.02, 0.02, 0.02)

@export var code: String = "7719"
## Shown when the keypad is used before it has power.
@export var dead_text: String = "The keypad is dead."

## What `interact` would do, for the interactor.
var prompt: String = PROMPT_TEXT
var is_unlocked: bool = false
## Whether the aft bus feeds the keypad.
var powered: bool = false

var _screen_material: StandardMaterial3D

# The model is an imported scene, so its parts can only be reached by path.
@onready var _screen: MeshInstance3D = $Model/Keypad/Screen
@onready var _beep: AudioStreamPlayer3D = $Beep
@onready var _deny: AudioStreamPlayer3D = $Deny
@onready var _accept: AudioStreamPlayer3D = $Accept


func _ready() -> void:
	_screen_material = _screen.get_active_material(0).duplicate()
	_screen.material_override = _screen_material
	_show_state()


func interact() -> void:
	if is_unlocked:
		return

	if powered:
		used.emit(code.length())
	else:
		refused.emit(dead_text)


## Lights the screen and lets the keypad take a code, or the reverse.
func set_powered(value: bool) -> void:
	powered = value
	_show_state()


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
	var color := DEAD_COLOR
	if is_unlocked:
		color = UNLOCKED_COLOR
	elif powered:
		color = LOCKED_COLOR
	_screen_material.albedo_color = color
	_screen_material.emission = color
