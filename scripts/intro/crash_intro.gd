extends Node3D
## The crash that opens a new game, as seven shots cut together: the Kestrel
## checks in with mission control, a contact appears on the radar, a comet
## hits, the cockpit wall tears open and the air takes one of the crew and
## pins the captain in the hole, the lost one drifts away, the ship hits the
## moon and throws the captain out, and it ploughs on. Then a black screen
## with one line, and the game. The `skip` action goes straight to the game.
## It never touches the checkpoint.

const SKIP_ACTION: StringName = &"skip"
const SKIP_TEXT: String = "Skip"

@export_group("Timing")
## Seconds the first shot takes to appear out of black.
@export var fade_in_time: float = 1.5
## Seconds at the start during which `skip` is ignored, so the key press that
## started the game from the menu does not also skip.
@export var skip_lock_time: float = 0.6
## Seconds the screen stays black after the last shot.
@export var black_time: float = 5.0
## The line shown on the black screen, when it starts to appear, and how long
## it takes to fade in and out and stays in between.
@export var closing_line: String = "Crew aboard: 1"
@export var closing_line_delay: float = 1.4
@export var closing_line_fade_time: float = 0.6
@export var closing_line_hold_time: float = 1.8

@export_group("Radio")
## The check-in with mission control, shown as subtitles, and the seconds
## after the start at which each line comes up.
@export var radio_lines: Array[String] = [
	"KESTREL: Control, Kestrel. Last waypoint cleared, K-7719. On time. All systems nominal.",
	"CONTROL: Kestrel, Control. Copy, last cleared K-7719. You are clear to begin descent.",
	"KESTREL: Copy, Control. Crew of three, all well. Starting descent checks.",
	"CONTROL: Understood, Kestrel. Your track is clear all the way to the—",
]
@export var radio_line_times: Array[float] = [1.2, 4.3, 6.8, 9.4]
## The line that cuts the last one off when the radar shows the contact.
@export var contact_line: String = "KESTREL: Contact, close. Where did that—"
## Seconds a line stays up if no other replaces it.
@export var radio_line_hold_time: float = 3.2
## One of these plays with each line, in turn. They are noise shaped like
## speech, not recordings of the lines.
@export var radio_voices: Array[AudioStream] = []
## Pitch of the voice for the ship's lines and for mission control's, which
## come in turn.
@export var ship_voice_pitch: float = 1.1
@export var control_voice_pitch: float = 0.85

@export_group("Sound")
@export var klaxon_db: float = -9.0
## How far the sounds of the cabin drop once its air has gone.
@export var airless_drop_db: float = -22.0
## Cutoff and resonance of the World bus filter with no air to carry sound.
@export var muffled_cutoff_hz: float = 320.0
@export var muffled_resonance: float = 1.1
## Cutoff with the cabin full of air, above anything audible.
@export var open_cutoff_hz: float = 20000.0
## Seconds between the starts of two breaths at the first shot and at the
## last: the flight engineer's breathing quickens through the crash.
@export var calm_breath_time: float = 2.1
@export var panicked_breath_time: float = 0.95
## The fizz played with a burst of sparks is picked from these in turn.
@export var spark_sounds: Array[AudioStream] = []

var _time: float = 0.0
var _shot_index: int = -1
## The time at which the current shot was cut to.
var _shot_start_time: float = 0.0
var _total_shot_time: float = 0.0
var _lines_shown: int = 0
var _line_time_left: float = 0.0
var _radio_live: bool = true
var _breathing: bool = false
var _breath_wait_time: float = 0.0
var _breathing_in: bool = false
var _sparks_played: int = 0
var _leaving: bool = false

@onready var _shots: Array[IntroShot] = [
	$CruiseShot,
	$RadarShot,
	$StrikeShot,
	$BreachShot,
	$DriftShot,
	$EjectShot,
	$ImpactShot,
]
@onready var _radar: RadarShot = $RadarShot
@onready var _strike: StrikeShot = $StrikeShot
@onready var _breach: BreachShot = $BreachShot
@onready var _eject: EjectShot = $EjectShot
@onready var _impact: ImpactShot = $ImpactShot
@onready var _fade: ColorRect = $Overlay/Fade
@onready var _line: Label = $Overlay/Line
@onready var _subtitle: Label = $Overlay/Subtitle
@onready var _skip_hint: Label = $Overlay/SkipHint
@onready var _radio_bed: AudioStreamPlayer = $RadioBed
@onready var _radio_voice: AudioStreamPlayer = $RadioVoice
@onready var _proximity_alarm: AudioStreamPlayer = $ProximityAlarm
@onready var _rumble: AudioStreamPlayer = $Rumble
@onready var _klaxon: AudioStreamPlayer = $Klaxon
@onready var _strike_sound: AudioStreamPlayer = $StrikeSound
@onready var _breach_sound: AudioStreamPlayer = $BreachSound
@onready var _fizz: AudioStreamPlayer = $Fizz
@onready var _impact_sound: AudioStreamPlayer = $ImpactSound
@onready var _breath_in: AudioStreamPlayer = $BreathIn
@onready var _breath_out: AudioStreamPlayer = $BreathOut
@onready var _bus_index: int = AudioServer.get_bus_index(AudioBuses.WORLD)
@onready var _filter: AudioEffectLowPassFilter = AudioServer.get_bus_effect(
	_bus_index,
	HypoxiaEffects.FILTER_INDEX
)


func _ready() -> void:
	assert(radio_lines.size() == radio_line_times.size(), "every radio line needs a time")

	# The menu leaves the mouse free; the game's pause menu captures it again.
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

	_line.text = closing_line
	_line.modulate.a = 0.0
	_skip_hint.text = "[%s] %s" % [Hud.action_key(SKIP_ACTION), SKIP_TEXT]
	for shot in _shots:
		shot.stop()
		_total_shot_time += shot.duration

	_radar.contact_appeared.connect(_on_radar_contact_appeared)
	_strike.struck.connect(_strike_sound.play)
	_breach.breached.connect(_breach_sound.play)
	_breach.sparked.connect(_on_breach_sparked)
	_eject.hit.connect(_strike_sound.play)
	_impact.touched_down.connect(_strike_sound.play)

	_set_subtitle("")
	_radio_bed.play()
	_rumble.play()
	_cut_to(0)


func _process(delta: float) -> void:
	if _leaving:
		return

	_time += delta
	_run_radio(delta)
	_breathe(delta)

	if _shot_index < _shots.size():
		var shot := _shots[_shot_index]
		if _time - _shot_start_time >= shot.duration:
			_cut_to(_shot_index + 1)
		else:
			shot.animate(_time - _shot_start_time)
			_set_air(shot.get_air())

	_fade.modulate.a = 1.0 - IntroShot.progress(_time, 0.0, fade_in_time)
	if _shot_index == _shots.size():
		_show_black(_time - _total_shot_time)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(SKIP_ACTION) and _time >= skip_lock_time:
		get_viewport().set_input_as_handled()
		_leave()


func _exit_tree() -> void:
	# The audio server outlives the scene: the game and the menus must not
	# start muffled, however the intro ended.
	_set_muffle(0.0)


## Ends the current shot and cuts to another, or to black after the last.
func _cut_to(index: int) -> void:
	if _shot_index >= 0:
		_shots[_shot_index].stop()
		_shot_start_time += _shots[_shot_index].duration
	_shot_index = index
	_proximity_alarm.stop()

	if index == _shots.size():
		_klaxon.stop()
		_rumble.stop()
		_set_muffle(0.0)
		_impact_sound.play()
		return

	var shot := _shots[index]
	shot.start()
	if shot == _strike:
		# The hit takes the radio, and the calm, with it.
		_end_radio()
		_breathing = true
	if shot.alarm:
		_klaxon.play()
	else:
		_klaxon.stop()
	_rumble.volume_db = shot.rumble_db
	_set_air(shot.get_air())


## The black screen after the last shot: the closing line comes and goes,
## then the game starts.
func _show_black(time: float) -> void:
	_fade.modulate.a = 1.0
	_skip_hint.visible = false

	var appear := IntroShot.progress(time, closing_line_delay, closing_line_fade_time)
	var leave_time := closing_line_delay + closing_line_fade_time + closing_line_hold_time
	_line.modulate.a = appear - IntroShot.progress(time, leave_time, closing_line_fade_time)

	if time >= black_time:
		_leave()


func _leave() -> void:
	if _leaving:
		return

	_leaving = true
	_end_radio()
	get_tree().change_scene_to_file(ScenePaths.GAME)


## Sets what the World bus sounds like for `air` left around the camera, from
## 1 down to 0, where only what comes through the hull is left.
func _set_air(air: float) -> void:
	_set_muffle(1.0 - air)
	var drop := airless_drop_db * (1.0 - air)
	_klaxon.volume_db = klaxon_db + drop
	_fizz.volume_db = drop


## Sets the World bus's low-pass filter, the one HypoxiaEffects uses in the
## game, for an amount of muffling from 0 (off, as the game expects to find
## it) to 1.
func _set_muffle(amount: float) -> void:
	# Hearing is logarithmic in frequency, so the sweep is exponential.
	_filter.cutoff_hz = open_cutoff_hz * pow(muffled_cutoff_hz / open_cutoff_hz, amount)
	_filter.resonance = lerpf(HypoxiaEffects.OPEN_RESONANCE, muffled_resonance, amount)
	AudioServer.set_bus_effect_enabled(
		_bus_index,
		HypoxiaEffects.FILTER_INDEX,
		amount > HypoxiaEffects.AUDIBLE_AMOUNT
	)


## Brings up each line of the check-in at its time and takes it down again.
func _run_radio(delta: float) -> void:
	if not _radio_live:
		return

	if _lines_shown < radio_lines.size() and _time >= radio_line_times[_lines_shown]:
		_say(radio_lines[_lines_shown])
		return

	_line_time_left -= delta
	if _line_time_left <= 0.0:
		_set_subtitle("")


## Shows a line of the check-in and plays a voice with it.
func _say(text: String) -> void:
	_set_subtitle(text)
	_line_time_left = radio_line_hold_time
	if not radio_voices.is_empty():
		_radio_voice.stream = radio_voices[_lines_shown % radio_voices.size()]
		# The ship speaks first and the two take turns.
		var from_ship := _lines_shown % 2 == 0
		_radio_voice.pitch_scale = ship_voice_pitch if from_ship else control_voice_pitch
		_radio_voice.play()
	_lines_shown += 1


## Cuts the radio off: no subtitle, no voice, no static.
func _end_radio() -> void:
	_radio_live = false
	_set_subtitle("")
	_radio_voice.stop()
	_radio_bed.stop()


## Shows a subtitle until it is replaced; an empty text clears it.
func _set_subtitle(text: String) -> void:
	_subtitle.text = text
	_subtitle.visible = not text.is_empty()


## The flight engineer's own breathing, in the helmet, from the hit on: in
## and out in turn, faster as the intro goes on, and stopped by the last
## impact.
func _breathe(delta: float) -> void:
	if not _breathing or _shot_index == _shots.size():
		return

	_breath_wait_time -= delta
	if _breath_wait_time > 0.0:
		return

	_breathing_in = not _breathing_in
	if _breathing_in:
		_breath_in.play()
	else:
		_breath_out.play()
	var panic := IntroShot.progress(_time, 0.0, _total_shot_time)
	_breath_wait_time = lerpf(calm_breath_time, panicked_breath_time, panic) * 0.5


func _on_radar_contact_appeared() -> void:
	_proximity_alarm.play()
	if _radio_live:
		# Whatever was being said is cut off.
		_lines_shown = radio_lines.size()
		_say(contact_line)


func _on_breach_sparked() -> void:
	if spark_sounds.is_empty():
		return

	_fizz.stream = spark_sounds[_sparks_played % spark_sounds.size()]
	_fizz.play()
	_sparks_played += 1
