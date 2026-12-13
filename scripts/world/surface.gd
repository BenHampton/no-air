class_name Surface
extends Node3D
## Everything on the moon's surface that the run depends on: the repair sites,
## the parts to carry and the heat sources. Re-emits what its children report
## so that Main only has to wire this node.

signal repair_completed(index: int)
signal refused(message: String)
signal reading_changed(text: String)


## height_at is `func(x: float, z: float) -> float` and returns the ground
## height at a world position.
func setup(_height_at: Callable) -> void:
	pass


func set_conditions(_conditions: GameConditions) -> void:
	pass


## Whether a world-space point is close enough to a heat source to hold warmth.
func is_warm_at(_point: Vector3) -> bool:
	return false


## Takes a signal reading for the dish alignment. The result arrives through
## reading_changed.
func read_signal() -> void:
	pass


## Puts the sites in the state they have after that many repairs, for a run
## restored from a checkpoint.
func apply_progress(_repairs: int, _tank_used: bool) -> void:
	pass
