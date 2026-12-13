class_name Generator
extends Node3D
## The hand-pumped air generator. Each interact adds charge, charge decays all
## the time, and at zero the generator stalls until it is pumped back up past
## restart_charge. It decays faster with every repair done, and once its power
## cell has been pulled it is dead for good.

signal cell_removed

@export var charge_per_press: float = 0.04
## Seconds for a full charge to decay to empty.
@export var decay_time: float = 90.0
## A stalled generator starts producing air again once charge reaches this.
@export var restart_charge: float = 0.2
@export var start_charge: float = 0.6
## What each completed repair multiplies the decay time by.
@export var wear_decay_scale: float = 0.85

var prompt: String = "Pump"
var charge: float = 0.0
var running: bool = true
var has_cell: bool = true

## Fraction of decay_time left after wear.
var _wear: float = 1.0
var _press_tween: Tween

@onready var _button: Node3D = $Button
@onready var _button_rest_y: float = _button.position.y
@onready var _gauge: Node3D = $GaugePivot
@onready var _gauge_material: StandardMaterial3D = ($GaugePivot/Gauge as MeshInstance3D).material_override


func _ready() -> void:
	charge = start_charge


func _process(delta: float) -> void:
	charge = maxf(charge - delta / (decay_time * _wear), 0.0)
	if charge == 0.0:
		running = false

	# A scale of exactly zero makes the transform singular.
	_gauge.scale.x = maxf(charge, 0.001)
	var colour := Color.RED.lerp(Color.GREEN, charge) if running else Color.RED
	_gauge_material.albedo_color = colour
	_gauge_material.emission = colour


func interact() -> void:
	if not has_cell:
		return

	charge = minf(charge + charge_per_press, 1.0)
	if charge >= restart_charge:
		running = true

	if _press_tween:
		_press_tween.kill()
	_press_tween = create_tween()
	_press_tween.tween_property(_button, "position:y", _button_rest_y - 0.04, 0.04)
	_press_tween.tween_property(_button, "position:y", _button_rest_y, 0.08)


## Makes charge decay faster for the number of repairs done so far.
func set_wear(repairs: int) -> void:
	_wear = pow(wear_decay_scale, repairs)


## Takes the power cell out. The generator stalls and cannot be pumped again.
func remove_cell() -> void:
	has_cell = false
	running = false
	charge = 0.0
	prompt = ""
	cell_removed.emit()
