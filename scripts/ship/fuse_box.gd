class_name FuseBox
extends StaticBody3D
## The corridor fuse box that feeds the engineering door. It needs the spare
## fuse fitted, and then reroutes power to the door, once, while the generator
## runs; its lever goes up and stays up. It only reports: Sections opens the
## door and Main takes the fuse out of the hand. Sections calls
## set_conditions() every frame.

signal fuse_fitted
signal rerouted
signal refused(message: String)

## The item_id of the spare fuse.
const FUSE_ID: StringName = &"fuse"
const FIT_PROMPT: String = "Fit fuse"
const REROUTE_PROMPT: String = "Reroute power"
const BLOWN_COLOR := Color(1.0, 0.15, 0.1)
const READY_COLOR := Color(1.0, 0.65, 0.1)
const LIVE_COLOR := Color(0.2, 1.0, 0.3)

## Shown when power is rerouted without a good fuse in the box.
@export var blown_text: String = "The fuse is blown."
## Shown when power is rerouted while the generator is stalled.
@export var no_power_text: String = "No power to reroute."
## How far the lever turns about its pivot from off, hanging down, to on.
@export var lever_on_degrees: float = 70.0
## Seconds the lever takes to go over.
@export var lever_time: float = 0.25

## What `interact` would do, for the interactor.
var prompt: String = ""
## Whether the spare fuse is in the box.
var fitted: bool = false
## Whether power has been rerouted to the door.
var live: bool = false

var _carried_id: StringName = &""
var _generator_running: bool = true
var _status_material: StandardMaterial3D

# The model is an imported scene, so its parts can only be reached by path.
@onready var _status_light: MeshInstance3D = $Model/FuseBox/StatusLight
@onready var _lever: Node3D = $Model/FuseBox/Lever
@onready var _installed: Node3D = $Installed
@onready var _power_up: AudioStreamPlayer3D = $PowerUp


func _ready() -> void:
	_status_material = _status_light.get_active_material(0).duplicate()
	_status_light.material_override = _status_material
	_show_state()


func set_conditions(conditions: GameConditions) -> void:
	_carried_id = conditions.carried_id
	_generator_running = conditions.generator_running
	_update_prompt()


func interact() -> void:
	if live:
		return

	if not fitted:
		if _carried_id == FUSE_ID:
			fitted = true
			_show_state()
			fuse_fitted.emit()
		else:
			refused.emit(blown_text)
	elif not _generator_running:
		refused.emit(no_power_text)
	else:
		live = true
		_show_state()
		var tween := create_tween()
		tween.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tween.tween_property(_lever, "rotation:x", deg_to_rad(lever_on_degrees), lever_time)
		_power_up.play()
		rerouted.emit()


## Puts the box in the state it had when the run was saved, with no sound and
## no signals.
func restore(saved_fitted: bool, saved_live: bool) -> void:
	fitted = saved_fitted or saved_live
	live = saved_live
	_lever.rotation.x = deg_to_rad(lever_on_degrees) if live else 0.0
	_show_state()


func _show_state() -> void:
	_installed.visible = fitted
	var color := BLOWN_COLOR
	if live:
		color = LIVE_COLOR
	elif fitted:
		color = READY_COLOR
	_status_material.albedo_color = color
	_status_material.emission = color
	_update_prompt()


func _update_prompt() -> void:
	if live:
		prompt = ""
	elif not fitted and _carried_id == FUSE_ID:
		prompt = FIT_PROMPT
	else:
		prompt = REROUTE_PROMPT
