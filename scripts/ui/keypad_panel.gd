class_name KeypadPanel
extends CanvasLayer
## The on-screen keypad of the lab door: ten digit buttons that are clicked or
## typed (each button's shortcut is its number key), a display and a way out.
## It reports each key press and each finished code and is told whether the
## code was refused. It owns no game state and pauses nothing; the `pause`
## action closes it before the pause menu sees it, which needs this node to be
## after PauseMenu in the tree.

signal key_pressed
signal code_entered(code: String)
signal closed

const EMPTY_SLOT: String = "_"
const SLOT_SEPARATOR: String = " "
const DENIED_TEXT: String = "DENIED"

var _entry: String = ""
## How many digits make a code. Set by open().
var _code_length: int = 0

@onready var _display: Label = %Display
@onready var _digits: Array[Button] = [
	%Digit0,
	%Digit1,
	%Digit2,
	%Digit3,
	%Digit4,
	%Digit5,
	%Digit6,
	%Digit7,
	%Digit8,
	%Digit9,
]
@onready var _clear: Button = %ClearButton
@onready var _close: Button = %CloseButton


func _ready() -> void:
	for digit in _digits.size():
		_digits[digit].pressed.connect(_on_digit_pressed.bind(digit))
	_clear.pressed.connect(_on_clear_pressed)
	_close.pressed.connect(close)
	visible = false


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("pause"):
		close()
		get_viewport().set_input_as_handled()


## Shows the keypad, empty, for a code of that many digits.
func open(code_length: int) -> void:
	_code_length = code_length
	_entry = ""
	_show_entry()
	visible = true


func close() -> void:
	if not visible:
		return

	visible = false
	closed.emit()


## Clears the code just entered and shows that it was refused.
func deny() -> void:
	_entry = ""
	_display.text = DENIED_TEXT


func _show_entry() -> void:
	var slots: PackedStringArray = []
	for i in _code_length:
		slots.append(_entry[i] if i < _entry.length() else EMPTY_SLOT)
	_display.text = SLOT_SEPARATOR.join(slots)


func _on_digit_pressed(digit: int) -> void:
	_entry += str(digit)
	_show_entry()
	key_pressed.emit()
	if _entry.length() == _code_length:
		code_entered.emit(_entry)


func _on_clear_pressed() -> void:
	_entry = ""
	_show_entry()
