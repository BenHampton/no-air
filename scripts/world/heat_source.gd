class_name HeatSource
extends Node3D
## A patch of debris that is still warm. Standing close to it holds suit
## warmth where it is; Main asks through warms().

## How far from the node's origin the warmth reaches.
@export var radius: float = 3.0


## Whether a world-space point is close enough to be kept warm.
func warms(point: Vector3) -> bool:
	return global_position.distance_to(point) <= radius
