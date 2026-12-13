class_name VitalsAudio
extends Node
## The player's own breathing and heartbeat, heard inside the helmet. A
## placeholder until the suit audio milestone, which adds the sounds and has
## them follow stress and hypoxia. Main calls set_conditions() every frame.

var _stress: float = 0.0
var _hypoxia: float = 0.0


func set_conditions(conditions: GameConditions) -> void:
	_stress = conditions.stress
	_hypoxia = conditions.hypoxia
