class_name Hud
extends CanvasLayer

const LOW_AIR: float = 0.25

@onready var _prompt: Label = $Prompt
@onready var _suit_air: ProgressBar = $SuitAir
@onready var _fade: ColorRect = $Fade
@onready var _message: Label = $Fade/Message


func set_prompt(text: String) -> void:
	_prompt.text = "[E] %s" % text if text else ""


func set_suit_air(value: float) -> void:
	_suit_air.value = value
	_suit_air.modulate = Color.RED if value < LOW_AIR else Color.WHITE


## Fades to black with a message. Await it to continue once the fade is done.
func fade_out(message: String, duration: float = 2.0) -> void:
	_message.text = message
	var tween := create_tween()
	tween.tween_property(_fade, "modulate:a", 1.0, duration)
	tween.tween_interval(1.0)
	await tween.finished
