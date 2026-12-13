class_name Carryable
extends StaticBody3D
## Something the player picks up and carries in one hand: a repair part, the
## oxygen tank, the power cell. It only asks to be picked up; whoever owns the
## player decides whether that happens and then calls hold().

signal pick_up_requested(item: Carryable)
signal refused(message: String)
signal picked_up(item: Carryable)
signal dropped(item: Carryable)
signal used(item: Carryable)

const PROMPT_FORMAT: String = "Pick up %s"

## What repair points and Main know this item by.
@export var item_id: StringName = &""
@export var display_name: String = ""
## What `use_item` does with it, as shown on the HUD. Empty for an item that
## cannot be used from the hand.
@export var use_text: String = ""
## Where the item's origin sits relative to the hold point while carried.
@export var hold_offset := Vector3.ZERO
## While this is not empty the item cannot be picked up and trying shows it.
@export var lock_message: String = ""

var prompt: String = ""
var held: bool = false
## Set for good once the item has been used up or installed.
var consumed: bool = false

var _home: Node
var _meshes: Array[GeometryInstance3D] = []
var _shadow_settings: Array[GeometryInstance3D.ShadowCastingSetting] = []

@onready var _collision: CollisionShape3D = $Collision


func _ready() -> void:
	_home = get_parent()
	_collect_meshes(self)
	_update_prompt()


func interact() -> void:
	if held or consumed:
		return

	if lock_message:
		refused.emit(lock_message)
	else:
		pick_up_requested.emit(self)


## Moves the item into the hand: under point, at hold_offset, with no collision
## and no shadow (the flashlight sits right behind it).
func hold(point: Node3D) -> void:
	if consumed:
		return

	held = true
	reparent(point, false)
	transform = Transform3D(Basis.IDENTITY, hold_offset)
	_collision.disabled = true
	for mesh in _meshes:
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_update_prompt()
	picked_up.emit(self)


## Puts the item back in the world under its original parent. at is in world
## space.
func release(at: Transform3D) -> void:
	if not held:
		return

	_return_home()
	global_transform = at
	_collision.disabled = false
	_update_prompt()
	dropped.emit(self)


func use() -> void:
	if use_text and not consumed:
		used.emit(self)


## Takes the item out of the game for good: hidden, with no collision and no
## prompt. The node stays in the tree under its original parent.
func consume() -> void:
	consumed = true
	if held:
		_return_home()
	visible = false
	_collision.disabled = true
	_update_prompt()


func _return_home() -> void:
	held = false
	reparent(_home, false)
	for i in _meshes.size():
		_meshes[i].cast_shadow = _shadow_settings[i]


func _update_prompt() -> void:
	prompt = "" if held or consumed else PROMPT_FORMAT % display_name


# Includes the meshes inside an instanced model.
func _collect_meshes(node: Node) -> void:
	var mesh := node as GeometryInstance3D
	if mesh:
		_meshes.append(mesh)
		_shadow_settings.append(mesh.cast_shadow)

	for child in node.get_children():
		_collect_meshes(child)
