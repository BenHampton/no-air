class_name Note
extends StaticBody3D
## A paper that can be read where it lies. Interacting opens it, interacting
## again closes it, and it also closes when the reader walks away. Reading
## pauses nothing. Sections calls set_conditions() every frame.

signal text_opened(title: String, body: String)
signal text_closed

const READ_PROMPT: String = "Read note"
const CLOSE_PROMPT: String = "Close"

@export var title: String = ""
@export_multiline var body: String = ""
## The note closes once the reader's feet are further than this from it.
@export var close_distance: float = 3.0

## What `interact` would do, for the interactor.
var prompt: String = READ_PROMPT
var is_open: bool = false


func set_conditions(conditions: GameConditions) -> void:
	if is_open and global_position.distance_to(conditions.player_position) > close_distance:
		close()


func interact() -> void:
	if is_open:
		close()
		return

	is_open = true
	prompt = CLOSE_PROMPT
	text_opened.emit(title, body)


func close() -> void:
	if not is_open:
		return

	is_open = false
	prompt = READ_PROMPT
	text_closed.emit()
