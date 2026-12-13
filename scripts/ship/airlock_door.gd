class_name AirlockDoor
extends Node3D
## One pressure door of the airlock: a frame that is always solid, a leaf that
## swings towards the door's front (its local -Z) and a blocker that fills the
## opening while the door is closed. Looking at any part of it and interacting
## emits `used`; the airlock decides what that does.

signal used

## Half the size of the opening on the door's local X and Z. Matches
## Blocker/Collision.
const OPENING_HALF_WIDTH: float = 0.5
const OPENING_HALF_DEPTH: float = 0.15

@export var open_angle_degrees: float = 105.0
## Seconds the leaf takes to swing open or shut.
@export var swing_time: float = 0.6

## What `interact` would do, for the interactor. Set by Airlock.
var prompt: String = ""
var is_open: bool = false

var _swing_tween: Tween
var _status_material: StandardMaterial3D

# The model is an imported scene, so its parts can only be reached by path.
@onready var _leaf: Node3D = $Model/AirlockDoor/Leaf
@onready var _status_light: MeshInstance3D = $Model/AirlockDoor/StatusLight
@onready var _blocker_shape: CollisionShape3D = $Blocker/Collision
@onready var _sound: AudioStreamPlayer3D = $Sound


func _ready() -> void:
	# The imported material is shared by every door; each needs its own colour.
	_status_material = _status_light.get_active_material(0).duplicate()
	_status_light.material_override = _status_material


func interact() -> void:
	used.emit()


## Swings the leaf open and lets the player through at once. With instant set
## the leaf is put in place without the swing or the sound.
func open(instant: bool = false) -> void:
	is_open = true
	_blocker_shape.set_deferred("disabled", true)
	_swing_to(deg_to_rad(open_angle_degrees), instant)


## Blocks the opening at once and swings the leaf shut.
func close() -> void:
	is_open = false
	_blocker_shape.set_deferred("disabled", false)
	_swing_to(0.0, false)


func set_status(color: Color) -> void:
	_status_material.albedo_color = color
	_status_material.emission = color


## Whether a body of the given radius standing at a point, in the space of the
## door's parent, is clear of the opening, so that closing the door would not
## trap it.
func is_clear_of(point: Vector3, radius: float) -> bool:
	var local := transform.affine_inverse() * point
	var gap := Vector2(
		maxf(absf(local.x) - OPENING_HALF_WIDTH, 0.0),
		maxf(absf(local.z) - OPENING_HALF_DEPTH, 0.0)
	)
	return gap.length() >= radius


func _swing_to(angle: float, instant: bool) -> void:
	if _swing_tween:
		_swing_tween.kill()
	if instant:
		_leaf.rotation.y = angle
		return

	_sound.play()
	_swing_tween = create_tween()
	_swing_tween.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_swing_tween.tween_property(_leaf, "rotation:y", angle, swing_time)
