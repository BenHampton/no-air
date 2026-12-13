class_name Terminal
extends StaticBody3D
## The cockpit console the ship's logs are read on. A placeholder until the
## terminal milestone, which adds the console, its collision and the logs:
## until then it has no prompt and nothing to open. Ship calls
## set_conditions() every frame.

signal text_opened(title: String, body: String)
signal text_closed

## What `interact` would do, for the interactor. Empty while there is nothing
## to read.
var prompt: String = ""

var _repairs_completed: int = 0
var _reader_position := Vector3.ZERO


func set_conditions(conditions: GameConditions) -> void:
	_repairs_completed = conditions.repairs_completed
	_reader_position = conditions.player_position


func interact() -> void:
	pass
