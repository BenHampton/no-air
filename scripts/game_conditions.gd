class_name GameConditions
extends RefCounted
## The state of the run that other systems react to. Main refills one instance
## every frame and passes it down through set_conditions(); consumers read it
## and never write to it.

var night: bool = false
## 1 in full daylight, 0 at night, in between during dusk and dawn.
var daylight: float = 1.0
## How much of the current day or night is left, from 1 down to 0.
var phase_remaining: float = 1.0
## Whether the player is in the ship's breathable interior.
var inside: bool = true
## World space, at the player's feet.
var player_position := Vector3.ZERO
var suit_air: float = 1.0
var suit_warmth: float = 1.0
## From 0 with enough suit air up to 1 when it has almost run out.
var hypoxia: float = 0.0
## From 0 (calm) to 1, following low suit air or warmth with a short lag.
var stress: float = 0.0
## From 0 up to Main's REPAIR_COUNT.
var repairs_completed: int = 0
## Empty while the player carries nothing.
var carried_id: StringName = &""
var flashlight_on: bool = false
var generator_running: bool = true
var generator_charge: float = 0.0
var ship_air: float = 1.0
