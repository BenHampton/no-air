class_name RadioLine
extends Resource
## One line the voice on the suit radio can say, and the stretch of the run
## it belongs to.

@export var text: String = ""
## The line can come up once this many repairs are done.
@export var min_repairs: int = 2
## The line no longer comes up once more repairs than this are done.
@export var max_repairs: int = 5
