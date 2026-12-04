extends Node3D

const PITCH_LIMIT: float = deg_to_rad(89.0)
const BOB_MIN_SPEED: float = 0.2
const BOB_RETURN_RATE: float = 8.0

## Radians of rotation per pixel of mouse movement.
@export var mouse_sensitivity: float = 0.0025
@export var bob_enabled: bool = true
## Peak vertical offset in metres; the horizontal sway is half of this.
@export var bob_amplitude: float = 0.025
## Radians of bob phase per metre travelled (2.0 is about 1.1 bobs per second at walk speed).
@export var bob_frequency: float = 2.0

var _bob_phase: float = 0.0

@onready var _body: CharacterBody3D = get_parent() as CharacterBody3D
@onready var _camera: Camera3D = $Camera
@onready var _camera_rest: Vector3 = _camera.position


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	var captured := Input.mouse_mode == Input.MOUSE_MODE_CAPTURED

	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseButton and not captured:
		var click := event as InputEventMouseButton
		if click.pressed and click.button_index == MOUSE_BUTTON_LEFT:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and captured:
		# screen_relative is not scaled by the window stretch mode, so the
		# sensitivity feels the same at every resolution.
		var motion := (event as InputEventMouseMotion).screen_relative
		_body.rotate_y(-motion.x * mouse_sensitivity)
		rotation.x = clampf(rotation.x - motion.y * mouse_sensitivity, -PITCH_LIMIT, PITCH_LIMIT)


func _process(delta: float) -> void:
	var target := _camera_rest
	var speed := Vector2(_body.velocity.x, _body.velocity.z).length()

	if bob_enabled and _body.is_on_floor() and speed > BOB_MIN_SPEED:
		# The sway runs at half the vertical rate, so one full phase cycle is 2 * TAU.
		_bob_phase = fmod(_bob_phase + speed * bob_frequency * delta, TAU * 2.0)
		target.y += sin(_bob_phase) * bob_amplitude
		target.x += sin(_bob_phase * 0.5) * bob_amplitude * 0.5

	# Frame-rate independent easing, both into the bob and back to rest.
	_camera.position = _camera.position.lerp(target, 1.0 - exp(-BOB_RETURN_RATE * delta))
