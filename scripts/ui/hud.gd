class_name Hud
extends CanvasLayer

const LOW_AIR: float = 0.25
const LOW_WARMTH: float = 0.25
const LOW_BATTERY: float = 0.2
const FROST_AMOUNT: StringName = &"amount"

@onready var _prompt: Label = $Prompt
@onready var _suit_air: ProgressBar = $SuitAir
@onready var _suit_warmth: ProgressBar = $SuitWarmth
@onready var _flashlight_battery: ProgressBar = $FlashlightBattery
@onready var _frost: ColorRect = $Frost
@onready var _frost_material: ShaderMaterial = _frost.material
@onready var _fade: ColorRect = $Fade
@onready var _message: Label = $Fade/Message


func set_prompt(text: String) -> void:
	_prompt.text = "[E] %s" % text if text else ""


func set_suit_air(value: float) -> void:
	_suit_air.value = value
	_suit_air.modulate = Color.RED if value < LOW_AIR else Color.WHITE


## Also frosts the screen edges over as warmth falls.
func set_suit_warmth(value: float) -> void:
	_suit_warmth.value = value
	_suit_warmth.modulate = Color.RED if value < LOW_WARMTH else Color.WHITE
	_frost_material.set_shader_parameter(FROST_AMOUNT, 1.0 - value)


func set_flashlight_battery(value: float) -> void:
	_flashlight_battery.value = value
	_flashlight_battery.modulate = Color.RED if value < LOW_BATTERY else Color.WHITE


## Fades to black with a message. Await it to continue once the fade is done.
func fade_out(message: String, duration: float = 2.0) -> void:
	_message.text = message
	var tween := create_tween()
	tween.tween_property(_fade, "modulate:a", 1.0, duration)
	tween.tween_interval(1.0)
	await tween.finished
