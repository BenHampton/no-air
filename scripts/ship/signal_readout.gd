class_name SignalReadout
extends StaticBody3D
## The wall display in the cockpit that shows the relay signal. Reading it is
## one half of each step of the dish alignment; the ship's owner passes the
## request on and sets the text that comes back.

signal read_requested

const PROMPT_TEXT: String = "Read signal"

var prompt: String = ""

var _active: bool = false

@onready var _reading: Label3D = $Reading


## Whether there is a signal to read. An inactive readout cannot be used.
func set_active(active: bool) -> void:
	_active = active
	prompt = PROMPT_TEXT if active else ""


func set_reading(text: String) -> void:
	_reading.text = text


func interact() -> void:
	if _active:
		read_requested.emit()
