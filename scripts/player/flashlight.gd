extends SpotLight3D
## Hand flashlight on the camera, switched on and off with `flashlight`.
## It is hidden in the scene, so each run starts with it off. It sits slightly
## off the camera's origin: a spot light exactly at the camera lights nothing
## in the Forward+ renderer.


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("flashlight"):
		visible = not visible
