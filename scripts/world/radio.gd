class_name Radio
extends Node
## The suit radio: lines that come through at night, heard inside the helmet
## and shown as subtitles. A placeholder until the radio milestone, which adds
## the lines and their sound. Main calls set_conditions() every frame.

## The subtitle to show from now on; an empty text clears it.
signal subtitle_changed(text: String)

var _night: bool = false


func set_conditions(conditions: GameConditions) -> void:
	_night = conditions.night
