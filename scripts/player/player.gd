class_name Player
extends CharacterBody3D
## First-person movement. Exposes the flashlight so Main can read its state
## and charge it, and the interactor so Main can wire it to the HUD.

@export var walk_speed: float = 3.5
@export var sprint_speed: float = 5.5
@export var acceleration: float = 20.0
@export var air_acceleration: float = 3.0
@export var jump_velocity: float = 2.0

var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")

@onready var interactor: Interactor = $Head/Camera/Interactor
@onready var flashlight: Flashlight = $Head/Camera/Flashlight
@onready var _head: Node3D = $Head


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


## Turns movement, looking around, interacting and switching the flashlight
## on or off together. A player without controls stays where they are.
func set_controls_enabled(enabled: bool) -> void:
	set_physics_process(enabled)
	_head.set_process_unhandled_input(enabled)
	interactor.set_interaction_enabled(enabled)
	flashlight.set_process_unhandled_input(enabled)
	if not enabled:
		velocity = Vector3.ZERO
