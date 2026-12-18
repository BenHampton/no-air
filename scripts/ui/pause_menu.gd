class_name PauseMenu
extends CanvasLayer
## The pause menu, drawn over the HUD and still running while the tree is
## paused. The `pause` action opens and closes it. It also owns the mouse
## during the game: captured while playing, free while the menu is open or
## while something else on screen needs the pointer.

## Whether the game pauses by itself when its window loses focus.
@export var pause_on_focus_loss: bool = true

var _pointer_needed: bool = false

@onready var _resume: Button = %ResumeButton
@onready var _restart: Button = %RestartButton
@onready var _quit: Button = %QuitButton


func _ready() -> void:
	_resume.pressed.connect(_on_resume_pressed)
	_restart.pressed.connect(_on_restart_pressed)
	_quit.pressed.connect(_on_quit_pressed)
	_set_open(false)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		_set_open(not get_tree().paused)
		get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	if what != NOTIFICATION_APPLICATION_FOCUS_OUT:
		return

	if pause_on_focus_loss and is_node_ready() and not get_tree().paused:
		_set_open(true)


## Frees the mouse while the game is running, for something on screen that is
## clicked on, or gives it back to the view.
func set_pointer_needed(needed: bool) -> void:
	_pointer_needed = needed
	_update_mouse()


func _set_open(open: bool) -> void:
	get_tree().paused = open
	visible = open
	_update_mouse()
	if open:
		_resume.grab_focus()


func _update_mouse() -> void:
	var free := get_tree().paused or _pointer_needed
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if free else Input.MOUSE_MODE_CAPTURED


func _on_resume_pressed() -> void:
	_set_open(false)


func _on_restart_pressed() -> void:
	get_tree().paused = false
	get_tree().reload_current_scene()


func _on_quit_pressed() -> void:
	get_tree().paused = false
	get_tree().change_scene_to_file(ScenePaths.MAIN_MENU)
