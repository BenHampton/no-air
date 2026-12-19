extends Node3D
## Runs the survival loop for the player. Suit air refills while breathing
## ship air and drains everywhere else; suit warmth drains in the cold of the
## night and refills in a powered ship or in daylight. Running out of either
## restarts the scene from the last checkpoint. The flashlight recharges in a
## powered ship. Counts the repairs, saves a checkpoint after each and ends the
## run after the last. Opening one of the ship's sealed sections is saved as
## well. Also tells the ship, the surface, the HUD and the other systems what
## the state of the run is.

const REPAIR_COUNT: int = 5
const SUFFOCATED_MESSAGE: String = "You ran out of air"
const FROZEN_MESSAGE: String = "You froze to death"
const HANDS_FULL_MESSAGE: String = "Your hands are full"
const TANK_USED_MESSAGE: String = "Suit air refilled"
const CELL_NEEDED_MESSAGE: String = "The generator needs this"
const CELL_HEAT_LOCKED_MESSAGE: String = "The pod's cell bay is heat-locked until dark"
## Shown after each repair but the last, by repair index.
const REPAIR_MESSAGES: Array[String] = [
	"Cable connected. The antenna has power.",
	"Dish panel fitted.",
	"Amplifier installed. The relay is only above the horizon at night.",
	"Relay locked. Pickup is on the next night pass. The pod has no power cell.",
]
const REPAIR_MESSAGE_TIME: float = 6.0
const FUSE_FITTED_MESSAGE: String = "Fuse fitted. The aft bus is dead until power is rerouted."
const WRONG_CODE_MESSAGE: String = "Code refused."
## Shown when a sealed section is first opened, by section id.
const SECTION_MESSAGES: Dictionary[StringName, String] = {
	Sections.CREW_QUARTERS: "The frame gives. Cabin air goes past you into the dark.",
	Sections.ENGINEERING: "The door grinds back. The air thins. The generator labours.",
	Sections.LAB: "The bolt draws. The air goes in ahead of you.",
}
## Seconds a section's message stays up: they are longer than a refusal.
const SECTION_MESSAGE_TIME: float = 6.0
## Shown one after the other on the black screen once the pod has its cell.
const ENDING_LINES: Array[String] = [
	"The pod's engine lights. The wreck falls away.",
	"RELAY: Beacon acquired.",
	"RELAY: Pickup confirmed on this pass.",
	"Crew aboard: 2",
]
const ENDING_FADE_TIME: float = 2.0
## Seconds each ending line stays on screen.
const ENDING_LINE_TIME: float = 3.0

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

@export_group("Checkpoint")
## A run restored with a night-only repair next starts no earlier than this
## many seconds before dusk.
@export var night_retry_lead_time: float = 30.0
## If the restored night has fewer seconds left than this, the run starts
## before dusk again instead.
@export var night_retry_min_time: float = 90.0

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
## Whether the one oxygen tank has been used up.
var tank_used: bool = false
## From 0 with enough suit air up to 1 when it has almost run out.
var hypoxia: float = 0.0
## From 0 (calm) to 1, following low suit air or warmth with a short lag.
var stress: float = 0.0

var _dead: bool = false
var _escaped: bool = false
var _conditions := GameConditions.new()

@onready var _player: Player = $Player
@onready var _ship: Ship = $Ship
@onready var _surface: Surface = $Surface
@onready var _hud: Hud = $Hud
@onready var _day_night: DayNight = $DayNight
@onready var _terrain: Terrain = $Terrain
@onready var _night_events: NightEvents = $NightEvents
@onready var _creature_glimpses: CreatureGlimpses = $CreatureGlimpses
@onready var _hypoxia_effects: HypoxiaEffects = $HypoxiaEffects
@onready var _radio: Radio = $Radio
@onready var _keypad_panel: KeypadPanel = $KeypadPanel
@onready var _pause_menu: PauseMenu = $PauseMenu


func _ready() -> void:
	_wire()
	_restore_checkpoint()
	_hud.fade_in()


func _process(delta: float) -> void:
	if _dead or _escaped:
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
	elif night and (inside or not _surface.is_warm_at(_player.global_position)):
		# A heat source outside holds warmth where it is; it does not refill it.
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
	_night_events.setup(_ship.random_hull_point, _terrain.get_height, _is_near_ship)
	_creature_glimpses.setup(_terrain.get_height)
	_surface.setup(_terrain.get_height)

	_surface.pick_up_requested.connect(_on_item_pick_up_requested)
	_surface.refused.connect(_hud.show_message)
	_surface.item_used.connect(_on_item_used)
	_surface.repair_completed.connect(_on_surface_repair_completed)
	_surface.reading_changed.connect(_ship.signal_readout.set_reading)
	_ship.signal_readout.read_requested.connect(_surface.read_signal)
	_ship.power_cell.pick_up_requested.connect(_on_item_pick_up_requested)
	_ship.power_cell.refused.connect(_hud.show_message)
	_ship.terminal.text_opened.connect(_hud.show_text)
	_ship.terminal.text_closed.connect(_hud.hide_text)
	_radio.subtitle_changed.connect(_hud.set_subtitle)

	_ship.sections.pick_up_requested.connect(_on_item_pick_up_requested)
	_ship.sections.item_used.connect(_on_item_used)
	_ship.sections.refused.connect(_hud.show_message)
	_ship.sections.text_opened.connect(_hud.show_text)
	_ship.sections.text_closed.connect(_hud.hide_text)
	_ship.sections.section_opened.connect(_on_section_opened)
	_ship.sections.fuse_fitted.connect(_on_fuse_fitted)
	_ship.sections.keypad_used.connect(_on_keypad_used)
	_keypad_panel.key_pressed.connect(_ship.sections.press_key)
	_keypad_panel.code_entered.connect(_on_keypad_code_entered)
	_keypad_panel.closed.connect(_on_keypad_closed)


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
	_ship.set_conditions(_conditions)
	_ship.power_cell.lock_message = _get_cell_lock_message(night)
	_surface.set_conditions(_conditions)
	_night_events.set_conditions(_conditions)
	_creature_glimpses.set_conditions(_conditions)
	_hypoxia_effects.set_conditions(_conditions)
	_radio.set_conditions(_conditions)
	_player.suit_audio.set_conditions(_conditions)


## Tells what the hand holds to everything that tests it at once, not at the
## next frame: an interact in the same frame as a drop must see the empty hand.
func _on_player_carried_changed(item: Carryable) -> void:
	if item:
		_hud.set_carried(item.display_name, item.use_text)
	else:
		_hud.set_carried("", "")
	_conditions.carried_id = item.item_id if item else &""
	_ship.set_conditions(_conditions)
	_surface.set_conditions(_conditions)


## For the pick_up_requested signal of every Carryable in the game.
func _on_item_pick_up_requested(item: Carryable) -> void:
	if not _player.pick_up(item):
		_hud.show_message(HANDS_FULL_MESSAGE)


## For the item_used signal of the surface and of the ship's sections.
func _on_item_used(item: Carryable) -> void:
	if item.item_id != Sections.OXYGEN_TANK_ID or item != _player.carried:
		return

	suit_air = 1.0
	tank_used = true
	_player.take_carried().consume()
	_hud.show_message(TANK_USED_MESSAGE)


func _on_surface_repair_completed(index: int) -> void:
	if index != repairs_completed or _dead or _escaped:
		return

	# The repair point has checked that the part it needs is the one carried.
	if _surface.repair_points[index].required_item != &"":
		var part := _player.take_carried()
		if part:
			part.consume()

	repairs_completed += 1
	_apply_wear()
	if repairs_completed == REPAIR_COUNT:
		_escape()
		return

	_save_checkpoint()
	_hud.show_message(REPAIR_MESSAGES[index], REPAIR_MESSAGE_TIME)


## A section's door has just opened for the first time. The ship has already
## taken the air it costs.
func _on_section_opened(id: StringName) -> void:
	_save_checkpoint()
	_hud.show_message(SECTION_MESSAGES[id], SECTION_MESSAGE_TIME)


func _on_fuse_fitted() -> void:
	# The fuse box has checked that the fuse is the item carried.
	var fuse := _player.take_carried()
	if fuse:
		fuse.consume()
	_save_checkpoint()
	_hud.show_message(FUSE_FITTED_MESSAGE, SECTION_MESSAGE_TIME)


## The keypad takes the keyboard and the mouse; the run goes on behind it. A
## player without controls stops where they are, so it waits for one in the
## air to land.
func _on_keypad_used(code_length: int) -> void:
	if _dead or _escaped or not _player.is_on_floor():
		return

	_player.set_controls_enabled(false)
	_pause_menu.set_pointer_needed(true)
	_keypad_panel.open(code_length)


func _on_keypad_code_entered(code: String) -> void:
	if _ship.sections.try_code(code):
		_keypad_panel.close()
	else:
		_keypad_panel.deny()
		_hud.show_message(WRONG_CODE_MESSAGE)


func _on_keypad_closed() -> void:
	_pause_menu.set_pointer_needed(false)
	if not _dead and not _escaped:
		_player.set_controls_enabled(true)


func _save_checkpoint() -> void:
	var checkpoint := Checkpoint.new()
	checkpoint.repairs_completed = repairs_completed
	checkpoint.time = _day_night.time
	checkpoint.tank_used = tank_used
	checkpoint.opened_sections = _ship.sections.get_opened()
	checkpoint.fuse_fitted = _ship.sections.is_fuse_fitted()
	checkpoint.save()


## Puts the run back where the saved checkpoint left it, if there is one.
func _restore_checkpoint() -> void:
	var checkpoint := Checkpoint.load_saved()
	if not checkpoint:
		return

	# A run that has done every repair is over and never saved.
	repairs_completed = clampi(checkpoint.repairs_completed, 0, REPAIR_COUNT - 1)
	tank_used = checkpoint.tank_used
	_day_night.set_time(_get_retry_time(checkpoint.time))
	_ship.restore_sections(checkpoint.opened_sections, checkpoint.fuse_fitted)
	# What the run has used up is gone from wherever it was kept.
	_surface.apply_progress(repairs_completed)
	var used: Array[StringName] = []
	for index in repairs_completed:
		var required_item := _surface.repair_points[index].required_item
		if required_item != &"":
			used.append(required_item)
	if tank_used:
		used.append(Sections.OXYGEN_TANK_ID)
	# The box, not the save: a rerouted box has its fuse whatever was saved.
	if _ship.sections.is_fuse_fitted():
		used.append(FuseBox.FUSE_ID)
	for item_id in used:
		_surface.consume_item(item_id)
		_ship.sections.consume_item(item_id)

	_apply_wear()


## The time of day to restart at for a checkpoint saved at that time. With a
## night-only repair next it is moved to shortly before dusk when the saved
## time would mean waiting through the day, or leaves too little of the night.
func _get_retry_time(saved_time: float) -> float:
	if not _surface.repair_points[repairs_completed].night_only:
		return saved_time

	var dusk := _day_night.day_length
	var retry_time := dusk - night_retry_lead_time
	var night_left := dusk + _day_night.night_length - saved_time
	var too_early := saved_time < retry_time
	var too_late := saved_time >= dusk and night_left < night_retry_min_time
	return retry_time if too_early or too_late else saved_time


## Whether a world-space point is over the ship's hull, seen from above, or
## within margin metres of it. Height is ignored.
func _is_near_ship(point: Vector3, margin: float) -> bool:
	var local := _ship.to_local(point)
	local.y = Ship.HULL.get_center().y
	return Ship.HULL.grow(margin).has_point(local)


## Every repair done wears the generator and brings the night closer.
func _apply_wear() -> void:
	_ship.generator.set_wear(repairs_completed)
	var intensity := clampf(float(repairs_completed) / (REPAIR_COUNT - 1), 0.0, 1.0)
	_night_events.intensity = intensity
	_creature_glimpses.intensity = intensity


## Why the power cell cannot be pulled from the generator right now, or an
## empty string if it can. A cell that is already out is never locked.
func _get_cell_lock_message(night: bool) -> String:
	if not _ship.generator.has_cell:
		return ""
	if repairs_completed < REPAIR_COUNT - 1:
		return CELL_NEEDED_MESSAGE
	if not night:
		return CELL_HEAT_LOCKED_MESSAGE
	return ""


## Coroutine: fades out with the cause of death, then restarts the scene.
func _die(message: String) -> void:
	_dead = true
	_keypad_panel.close()
	_player.set_controls_enabled(false)
	await _hud.fade_out(message)
	get_tree().reload_current_scene()


## Coroutine: the launch ending. Fades to black, shows the relay's lines and
## leaves for the main menu.
func _escape() -> void:
	_escaped = true
	_keypad_panel.close()
	Checkpoint.clear()
	_player.set_controls_enabled(false)
	await _hud.fade_out("", ENDING_FADE_TIME)
	for line in ENDING_LINES:
		await _hud.show_fade_text(line, ENDING_LINE_TIME)

	get_tree().change_scene_to_file(ScenePaths.MAIN_MENU)
