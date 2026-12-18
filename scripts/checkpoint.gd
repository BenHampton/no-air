class_name Checkpoint
extends Resource
## The progress kept between runs: one small file in the player's data folder,
## written after each repair, each section opened and the fuse being fitted,
## and read when the game scene starts.

const PATH: String = "user://checkpoint.tres"

@export var repairs_completed: int = 0
## Time of day in seconds since sunrise, as DayNight.time.
@export var time: float = 0.0
@export var tank_used: bool = false
## The ids of the aft sections opened so far, as in Sections.
@export var opened_sections: Array[StringName] = []
@export var fuse_fitted: bool = false


static func exists() -> bool:
	return FileAccess.file_exists(PATH)


## The saved checkpoint, or null if there is none or it cannot be read.
static func load_saved() -> Checkpoint:
	if not exists():
		return null

	# Not cached, so a checkpoint saved later in the same session is read again.
	return ResourceLoader.load(PATH, "", ResourceLoader.CACHE_MODE_IGNORE) as Checkpoint


static func clear() -> void:
	if exists():
		DirAccess.remove_absolute(PATH)


func save() -> void:
	var error := ResourceSaver.save(self, PATH)
	if error != OK:
		push_error("Could not save the checkpoint: %s" % error_string(error))
