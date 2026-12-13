class_name Player
extends CharacterBody3D
## First-person movement and the one item carried in the hand. Exposes the
## flashlight so Main can read its state and charge it, the interactor so
## Main can wire it to the HUD, and the suit audio so Main can tell it the
## state of the run.

signal carried_changed(item: Carryable)

## How far in front of the player a dropped item is put down.
const DROP_DISTANCE: float = 1.0
## Gap kept between a dropped item and a wall in front of the player.
const DROP_WALL_MARGIN: float = 0.3
## How far below eye height to look for ground to put a dropped item on.
const DROP_REACH: float = 4.0

@export var walk_speed: float = 3.5
@export var sprint_speed: float = 5.5
@export var acceleration: float = 20.0
@export var air_acceleration: float = 3.0
@export var jump_velocity: float = 2.0

## The item in the hand, or null. Changed through pick_up(), take_carried()
## and drop_carried().
var carried: Carryable

var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")

@onready var interactor: Interactor = $Head/Camera/Interactor
@onready var flashlight: Flashlight = $Head/Camera/Flashlight
@onready var suit_audio: VitalsAudio = $SuitAudio
@onready var _head: Node3D = $Head
@onready var _hold_point: Node3D = $Head/Camera/HoldPoint


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= _gravity * delta
	elif Input.is_action_just_pressed("jump"):
		velocity.y = jump_velocity

	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := (global_basis * Vector3(input.x, 0.0, input.y)).normalized()
	var speed := sprint_speed if Input.is_action_pressed("sprint") else walk_speed
	var step := (acceleration if is_on_floor() else air_acceleration) * delta

	var horizontal := Vector2(velocity.x, velocity.z)
	horizontal = horizontal.move_toward(Vector2(direction.x, direction.z) * speed, step)
	velocity.x = horizontal.x
	velocity.z = horizontal.y

	move_and_slide()


func _unhandled_input(event: InputEvent) -> void:
	if not carried:
		return

	if event.is_action_pressed("drop"):
		drop_carried()
	elif event.is_action_pressed("use_item"):
		carried.use()


## Takes an item into the hand. Returns false, and leaves the item where it
## is, if the hand is already full.
func pick_up(item: Carryable) -> bool:
	if carried:
		return false

	carried = item
	item.hold(_hold_point)
	carried_changed.emit(item)
	return true


## Empties the hand without putting the item down and returns what was in it,
## or null. The item is still held; the caller consumes or releases it.
func take_carried() -> Carryable:
	var item := carried
	if item:
		carried = null
		carried_changed.emit(null)
	return item


## Puts the carried item down on the ground in front of the player, short of
## any wall, or at the player's feet if there is no ground there.
func drop_carried() -> void:
	if not carried:
		return

	var item := take_carried()
	item.release(Transform3D(Basis(Vector3.UP, global_rotation.y), _find_drop_position()))


## Turns movement, looking around, interacting, dropping, using the carried
## item and switching the flashlight on or off together. A player without
## controls stays where they are.
func set_controls_enabled(enabled: bool) -> void:
	set_physics_process(enabled)
	set_process_unhandled_input(enabled)
	_head.set_process_unhandled_input(enabled)
	interactor.set_interaction_enabled(enabled)
	flashlight.set_process_unhandled_input(enabled)
	if not enabled:
		velocity = Vector3.ZERO


func _find_drop_position() -> Vector3:
	var space := get_world_3d().direct_space_state
	var eye := _head.global_position
	# The body only turns about the vertical, so this is level.
	var forward := -global_basis.z

	var ahead := PhysicsRayQueryParameters3D.create(
		eye,
		eye + forward * (DROP_DISTANCE + DROP_WALL_MARGIN)
	)
	ahead.exclude = [get_rid()]
	var wall := space.intersect_ray(ahead)
	var distance := DROP_DISTANCE
	if wall:
		var wall_position: Vector3 = wall.position
		distance = maxf(eye.distance_to(wall_position) - DROP_WALL_MARGIN, 0.0)

	var above := eye + forward * distance
	var down := PhysicsRayQueryParameters3D.create(above, above + Vector3.DOWN * DROP_REACH)
	down.exclude = [get_rid()]
	var ground := space.intersect_ray(down)
	if ground:
		var ground_position: Vector3 = ground.position
		return ground_position

	return global_position
