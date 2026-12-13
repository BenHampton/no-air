extends Node3D
## Runs the survival loop for the player. Suit air refills while breathing
## ship air and drains everywhere else; suit warmth drains in the cold of the
## night and refills in a powered ship or in daylight. Running out of either
## restarts the scene. The flashlight recharges in a powered ship. Also tells
## the ship, the HUD and the other systems what the state of the run is.

const REPAIR_COUNT: int = 5
const SUFFOCATED_MESSAGE: String = "You ran out of air"
const FROZEN_MESSAGE: String = "You froze to death"
const HANDS_FULL_MESSAGE: String = "Your hands are full"

@export_group("Suit")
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

@export_group("Hypoxia and stress")
## Suit air at which hypoxia starts.
@export var hypoxia_onset: float = 0.35
## Suit air at which hypoxia is at its strongest.
@export var hypoxia_full: float = 0.1
## Stress starts once suit air or warmth falls below this.
@export var stress_onset: float = 0.5
## How fast stress follows its target, per second.
@export var stress_rate: float = 1.5

var suit_air: float = 1.0
var suit_warmth: float = 1.0
## Repairs done so far, from 0 up to REPAIR_COUNT.
var repairs_completed: int = 0
## From 0 with enough suit air up to 1 when it has almost run out.
var hypoxia: float = 0.0
## From 0 (calm) to 1, following low suit air or warmth with a short lag.
var stress: float = 0.0

var _dead: bool = false
var _conditions := GameConditions.new()

@onready var _player: Player = $Player
@onready var _ship: Ship = $Ship
@onready var _surface: Surface = $Surface
@onready var _hud: Hud = $Hud
@onready var _day_night: DayNight = $DayNight
@onready var _terrain: Terrain = $Terrain
@onready var _night_events: NightEvents = $NightEvents
@onready var _creature_glimpses: CreatureGlimpses = $CreatureGlimpses


func _ready() -> void:
	_wire()
	_hud.fade_in()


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

	hypoxia = clampf(inverse_lerp(hypoxia_onset, hypoxia_full, suit_air), 0.0, 1.0)
	var stress_target := clampf(1.0 - minf(suit_air, suit_warmth) / stress_onset, 0.0, 1.0)
	stress = lerpf(stress, stress_target, 1.0 - exp(-stress_rate * delta))

	_push_conditions(inside, night)

	if suit_air == 0.0:
		_die(SUFFOCATED_MESSAGE)
	elif suit_warmth == 0.0:
		_die(FROZEN_MESSAGE)


## Every signal connection and one-off setup call between the scenes in Main.
func _wire() -> void:
	_player.interactor.target_changed.connect(_hud.set_prompt)
	_player.carried_changed.connect(_on_player_carried_changed)
	_night_events.setup(_ship.random_hull_point, _terrain.get_height)
	_creature_glimpses.setup(_terrain.get_height)
	_surface.setup(_terrain.get_height)


## Refills the shared conditions and tells every system that follows the state
## of the run about it. Called every frame.
func _push_conditions(inside: bool, night: bool) -> void:
	_conditions.night = night
	_conditions.daylight = _day_night.daylight
	_conditions.phase_remaining = _day_night.get_phase_remaining()
	_conditions.inside = inside
	_conditions.player_position = _player.global_position
	_conditions.suit_air = suit_air
	_conditions.suit_warmth = suit_warmth
	_conditions.hypoxia = hypoxia
	_conditions.stress = stress
	_conditions.repairs_completed = repairs_completed
	_conditions.carried_id = _player.carried.item_id if _player.carried else &""
	_conditions.flashlight_on = _player.flashlight.visible
	_conditions.generator_running = _ship.generator.running
	_conditions.generator_charge = _ship.generator.charge
	_conditions.ship_air = _ship.air

	_hud.set_suit_air(suit_air)
	_hud.set_suit_warmth(suit_warmth)
	_hud.set_hypoxia(hypoxia)
	_player.flashlight.charging = inside and _ship.generator.running
	_hud.set_flashlight_battery(_player.flashlight.battery)
	_ship.set_clock(night, _conditions.phase_remaining)
	_surface.set_conditions(_conditions)
	_night_events.set_conditions(night, inside)
	_creature_glimpses.set_conditions(night, not inside, _conditions.flashlight_on)


func _on_player_carried_changed(item: Carryable) -> void:
	if item:
		_hud.set_carried(item.display_name, item.use_text)
	else:
		_hud.set_carried("", "")


## For the pick_up_requested signal of every Carryable in the game.
func _on_item_pick_up_requested(item: Carryable) -> void:
	if not _player.pick_up(item):
		_hud.show_message(HANDS_FULL_MESSAGE)


## Coroutine: fades out with the cause of death, then restarts the scene.
func _die(message: String) -> void:
	_dead = true
	_player.set_controls_enabled(false)
	await _hud.fade_out(message)
	get_tree().reload_current_scene()
