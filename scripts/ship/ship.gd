class_name Ship
extends Node3D
## Owns the ship's air supply: it refills while the generator runs and drains
## while it is stalled. Interior lights follow the generator's charge.

## The pressurised interior in the ship's local space. Matches Hull/Interior.
const INTERIOR := AABB(Vector3(-5.7, 0.05, -2.7), Vector3(11.4, 2.95, 5.4))
const MIN_LIGHT: float = 0.1

## Seconds for a full ship to empty with the generator stalled.
@export var drain_time: float = 60.0
## Seconds for an empty ship to fill with the generator running.
@export var refill_time: float = 30.0

var air: float = 1.0

@onready var generator: Generator = $Generator
@onready var _air_gauge: Node3D = $AirGaugePivot
@onready var _lights: Array[OmniLight3D] = [$MainBayLight, $CockpitLight]
@onready var _light_energies: Array[float] = [$MainBayLight.light_energy, $CockpitLight.light_energy]


func _process(delta: float) -> void:
	if generator.running:
		air = minf(air + delta / refill_time, 1.0)
	else:
		air = maxf(air - delta / drain_time, 0.0)

	_air_gauge.scale.y = maxf(air, 0.001)
	for i in _lights.size():
		_lights[i].light_energy = _light_energies[i] * lerpf(MIN_LIGHT, 1.0, generator.charge)


## Whether a world-space point is inside the pressurised interior.
func contains(point: Vector3) -> bool:
	return INTERIOR.has_point(to_local(point))
