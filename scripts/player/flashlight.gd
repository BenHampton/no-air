class_name Flashlight
extends SpotLight3D
## Hand flashlight on the camera, switched on and off with `flashlight`.
## It runs on a battery that drains while the light is on and recharges while
## `charging` is set. The beam dims and flickers when the battery is low and
## the light goes out when it is empty.
## It is hidden in the scene, so each run starts with it off. It sits slightly
## off the camera's origin: a spot light exactly at the camera lights nothing
## in the Forward+ renderer.

## Below this battery level the beam dims and flickers.
const LOW_BATTERY: float = 0.2
## Beam brightness at an almost empty battery, as a fraction of full.
const MIN_BRIGHTNESS: float = 0.35
## Beam brightness during a flicker, as a fraction of the current brightness.
const FLICKER_BRIGHTNESS: float = 0.3
## Average flickers per second at an almost empty battery.
const FLICKER_RATE: float = 6.0

## Seconds of light from a full battery.
@export var drain_time: float = 120.0
## Seconds to recharge an empty battery.
@export var recharge_time: float = 20.0

## From 1 (full) down to 0 (empty).
var battery: float = 1.0
## Set by the parent scene while the player is somewhere the battery recharges.
var charging: bool = false

@onready var _full_energy: float = light_energy


func _process(delta: float) -> void:
	if charging:
		battery = minf(battery + delta / recharge_time, 1.0)
	elif visible:
		battery = maxf(battery - delta / drain_time, 0.0)
		if battery == 0.0:
			visible = false

	var level := clampf(battery / LOW_BATTERY, 0.0, 1.0)
	var brightness := lerpf(MIN_BRIGHTNESS, 1.0, level)
	if randf() < (1.0 - level) * FLICKER_RATE * delta:
		brightness *= FLICKER_BRIGHTNESS
	light_energy = _full_energy * brightness


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("flashlight"):
		visible = not visible and battery > 0.0
