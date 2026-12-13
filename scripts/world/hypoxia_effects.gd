class_name HypoxiaEffects
extends Node
## What running out of suit air does to the world besides the HUD vignette.
## A placeholder until the hypoxia milestone, which muffles the World audio
## bus as hypoxia rises. Main calls set_conditions() every frame.

var _hypoxia: float = 0.0


func set_conditions(conditions: GameConditions) -> void:
	_hypoxia = conditions.hypoxia
