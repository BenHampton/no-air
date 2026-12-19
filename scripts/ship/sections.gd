class_name Sections
extends Node3D
## The three sealed sections aft of the main bay and what is in them: the
## doors and their locks, the notes, the parts kept there and the knocking
## from inside the lab. The crew quarters door is forced with the pry bar, the
## engineering door opens when the fuse box reroutes power to it, and the lab
## door when the keypad takes the right code; the keypad is dead until the
## fuse box has rerouted power. The knocking holds off while the player stands
## near it with the flashlight on and comes sooner while they stand there in
## the dark. Re-emits what its children report so that Main only has to wire
## this node. Ship calls set_conditions() every frame.

signal section_opened(id: StringName)
signal fuse_fitted
## Emitted when the on-screen keypad is asked for, with the number of digits
## in the code.
signal keypad_used(code_length: int)
signal refused(message: String)
signal text_opened(title: String, body: String)
signal text_closed
signal pick_up_requested(item: Carryable)
signal item_used(item: Carryable)

# These match section_id of CrewDoor, EngineeringDoor and LabDoor.
const CREW_QUARTERS: StringName = &"crew_quarters"
const ENGINEERING: StringName = &"engineering"
const LAB: StringName = &"lab"
## The item_id of OxygenTank.
const OXYGEN_TANK_ID: StringName = &"oxygen_tank"
# Each knock is played a little lower or higher than it was recorded, so that
# three sounds do not come round as three sounds.
const KNOCK_MIN_PITCH: float = 0.93
const KNOCK_MAX_PITCH: float = 1.06

## A knock from inside the lab is picked from these at random.
@export var knock_sounds: Array[AudioStream] = []
## The shortest and longest wait between knocks, in seconds, counted only
## while the player is inside the ship.
@export var knock_min_wait_time: float = 40.0
@export var knock_max_wait_time: float = 150.0
## The shortest and longest wait before the first knock of a run, in seconds.
@export var knock_first_min_wait_time: float = 60.0
@export var knock_first_max_wait_time: float = 90.0
## Within this many metres of where it knocks, the wait does not run down
## while the player's flashlight is on.
@export var knock_light_radius: float = 4.0
## How many times faster the wait runs down within that radius while the
## flashlight is off.
@export var knock_dark_rate: float = 3.0

var _inside: bool = false
## How fast the wait between knocks runs down: 0 holds it, 1 is real time.
var _knock_rate: float = 1.0
var _knock_wait_time: float = 0.0

## The parts kept in the sections.
@onready var carryables: Array[Carryable] = [$OxygenTank, $DishPanel, $Amplifier]
@onready var _doors: Array[SectionDoor] = [$CrewDoor, $EngineeringDoor, $LabDoor]
@onready var _engineering_door: SectionDoor = $EngineeringDoor
@onready var _lab_door: SectionDoor = $LabDoor
@onready var _fuse_box: FuseBox = $FuseBox
@onready var _keypad: Keypad = $Keypad
@onready var _notes: Array[Note] = [
	$CrewNoteCode,
	$CrewNoteCaptain,
	$CrewNoteSurveyor,
	$EngineeringNote,
	$LabNote1,
	$LabNote2,
]
@onready var _knock: AudioStreamPlayer3D = $Knock


func _ready() -> void:
	assert(
		knock_min_wait_time > 0.0 and knock_max_wait_time >= knock_min_wait_time,
		"knock wait times must be positive"
	)
	_knock_wait_time = randf_range(knock_first_min_wait_time, knock_first_max_wait_time)

	for door in _doors:
		door.opened.connect(section_opened.emit)
		door.refused.connect(refused.emit)
	_fuse_box.fuse_fitted.connect(fuse_fitted.emit)
	_fuse_box.rerouted.connect(_engineering_door.open)
	_fuse_box.rerouted.connect(_keypad.set_powered.bind(true))
	_fuse_box.refused.connect(refused.emit)
	_keypad.used.connect(keypad_used.emit)
	_keypad.refused.connect(refused.emit)
	_keypad.unlocked.connect(_lab_door.open)
	_lab_door.opened.connect(_on_lab_door_opened)

	for note in _notes:
		note.text_opened.connect(_on_note_text_opened.bind(note))
		note.text_closed.connect(text_closed.emit)
	for item in carryables:
		item.pick_up_requested.connect(pick_up_requested.emit)
		item.refused.connect(refused.emit)
		item.used.connect(item_used.emit)


func _process(delta: float) -> void:
	# Whatever knocks is only heard indoors. This callback is switched off
	# for good once the lab is open.
	if not _inside:
		return

	_knock_wait_time -= delta * _knock_rate
	if _knock_wait_time > 0.0:
		return

	_knock_wait_time = randf_range(knock_min_wait_time, knock_max_wait_time)
	if not knock_sounds.is_empty():
		_knock.stream = knock_sounds.pick_random()
		_knock.pitch_scale = randf_range(KNOCK_MIN_PITCH, KNOCK_MAX_PITCH)
		_knock.play()


func set_conditions(conditions: GameConditions) -> void:
	_inside = conditions.inside
	_knock_rate = 1.0
	if _knock.global_position.distance_to(conditions.player_position) < knock_light_radius:
		_knock_rate = 0.0 if conditions.flashlight_on else knock_dark_rate
	for door in _doors:
		door.set_conditions(conditions)
	_fuse_box.set_conditions(conditions)
	for note in _notes:
		note.set_conditions(conditions)


func is_open(id: StringName) -> bool:
	for door in _doors:
		if door.section_id == id:
			return door.is_open
	return false


## The ids of the sections opened so far.
func get_opened() -> Array[StringName]:
	var ids: Array[StringName] = []
	for door in _doors:
		if door.is_open:
			ids.append(door.section_id)
	return ids


func is_fuse_fitted() -> bool:
	return _fuse_box.fitted


## Sounds one key press on the lab keypad.
func press_key() -> void:
	_keypad.press_key()


## Passes a finished code to the lab keypad. Returns whether it was right; the
## right one opens the lab.
func try_code(entry: String) -> bool:
	return _keypad.try_code(entry)


## Puts the sections in the state they had when the run was saved: those doors
## already open and that fuse already fitted, with no sound and no signals. A
## lab saved open stays open even if engineering was not.
func restore(opened: Array[StringName], fuse_was_fitted: bool) -> void:
	for door in _doors:
		if opened.has(door.section_id):
			door.open(true)
	_fuse_box.restore(fuse_was_fitted, _engineering_door.is_open)
	_keypad.set_powered(_fuse_box.live)
	if _lab_door.is_open:
		_keypad.restore_unlocked()
		set_process(false)


## Takes a part kept here out of the game, for a run saved after it was used
## or installed.
func consume_item(item_id: StringName) -> void:
	for item in carryables:
		if item.item_id == item_id:
			item.consume()


# Nothing knocks once the lab is open, so there is nothing left to do per
# frame.
func _on_lab_door_opened(_id: StringName) -> void:
	set_process(false)


# Only one note is read at a time.
func _on_note_text_opened(title: String, body: String, opened_note: Note) -> void:
	for note in _notes:
		if note != opened_note:
			note.close()
	text_opened.emit(title, body)
