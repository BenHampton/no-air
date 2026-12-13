class_name HypoxiaEffects
extends Node
## What running out of suit air does to the world besides the HUD vignette:
## it muffles the World audio bus through the low-pass filter declared on it
## in default_bus_layout.tres. The Suit bus stays clear. Main calls
## set_conditions() every frame.

## Position of the low-pass filter among the World bus's effects in
## default_bus_layout.tres.
const FILTER_INDEX: int = 0
## Resonance of the filter while it is open; the engine's default.
const OPEN_RESONANCE: float = 0.5
## Below this amount the filter is switched off, so clear air costs nothing
## and colours nothing.
const AUDIBLE_AMOUNT: float = 0.01

## Cutoff with no hypoxia, above anything audible.
@export var open_cutoff_hz: float = 20000.0
## Cutoff at full hypoxia.
@export var muffled_cutoff_hz: float = 500.0
@export var muffled_resonance: float = 1.2
## How fast the muffling follows the hypoxia, per second.
@export var response_rate: float = 3.0

var _hypoxia: float = 0.0
## The smoothed hypoxia the filter is set from.
var _amount: float = 0.0

@onready var _bus_index: int = AudioServer.get_bus_index(AudioBuses.WORLD)
@onready var _filter: AudioEffectLowPassFilter = AudioServer.get_bus_effect(
	_bus_index,
	FILTER_INDEX
)


func _ready() -> void:
	# The audio server outlives the scene: a run that ended muffled must not
	# leave the next one, or the menus, muffled.
	_apply(0.0)


func _process(delta: float) -> void:
	_amount = lerpf(_amount, _hypoxia, 1.0 - exp(-response_rate * delta))
	_apply(_amount)


func _exit_tree() -> void:
	_apply(0.0)


func set_conditions(conditions: GameConditions) -> void:
	_hypoxia = conditions.hypoxia


## Sets the filter for an amount of muffling from 0 (off) to 1.
func _apply(amount: float) -> void:
	# Hearing is logarithmic in frequency, so the sweep is exponential.
	_filter.cutoff_hz = open_cutoff_hz * pow(muffled_cutoff_hz / open_cutoff_hz, amount)
	_filter.resonance = lerpf(OPEN_RESONANCE, muffled_resonance, amount)
	AudioServer.set_bus_effect_enabled(_bus_index, FILTER_INDEX, amount > AUDIBLE_AMOUNT)
