class_name Generator
extends Node3D
## The hand-pumped air generator. Each interact adds charge, charge decays all
## the time, and at zero the generator stalls until it is pumped back up past
## restart_charge. It decays faster with every repair done and while it feeds
## the engineering section, and once its power cell has been pulled it is dead
## for good. Its gauge, lamps, hum and alarm
## all follow the charge.

signal cell_removed

const EMPTY_COLOR := Color.RED
const FULL_COLOR := Color.GREEN
const UNPOWERED_COLOR := Color.BLACK
## How far the button sinks when pressed, and the seconds it takes to go down
## and to come back up.
const BUTTON_TRAVEL: float = 0.04
const BUTTON_DOWN_TIME: float = 0.04
const BUTTON_UP_TIME: float = 0.08
## Seconds for the alarm lamp to go on and off once.
const ALARM_BLINK_TIME: float = 0.6

@export var charge_per_press: float = 0.04
## Seconds for a full charge to decay to empty.
@export var decay_time: float = 90.0
## A stalled generator starts producing air again once charge reaches this.
@export var restart_charge: float = 0.2
@export var start_charge: float = 0.6
## What each completed repair multiplies the decay time by.
@export var wear_decay_scale: float = 0.85
## What feeding the engineering section multiplies the decay time by.
@export var section_decay_scale: float = 0.85
## Below this charge the alarm lamp blinks and the alarm sounds.
@export var alarm_charge: float = 0.25

@export_group("Audio")
## Pitch of the hum at no charge and at full charge.
@export var hum_min_pitch: float = 0.6
@export var hum_max_pitch: float = 1.1
## Volume of the hum in dB at no charge and at full charge.
@export var hum_min_volume_db: float = -16.0
@export var hum_max_volume_db: float = -8.0
## How fast the hum's pitch follows the charge, per second.
@export var hum_pitch_rate: float = 4.0

var prompt: String = "Pump"
var charge: float = 0.0
var running: bool = true
var has_cell: bool = true

## Fraction of decay_time left after wear.
var _wear: float = 1.0
## Fraction of decay_time left by the engineering section's load.
var _section_load: float = 1.0
var _press_tween: Tween
var _alarm_blink: float = 0.0
var _button_material: StandardMaterial3D
var _status_material: StandardMaterial3D
var _alarm_material: StandardMaterial3D
var _alarm_energy: float = 0.0

# The model is an imported scene, so its parts can only be reached by path.
@onready var _button: MeshInstance3D = $Model/AirGenerator/Button
@onready var _button_rest_y: float = _button.position.y
@onready var _gauge_fill: MeshInstance3D = $Model/AirGenerator/GaugeFill
@onready var _status_light: MeshInstance3D = $Model/AirGenerator/StatusLight
@onready var _alarm_light: MeshInstance3D = $Model/AirGenerator/AlarmLight
@onready var _hum: AudioStreamPlayer3D = $Hum
@onready var _alarm: AudioStreamPlayer3D = $Alarm
@onready var _pump: AudioStreamPlayer3D = $Pump


func _ready() -> void:
	charge = start_charge

	# The imported materials are shared between the parts; each part that
	# changes needs its own.
	_button_material = _own_material(_button)
	_status_material = _own_material(_status_light)
	_alarm_material = _own_material(_alarm_light)
	_alarm_energy = _alarm_material.emission_energy_multiplier
	_hum.pitch_scale = lerpf(hum_min_pitch, hum_max_pitch, charge)


func _process(delta: float) -> void:
	charge = maxf(charge - delta / (decay_time * _wear * _section_load), 0.0)
	if charge == 0.0:
		running = false

	_update_lamps(delta)
	_update_audio(delta)


func interact() -> void:
	if not has_cell:
		return

	charge = minf(charge + charge_per_press, 1.0)
	if charge >= restart_charge:
		running = true

	_pump.play()
	if _press_tween:
		_press_tween.kill()
	_press_tween = create_tween()
	_press_tween.tween_property(
		_button,
		"position:y",
		_button_rest_y - BUTTON_TRAVEL,
		BUTTON_DOWN_TIME
	)
	_press_tween.tween_property(_button, "position:y", _button_rest_y, BUTTON_UP_TIME)


## Makes charge decay faster for the number of repairs done so far.
func set_wear(repairs: int) -> void:
	_wear = pow(wear_decay_scale, repairs)


## Makes charge decay faster while the engineering section is on the supply,
## on top of the wear.
func set_section_load(loaded: bool) -> void:
	_section_load = section_decay_scale if loaded else 1.0


## Takes the power cell out. The generator stalls and cannot be pumped again.
func remove_cell() -> void:
	has_cell = false
	running = false
	charge = 0.0
	prompt = ""
	_button_material.emission_enabled = false
	cell_removed.emit()


func _own_material(part: MeshInstance3D) -> StandardMaterial3D:
	var material: StandardMaterial3D = part.get_active_material(0).duplicate()
	part.material_override = material
	return material


## The gauge bar, the status lamp and the alarm lamp.
func _update_lamps(delta: float) -> void:
	# A scale of exactly zero makes the transform singular.
	_gauge_fill.scale.y = maxf(charge, 0.001)

	var status := UNPOWERED_COLOR
	if has_cell:
		status = EMPTY_COLOR.lerp(FULL_COLOR, charge) if running else EMPTY_COLOR
	_status_material.albedo_color = status
	_status_material.emission = status

	var lit := false
	if has_cell and charge < alarm_charge:
		_alarm_blink = fmod(_alarm_blink + delta, ALARM_BLINK_TIME)
		lit = _alarm_blink < ALARM_BLINK_TIME * 0.5
	_alarm_material.emission_energy_multiplier = _alarm_energy if lit else 0.0


## The hum plays while the generator runs and the alarm while it runs low; a
## stalled or dead generator is silent.
func _update_audio(delta: float) -> void:
	var humming := running and has_cell
	var alarming := humming and charge < alarm_charge

	if humming:
		var pitch := lerpf(hum_min_pitch, hum_max_pitch, charge)
		var weight := 1.0 - exp(-hum_pitch_rate * delta)
		_hum.pitch_scale = lerpf(_hum.pitch_scale, pitch, weight)
		_hum.volume_db = lerpf(hum_min_volume_db, hum_max_volume_db, charge)
		if not _hum.playing:
			_hum.play()
	elif _hum.playing:
		_hum.stop()

	if alarming and not _alarm.playing:
		_alarm.play()
	elif not alarming and _alarm.playing:
		_alarm.stop()
