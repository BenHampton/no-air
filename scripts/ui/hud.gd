class_name Hud
extends CanvasLayer
## Everything drawn over the view: the suit gauges, the interact prompt, the
## carried item, notices, subtitles, the text panel, the frost and hypoxia
## overlays and the fade to black. It owns no game state; Main tells it what
## to show.

const LOW_AIR: float = 0.25
const LOW_WARMTH: float = 0.25
const LOW_BATTERY: float = 0.2
const FROST_AMOUNT: StringName = &"amount"
const HYPOXIA_AMOUNT: StringName = &"amount"
const INTERACT_ACTION: StringName = &"interact"
const DROP_ACTION: StringName = &"drop"
const USE_ACTION: StringName = &"use_item"
const DROP_TEXT: String = "Drop"
## DisplayServer.get_name() in a run without a window.
const HEADLESS_DISPLAY: String = "headless"
## Seconds a notice takes to fade away once its time is up.
const NOTICE_FADE_TIME: float = 0.5
## Seconds the screen stays black after a fade out before fade_out() returns.
const FADE_HOLD_TIME: float = 1.0
## Seconds a line of fade text takes to appear and to disappear.
const FADE_TEXT_TIME: float = 1.0
## Tint of a gauge that is running low, and how fast it pulses, in radians a
## second.
const LOW_COLOR: Color = Color(1.0, 0.36, 0.3)
const LOW_PULSE_SPEED: float = 6.0
const LOW_PULSE_MIN_ALPHA: float = 0.45
## Where the notice sits: at the top of the screen, or, while the text panel
## covers the top, below the panel and the prompt. Offsets from the top of the
## screen and from its centre, in pixels.
const NOTICE_TOP: float = 48.0
const NOTICE_BELOW_TEXT: float = 84.0
const NOTICE_HEIGHT: float = 60.0
## Opacity of the crosshair with nothing to interact with and with a prompt.
const CROSSHAIR_IDLE_ALPHA: float = 0.45
const CROSSHAIR_ACTIVE_ALPHA: float = 1.0

var _notice_tween: Tween
var _fade_tween: Tween
## The gauges that are low now, each a label and its bar.
var _low_gauges: Array[Control] = []

@onready var _hypoxia: ColorRect = $Hypoxia
@onready var _hypoxia_material: ShaderMaterial = _hypoxia.material
@onready var _frost: ColorRect = $Frost
@onready var _frost_material: ShaderMaterial = _frost.material
@onready var _crosshair: Panel = $Crosshair
@onready var _prompt: Label = $Prompt
@onready var _carried: Label = $Carried
@onready var _notice: Label = $Notice
@onready var _subtitle: Label = $Subtitle
@onready var _suit_air: ProgressBar = %SuitAir
@onready var _suit_warmth: ProgressBar = %SuitWarmth
@onready var _flashlight_battery: ProgressBar = %FlashlightBattery
@onready var _text_panel: PanelContainer = $TextPanel
@onready var _text_title: Label = %TextTitle
@onready var _text_body: Label = %TextBody
@onready var _fade: ColorRect = $Fade
@onready var _message: Label = $Fade/Message


## The name of the key bound to an input action, for example "E" for
## `interact`, or an empty string if the action has no key.
static func action_key(action: StringName) -> String:
	for event in InputMap.action_get_events(action):
		var key := event as InputEventKey
		if not key:
			continue

		if key.physical_keycode == KEY_NONE:
			return OS.get_keycode_string(key.keycode)

		# The key at that position on the player's keyboard layout. A headless
		# run has no keyboard to ask and reports an error, so it keeps the
		# position's name on a US layout.
		var code := key.physical_keycode
		if DisplayServer.get_name() != HEADLESS_DISPLAY:
			code = DisplayServer.keyboard_get_keycode_from_physical(code)
		return OS.get_keycode_string(code)

	return ""


func _process(_delta: float) -> void:
	if _low_gauges.is_empty():
		return

	var wave := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.001 * LOW_PULSE_SPEED)
	for gauge in _low_gauges:
		gauge.modulate.a = lerpf(LOW_PULSE_MIN_ALPHA, 1.0, wave)


## Shows what `interact` would do, or nothing for an empty text. The crosshair
## brightens while there is something to interact with.
func set_prompt(text: String) -> void:
	_prompt.text = "[%s] %s" % [action_key(INTERACT_ACTION), text] if text else ""
	_prompt.visible = not text.is_empty()
	_crosshair.modulate.a = CROSSHAIR_ACTIVE_ALPHA if text else CROSSHAIR_IDLE_ALPHA


## Shows the carried item with the keys that drop and use it. An empty
## item_name clears the line; an empty use_text leaves the use key out.
func set_carried(item_name: String, use_text: String) -> void:
	_carried.visible = not item_name.is_empty()
	if item_name.is_empty():
		_carried.text = ""
		return

	var text := "%s\n[%s] %s" % [item_name, action_key(DROP_ACTION), DROP_TEXT]
	if use_text:
		text += "   [%s] %s" % [action_key(USE_ACTION), use_text]
	_carried.text = text


## Shows a notice at the top of the screen for duration seconds. A new notice
## replaces the one on screen.
func show_message(text: String, duration: float = 3.0) -> void:
	_notice.text = text
	_notice.modulate.a = 1.0
	_notice.visible = true

	if _notice_tween:
		_notice_tween.kill()
	_notice_tween = create_tween()
	_notice_tween.tween_interval(duration)
	_notice_tween.tween_property(_notice, "modulate:a", 0.0, NOTICE_FADE_TIME)
	_notice_tween.tween_callback(_notice.hide)


func set_suit_air(value: float) -> void:
	_suit_air.value = value
	_set_low(_suit_air, value < LOW_AIR)


## Also frosts the screen edges over as warmth falls.
func set_suit_warmth(value: float) -> void:
	_suit_warmth.value = value
	_set_low(_suit_warmth, value < LOW_WARMTH)
	_frost_material.set_shader_parameter(FROST_AMOUNT, 1.0 - value)


func set_flashlight_battery(value: float) -> void:
	_flashlight_battery.value = value
	_set_low(_flashlight_battery, value < LOW_BATTERY)


## Darkens the view from the edges inward: 0 is clear, 1 leaves a small patch
## in the middle.
func set_hypoxia(amount: float) -> void:
	_hypoxia_material.set_shader_parameter(HYPOXIA_AMOUNT, clampf(amount, 0.0, 1.0))


## Opens the text panel in the middle of the screen, or replaces what it shows.
func show_text(title: String, body: String) -> void:
	_text_title.text = title
	_text_body.text = body
	_text_panel.visible = true
	_place_notice(true)


func hide_text() -> void:
	_text_panel.visible = false
	_place_notice(false)


func is_text_open() -> bool:
	return _text_panel.visible


## Shows a subtitle above the gauges until it is replaced; an empty text
## clears it.
func set_subtitle(text: String) -> void:
	_subtitle.text = text
	_subtitle.visible = not text.is_empty()


## Coroutine: fades to black with a message and holds for a moment. Await it
## to continue once the screen is black.
func fade_out(message: String, duration: float = 2.0) -> void:
	_message.text = message
	_message.modulate.a = 1.0

	var tween := _restart_fade_tween()
	tween.tween_property(_fade, "modulate:a", 1.0, duration)
	tween.tween_interval(FADE_HOLD_TIME)
	await tween.finished


## Coroutine: starts from black and fades to the view. Await it to continue
## once the view is clear, or call it without await to let it run.
func fade_in(duration: float = 1.0) -> void:
	_message.text = ""
	_fade.modulate.a = 1.0

	var tween := _restart_fade_tween()
	tween.tween_property(_fade, "modulate:a", 0.0, duration)
	await tween.finished


## Coroutine: on the black screen left by fade_out(), fades a line of text in,
## holds it for hold_time seconds and fades it out again.
func show_fade_text(text: String, hold_time: float = 3.0) -> void:
	_message.text = text
	_message.modulate.a = 0.0

	var tween := _restart_fade_tween()
	tween.tween_property(_message, "modulate:a", 1.0, FADE_TEXT_TIME)
	tween.tween_interval(hold_time)
	tween.tween_property(_message, "modulate:a", 0.0, FADE_TEXT_TIME)
	await tween.finished


# Moves the notice out from under the text panel while it is open.
func _place_notice(below_text: bool) -> void:
	var anchor := 0.5 if below_text else 0.0
	var top := NOTICE_BELOW_TEXT if below_text else NOTICE_TOP
	_notice.anchor_top = anchor
	_notice.anchor_bottom = anchor
	_notice.offset_top = top
	_notice.offset_bottom = top + NOTICE_HEIGHT


# Tints a gauge, its label included, and starts or stops its pulse. Does
# nothing unless the state changed, so the pulse is not reset every frame.
func _set_low(bar: ProgressBar, low: bool) -> void:
	var gauge := bar.get_parent() as Control
	if low == _low_gauges.has(gauge):
		return

	if low:
		_low_gauges.append(gauge)
		gauge.modulate = LOW_COLOR
	else:
		_low_gauges.erase(gauge)
		gauge.modulate = Color.WHITE


# Only one fade runs at a time. A coroutine waiting on the fade this replaces
# never resumes.
func _restart_fade_tween() -> Tween:
	if _fade_tween:
		_fade_tween.kill()
	_fade_tween = create_tween()
	return _fade_tween
