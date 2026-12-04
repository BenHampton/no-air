extends RayCast3D
## Finds the interactable under the crosshair and triggers it on `interact`.
## An interactable is any node with an `interact()` method and a `prompt`
## string; the ray may hit one of its children.

signal target_changed(prompt: String)

var _target: Node


func _ready() -> void:
	add_exception(owner as CollisionObject3D)


func _physics_process(_delta: float) -> void:
	var target := _find_interactable()
	if target != _target:
		_target = target
		target_changed.emit(str(target.get("prompt")) if target else "")


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") and _target:
		_target.call("interact")


func _find_interactable() -> Node:
	var node := get_collider() as Node
	while node and not node.has_method("interact"):
		node = node.get_parent()
	return node
