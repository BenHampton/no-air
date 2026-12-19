class_name SectionDoor
extends Node3D
## The door of one of the sealed aft sections: a frame that is always solid, a
## leaf and a blocker that fills the opening until the door opens. It opens
## once and stays open, and the open leaf is solid where it comes to rest,
## from the moment the player is clear of it. A door with a required_item
## opens for whoever uses it carrying that; any other door only opens when
## Sections tells it to. Sections calls set_conditions() every frame.

signal opened(id: StringName)
signal refused(message: String)

const SHUT_COLOR := Color(1.0, 0.15, 0.1)
# Dim amber: green would read as safe.
const OPEN_COLOR := Color(0.9, 0.55, 0.15)

## The section behind this door: one of the ids in Sections.
@export var section_id: StringName = &""
## The item_id of what forces this door. Empty for a door that is opened from
## somewhere else.
@export var required_item: StringName = &""
@export var prompt_text: String = "Open door"
## Shown when the door is used and stays shut.
@export var shut_text: String = "It will not open"
## The leaf's hinge is on the door's local -X, so a positive angle swings it
## towards the door's front (its local -Z), out into the corridor, and a
## negative one towards its back, into the room.
@export var open_angle_degrees: float = 92.0
## Seconds the leaf takes to swing open.
@export var swing_time: float = 1.4
## How far the player's centre has to be from the open leaf, in metres, before
## the leaf turns solid: the player's radius and a margin.
@export var leaf_clearance: float = 0.5
## Played while the leaf swings.
@export var open_sound: AudioStream

## What `interact` would do, for the interactor.
var prompt: String = ""
var is_open: bool = false

var _carried_id: StringName = &""
## Whether the leaf has stopped and is waiting for the player to be clear of
## it before it turns solid.
var _leaf_waiting: bool = false
var _status_material: StandardMaterial3D

# The model is an imported scene, so its parts can only be reached by path.
@onready var _leaf: Node3D = $Model/SectionDoor/Leaf
@onready var _status_light: MeshInstance3D = $Model/SectionDoor/StatusLight
@onready var _blocker_shape: CollisionShape3D = $Blocker/Collision
# Hinged where the leaf is. Matches the position of Leaf in the model.
@onready var _open_leaf: StaticBody3D = $OpenLeaf
@onready var _open_leaf_shape: CollisionShape3D = $OpenLeaf/Collision
@onready var _open_leaf_box: BoxShape3D = _open_leaf_shape.shape
@onready var _open_sound: AudioStreamPlayer3D = $OpenSound
@onready var _air_rush: AudioStreamPlayer3D = $AirRush


func _ready() -> void:
	# The material is shared by every door; each needs its own colour.
	_status_material = _status_light.get_active_material(0).duplicate()
	_status_light.material_override = _status_material
	_open_sound.stream = open_sound
	_show_state()


func set_conditions(conditions: GameConditions) -> void:
	_carried_id = conditions.carried_id
	if _leaf_waiting and _is_leaf_clear(conditions.player_position):
		_leaf_waiting = false
		_open_leaf_shape.disabled = false


func interact() -> void:
	if is_open:
		return

	if required_item != &"" and _carried_id == required_item:
		open()
	else:
		refused.emit(shut_text)


## Opens the door for good and lets the player through at once. With instant
## set the leaf is put in place without the swing, the sounds or the `opened`
## signal, for a door that was already open when the run was saved.
func open(instant: bool = false) -> void:
	if is_open:
		return

	is_open = true
	_blocker_shape.disabled = true
	_show_state()

	var angle := deg_to_rad(open_angle_degrees)
	_open_leaf.rotation.y = angle
	if instant:
		_leaf.rotation.y = angle
		_leaf_waiting = true
		return

	_open_sound.play()
	_air_rush.play()
	var tween := create_tween()
	tween.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_leaf, "rotation:y", angle, swing_time)
	# The leaf only becomes solid once it has stopped and the player is clear
	# of it, so it never sweeps through or closes on whoever opened it.
	tween.tween_callback(_on_swing_finished)
	opened.emit(section_id)


## Whether a world-space point at the player's feet is far enough from the
## open leaf, measured on the floor.
func _is_leaf_clear(player_position: Vector3) -> bool:
	var local := _open_leaf_shape.to_local(player_position)
	var half := _open_leaf_box.size * 0.5
	var outside := Vector2(
		maxf(absf(local.x) - half.x, 0.0),
		maxf(absf(local.z) - half.z, 0.0)
	)
	return outside.length() > leaf_clearance


func _on_swing_finished() -> void:
	_leaf_waiting = true


func _show_state() -> void:
	prompt = "" if is_open else prompt_text
	var color := OPEN_COLOR if is_open else SHUT_COLOR
	_status_material.albedo_color = color
	_status_material.emission = color
