class_name VitalsAudio
extends Node
## The player's own breathing and heartbeat, heard inside the helmet. Both
## get faster and louder with stress, by shortening the gaps between the
## sounds and never by changing their pitch. With too little suit air a
## second breath that is not the player's joins in, out of step with theirs.
## Main calls set_conditions() every frame.

## The player started to breathe in.
signal breath_started
signal heart_beat
## The breath that is not the player's started.
signal other_breath_started

@export_group("Breath")
@export var breath_in_sound: AudioStream
@export var breath_out_sound: AudioStream
## Seconds from one breath in to the next at stress 0 and at stress 1.
@export var calm_breath_time: float = 4.0
@export var stressed_breath_time: float = 1.3
## How far through a breath the breath out starts.
@export_range(0.0, 1.0) var inhale_fraction: float = 0.4
@export var calm_breath_volume_db: float = -18.0
@export var stressed_breath_volume_db: float = -4.0

@export_group("Heart")
@export var heartbeat_sound: AudioStream
## Seconds from one heartbeat to the next at stress 0 and at stress 1.
@export var calm_heart_time: float = 1.0
@export var stressed_heart_time: float = 0.42
## Stress from which the heartbeat is heard.
@export_range(0.0, 1.0) var heart_onset_stress: float = 0.3
## Volume at heart_onset_stress and at stress 1.
@export var faint_heart_volume_db: float = -16.0
@export var loud_heart_volume_db: float = -3.0

@export_group("Other breath")
## Hypoxia above which the second breath is heard.
@export_range(0.0, 1.0) var other_breath_hypoxia: float = 0.5
## Seconds from one of its breaths in to the next. It differs from the
## player's own at any stress, so the two drift in and out of step.
@export var other_breath_time: float = 3.1
## Volume at other_breath_hypoxia and at hypoxia 1.
@export var faint_other_volume_db: float = -22.0
@export var loud_other_volume_db: float = -8.0

var _stress: float = 0.0
var _hypoxia: float = 0.0
## How far through the current breath or beat each sound is, from 0 to 1.
var _breath_phase: float = 0.0
var _heart_phase: float = 0.0
var _other_phase: float = 0.0

@onready var _breath: AudioStreamPlayer = $Breath
@onready var _heart: AudioStreamPlayer = $Heart
@onready var _other_breath: AudioStreamPlayer = $OtherBreath


func _ready() -> void:
	_heart.stream = heartbeat_sound


func _process(delta: float) -> void:
	var breath_time := lerpf(calm_breath_time, stressed_breath_time, _stress)
	var breath_was := _breath_phase
	_breath_phase += delta / breath_time
	if _breath_phase >= 1.0:
		_breath_phase -= 1.0
		_play_breath(_breath, true)
		breath_started.emit()
	elif breath_was < inhale_fraction and _breath_phase >= inhale_fraction:
		_play_breath(_breath, false)

	_heart_phase += delta / lerpf(calm_heart_time, stressed_heart_time, _stress)
	if _heart_phase >= 1.0:
		_heart_phase -= 1.0
		if _stress >= heart_onset_stress:
			var heart_amount := inverse_lerp(heart_onset_stress, 1.0, _stress)
			_heart.volume_db = lerpf(faint_heart_volume_db, loud_heart_volume_db, heart_amount)
			_heart.play()
			heart_beat.emit()

	if _hypoxia <= other_breath_hypoxia:
		return

	var other_was := _other_phase
	_other_phase += delta / other_breath_time
	if _other_phase >= 1.0:
		_other_phase -= 1.0
		_play_breath(_other_breath, true)
		other_breath_started.emit()
	elif other_was < inhale_fraction and _other_phase >= inhale_fraction:
		_play_breath(_other_breath, false)


func set_conditions(conditions: GameConditions) -> void:
	_stress = conditions.stress
	_hypoxia = conditions.hypoxia


## Starts the player's own breath in or out, or the other one's. The volume
## is set as each sound starts and holds for its length.
func _play_breath(player: AudioStreamPlayer, inhale: bool) -> void:
	if player == _breath:
		player.volume_db = lerpf(calm_breath_volume_db, stressed_breath_volume_db, _stress)
	else:
		var amount := inverse_lerp(other_breath_hypoxia, 1.0, _hypoxia)
		player.volume_db = lerpf(faint_other_volume_db, loud_other_volume_db, amount)
	player.stream = breath_in_sound if inhale else breath_out_sound
	player.play()
