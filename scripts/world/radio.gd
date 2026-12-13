class_name Radio
extends Node
## The suit radio: a voice that comes through at night once the antenna is
## partly repaired, heard inside the helmet over static and shown as
## subtitles. The words are mostly lost in the noise and get clearer the less
## suit air there is. Main calls set_conditions() every frame.

## The subtitle to show from now on; an empty text clears it.
signal subtitle_changed(text: String)

## What a character lost in the noise is shown as.
const GARBLE_CHARACTER: String = "."
const SPACE: String = " "

## What the voice can say. Each line carries the repairs it belongs to.
@export var lines: Array[RadioLine] = []
## One of these plays with each line. They are noise shaped like speech, not
## recordings of the lines.
@export var voice_sounds: Array[AudioStream] = []
## Seconds between the end of one line and the start of the next.
@export var min_wait_time: float = 25.0
@export var max_wait_time: float = 60.0
## The first line of a night comes no sooner than this after dusk, and no
## later than max_wait_time.
@export var dusk_quiet_time: float = 15.0
## The wait runs down this many times faster at full hypoxia.
@export var hypoxia_rate_scale: float = 2.0

@export_group("Subtitle")
## Chance that a character of the subtitle is lost, with no hypoxia and at
## full hypoxia.
@export_range(0.0, 1.0) var max_garble: float = 0.7
@export_range(0.0, 1.0) var min_garble: float = 0.05
## Seconds between two rolls of which characters are lost.
@export var garble_refresh_time: float = 0.3
## A line stays up for base_line_time seconds plus char_line_time for each
## of its characters.
@export var base_line_time: float = 2.0
@export var char_line_time: float = 0.06

@export_group("Static")
## Volume of the static between lines and during one. It only plays at night
## once the voice can come through.
@export var bed_idle_volume_db: float = -34.0
@export var bed_line_volume_db: float = -14.0

var _night: bool = false
var _hypoxia: float = 0.0
var _repairs: int = 0
var _was_night: bool = false
var _countdown: float = 0.0
## The line on screen, or null.
var _line: RadioLine
var _previous_line: RadioLine
var _line_time_left: float = 0.0
var _refresh_time_left: float = 0.0

@onready var _bed: AudioStreamPlayer = $Bed
@onready var _voice: AudioStreamPlayer = $Voice


func _process(delta: float) -> void:
	if _night and not _was_night:
		_countdown = randf_range(dusk_quiet_time, max_wait_time)
	elif _was_night and not _night:
		_end_line()
	_was_night = _night

	var receiving := _night and not _get_eligible_lines().is_empty()
	if receiving and not _bed.playing:
		_bed.volume_db = bed_idle_volume_db
		_bed.play()
	elif not receiving and _bed.playing:
		_bed.stop()

	if _line:
		_update_line(delta)
	elif receiving:
		_countdown -= delta * lerpf(1.0, hypoxia_rate_scale, _hypoxia)
		if _countdown <= 0.0:
			_start_line()


func set_conditions(conditions: GameConditions) -> void:
	_night = conditions.night
	_hypoxia = conditions.hypoxia
	_repairs = conditions.repairs_completed


func _get_eligible_lines() -> Array[RadioLine]:
	var eligible: Array[RadioLine] = []
	for line in lines:
		if _repairs >= line.min_repairs and _repairs <= line.max_repairs:
			eligible.append(line)
	return eligible


func _start_line() -> void:
	var eligible := _get_eligible_lines()
	# Never the same line twice running, unless it is the only one.
	if eligible.size() > 1:
		eligible.erase(_previous_line)

	_line = eligible.pick_random()
	_previous_line = _line
	_line_time_left = base_line_time + char_line_time * _line.text.length()
	_refresh_time_left = garble_refresh_time
	subtitle_changed.emit(_garble(_line.text))

	# The channel opens up for the line, like a squelch.
	_bed.volume_db = bed_line_volume_db
	if not voice_sounds.is_empty():
		_voice.stream = voice_sounds.pick_random()
		_voice.play()


func _update_line(delta: float) -> void:
	_line_time_left -= delta
	if _line_time_left <= 0.0:
		_end_line()
		_countdown = randf_range(min_wait_time, max_wait_time)
		return

	_refresh_time_left -= delta
	if _refresh_time_left <= 0.0:
		_refresh_time_left = garble_refresh_time
		subtitle_changed.emit(_garble(_line.text))


## Clears the line on screen, if there is one, and cuts the voice off.
func _end_line() -> void:
	if not _line:
		return

	_line = null
	_voice.stop()
	_bed.volume_db = bed_idle_volume_db
	subtitle_changed.emit("")


## The text with some of its characters lost in the noise: fewer the higher
## the hypoxia. Spaces are kept, so the shape of the sentence stays.
func _garble(text: String) -> String:
	var chance := lerpf(max_garble, min_garble, _hypoxia)
	var garbled := ""
	for i in text.length():
		var character := text[i]
		if character != SPACE and randf() < chance:
			character = GARBLE_CHARACTER
		garbled += character
	return garbled
