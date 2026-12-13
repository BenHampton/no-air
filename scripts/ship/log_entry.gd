class_name LogEntry
extends Resource
## One entry in the ship computer's log, and the point in the run from which
## it can be read.

@export var title: String = ""
@export_multiline var body: String = ""
## The entry can be read once this many repairs are done.
@export var min_repairs: int = 0
