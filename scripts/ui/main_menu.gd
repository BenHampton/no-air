extends Control
## The title screen and the game's entry scene: continue from the saved
## checkpoint, start a new game (which discards the checkpoint and plays the
## crash intro first) or quit.

@onready var _continue: Button = %ContinueButton
@onready var _new_game: Button = %NewGameButton
@onready var _quit: Button = %QuitButton


func _ready() -> void:
	# The game scene may have been left paused and with the mouse captured.
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

	_continue.visible = Checkpoint.exists()
	_continue.pressed.connect(_on_continue_pressed)
	_new_game.pressed.connect(_on_new_game_pressed)
	_quit.pressed.connect(_on_quit_pressed)

	# So the menu works from the keyboard without a first click.
	if _continue.visible:
		_continue.grab_focus()
	else:
		_new_game.grab_focus()


func _on_continue_pressed() -> void:
	get_tree().change_scene_to_file(ScenePaths.GAME)


func _on_new_game_pressed() -> void:
	Checkpoint.clear()
	get_tree().change_scene_to_file(ScenePaths.INTRO)


func _on_quit_pressed() -> void:
	get_tree().quit()
