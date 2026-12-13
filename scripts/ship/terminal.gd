class_name Terminal
extends StaticBody3D
## The cockpit console the ship computer's log is read on. Entries unlock as
## repairs are done; interacting opens the first unread one, pages through the
## rest and then closes. It also closes when the reader walks away or the
## ship loses power. Reading pauses nothing. Ship calls set_conditions() every
## frame and set_powered() when the power changes.

signal text_opened(title: String, body: String)
signal text_closed

## Filled with the entry's place among the unlocked ones, how many are
## unlocked and its title.
const TITLE_FORMAT: String = "KESTREL COMPUTER %d/%d: %s"
const NEW_PROMPT_FORMAT: String = "Read log (%d new)"
const READ_PROMPT: String = "Read log"
const NEXT_PROMPT: String = "Next"
const CLOSE_PROMPT: String = "Close"
## Seconds for the screen to brighten and dim once while there is something
## new to read.
const SCREEN_PULSE_TIME: float = 1.6
const SCREEN_PULSE_MIN_ENERGY: float = 0.3
const SCREEN_PULSE_MAX_ENERGY: float = 2.0
## Screen brightness once everything has been read.
const SCREEN_IDLE_ENERGY: float = 0.8

## Every log entry, in reading order.
@export var entries: Array[LogEntry] = []
## The log closes once the reader is further than this from the console.
@export var close_distance: float = 2.5

## What `interact` would do, for the interactor. Empty without power.
var prompt: String = ""

var _repairs_completed: int = 0
var _powered: bool = true
## The entry on screen, or null while the log is closed.
var _current: LogEntry
var _read: Dictionary[LogEntry, bool] = {}
var _pulse: float = 0.0
var _screen_material: StandardMaterial3D

# The model is an imported scene, so its parts can only be reached by path.
@onready var _screen: MeshInstance3D = $Model/ControlConsole/Screen


func _ready() -> void:
	_screen_material = _screen.get_active_material(0).duplicate()
	_screen.material_override = _screen_material
	_update_prompt()


func _process(delta: float) -> void:
	if count_unread() == 0:
		_screen_material.emission_energy_multiplier = SCREEN_IDLE_ENERGY
		return

	_pulse = fmod(_pulse + delta / SCREEN_PULSE_TIME, 1.0)
	var level := 0.5 - 0.5 * cos(_pulse * TAU)
	_screen_material.emission_energy_multiplier = lerpf(
		SCREEN_PULSE_MIN_ENERGY,
		SCREEN_PULSE_MAX_ENERGY,
		level
	)


func set_conditions(conditions: GameConditions) -> void:
	_repairs_completed = conditions.repairs_completed
	if _current and global_position.distance_to(conditions.player_position) > close_distance:
		_close()
	_update_prompt()


## Whether the ship has power. Without it the screen is dark, an open log
## closes and nothing can be read.
func set_powered(powered: bool) -> void:
	_powered = powered
	set_process(powered)
	_screen_material.emission_enabled = powered
	if not powered and _current:
		_close()
	_update_prompt()


func interact() -> void:
	if not _powered:
		return

	var unlocked := _get_unlocked()
	if unlocked.is_empty():
		return

	var index := unlocked.find(_current) + 1 if _current else _find_first_unread(unlocked)
	if index >= unlocked.size():
		_close()
	else:
		_current = unlocked[index]
		_read[_current] = true
		text_opened.emit(
			TITLE_FORMAT % [index + 1, unlocked.size(), _current.title],
			_current.body
		)
	_update_prompt()


## How many entries can be read at this point in the run.
func count_unlocked() -> int:
	return _get_unlocked().size()


## How many of the unlocked entries have not been opened yet.
func count_unread() -> int:
	var count := 0
	for entry in _get_unlocked():
		if not _read.has(entry):
			count += 1
	return count


func _get_unlocked() -> Array[LogEntry]:
	var unlocked: Array[LogEntry] = []
	for entry in entries:
		if entry.min_repairs <= _repairs_completed:
			unlocked.append(entry)
	return unlocked


## The place of the first unread entry, or 0 if every one has been read.
func _find_first_unread(unlocked: Array[LogEntry]) -> int:
	for i in unlocked.size():
		if not _read.has(unlocked[i]):
			return i
	return 0


func _close() -> void:
	_current = null
	text_closed.emit()


func _update_prompt() -> void:
	if not _powered:
		prompt = ""
	elif _current:
		var unlocked := _get_unlocked()
		var last := unlocked.find(_current) == unlocked.size() - 1
		prompt = CLOSE_PROMPT if last else NEXT_PROMPT
	else:
		var unread := count_unread()
		prompt = NEW_PROMPT_FORMAT % unread if unread > 0 else READ_PROMPT
