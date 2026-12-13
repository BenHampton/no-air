class_name Interactor
extends RayCast3D
## Finds the interactable under the crosshair and triggers it on `interact`.
## An interactable is any node with an `interact()` method and a `prompt`
## string; the ray may hit one of its children. An interactable with an empty
## prompt shows nothing but can still be triggered.

## Emitted when the target changes and when the target's prompt text changes.
## The prompt is empty when there is no target.
signal target_changed(prompt: String)

var _target: Node
var _prompt: String = ""


func _ready() -> void:
	add_exception(owner as CollisionObject3D)


func _physics_process(_delta: float) -> void:
	var target := _find_interactable()
	var prompt := str(target.get("prompt")) if target else ""
	if target != _target or prompt != _prompt:
		_set_target(target, prompt)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") and _target:
		_target.call("interact")


## Turns looking for and triggering interactables on or off. Turning it off
## drops the current target.
func set_interaction_enabled(enabled: bool) -> void:
	set_physics_process(enabled)
	set_process_unhandled_input(enabled)
	if not enabled and (_target or _prompt):
		_set_target(null, "")


func _set_target(target: Node, prompt: String) -> void:
	_target = target
	_prompt = prompt
	target_changed.emit(prompt)


func _find_interactable() -> Node:
	var node := get_collider() as Node
	while node and not node.has_method("interact"):
		node = node.get_parent()
	return node
