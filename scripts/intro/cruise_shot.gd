class_name CruiseShot
extends IntroShot
## The intro's opening shot: the Kestrel on its way down to the moon, small
## against the giant, with nothing wrong. The radio check-in plays over it.

## Where the ship's middle is at the cut, in the shot's space.
@export var ship_start := Vector3(16.0, 3.0, -46.0)
@export var ship_velocity := Vector3(-3.2, -0.25, 0.6)
## How much of the ship's sideways travel the camera turns to follow.
@export_range(0.0, 1.0) var camera_follow: float = 0.5

@onready var _ship: Node3D = $Ship


func animate(time: float) -> void:
	_ship.position = ship_start + ship_velocity * time
	var target := _ship.position * Vector3(camera_follow, 1.0, 1.0)
	_camera.look_at(to_global(target), global_basis.y)
