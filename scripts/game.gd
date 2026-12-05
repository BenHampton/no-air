extends Node3D
## Runs the survival loop for the player. Suit air refills while breathing
## ship air and drains everywhere else; suit warmth drains in the cold of the
## night and refills in a powered ship or in daylight. Running out of either
## restarts the scene. The flashlight recharges in a powered ship. Also tells the ship, the HUD and the night systems what
## the time of day and the player's whereabouts are.

const SUFFOCATED_MESSAGE: String = "You ran out of air"
const FROZEN_MESSAGE: String = "You froze to death"

## Seconds for a full suit to empty.
@export var suit_drain_time: float = 75.0
## Seconds for an empty suit to refill inside a ship that has air.
@export var suit_refill_time: float = 10.0
## Seconds for full warmth to drain outside at night.
@export var warmth_drain_time: float = 40.0
## Seconds for full warmth to drain inside the ship at night with the
## generator stalled.
@export var warmth_ship_drain_time: float = 120.0
## Seconds for warmth to refill from empty.
@export var warmth_refill_time: float = 15.0

var suit_air: float = 1.0
var suit_warmth: float = 1.0

var _dead: bool = false

@onready var _player: Player = $Player
@onready var _ship: Ship = $Ship
@onready var _hud: Hud = $Hud
@onready var _day_night: DayNight = $DayNight
@onready var _terrain: Terrain = $Terrain
@onready var _night_events: NightEvents = $NightEvents
@onready var _creature_glimpses: CreatureGlimpses = $CreatureGlimpses


func _ready() -> void:
	$Player/Head/Camera/Interactor.target_changed.connect(_hud.set_prompt)
	_night_events.setup(_ship.random_hull_point, _terrain.get_height)
	_creature_glimpses.setup(_terrain.get_height)


func _process(delta: float) -> void:
	if _dead:
		return

	# Offset up from the feet so standing on the floor counts as inside.
	var inside := _ship.contains(_player.global_position + Vector3.UP)
	var night := _day_night.is_night

	if inside and _ship.air > 0.0:
		suit_air = minf(suit_air + delta / suit_refill_time, 1.0)
	else:
		suit_air = maxf(suit_air - delta / suit_drain_time, 0.0)

	if (inside and _ship.generator.running) or (not inside and not night):
		suit_warmth = minf(suit_warmth + delta / warmth_refill_time, 1.0)
	elif night:
		var drain_time := warmth_ship_drain_time if inside else warmth_drain_time
		suit_warmth = maxf(suit_warmth - delta / drain_time, 0.0)

	_hud.set_suit_air(suit_air)
	_hud.set_suit_warmth(suit_warmth)
	_player.flashlight.charging = inside and _ship.generator.running
	_hud.set_flashlight_battery(_player.flashlight.battery)
	_ship.set_clock(night, _day_night.get_phase_remaining())
	_night_events.set_conditions(night, inside)
	_creature_glimpses.set_conditions(night, not inside, _player.flashlight.visible)

	if suit_air == 0.0:
		_die(SUFFOCATED_MESSAGE)
	elif suit_warmth == 0.0:
		_die(FROZEN_MESSAGE)


func _die(message: String) -> void:
	_dead = true
	_player.set_physics_process(false)
	await _hud.fade_out(message)
	get_tree().reload_current_scene()
