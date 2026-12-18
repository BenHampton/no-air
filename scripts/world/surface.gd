class_name Surface
extends Node3D
## Everything on the moon's surface that the run depends on: the repair sites,
## the parts to carry and the heat sources, the captain's suit on the ridge, and
## the mounds the ship ploughed up when it came down.
## Re-emits what its children report so that Main only has to wire this node.

signal repair_completed(index: int)
signal refused(message: String)
signal reading_changed(text: String)
signal pick_up_requested(item: Carryable)
signal item_used(item: Carryable)

const OXYGEN_TANK_ID: StringName = &"oxygen_tank"

## Every repair on the surface, in the order they are done: the entry at an
## index is the repair with that repair_index.
@onready var repair_points: Array[RepairPoint] = [
	$AntennaMast/CableRepair,
	$AntennaMast/PanelRepair,
	$AntennaMast/AmplifierRepair,
	$AntennaMast/Alignment,
	$EscapePod/CellBay,
]
## Everything lying on the surface that can be picked up.
@onready var carryables: Array[Carryable] = [
	$DebrisField/Cable,
	$DebrisField/PryBar,
	$CaptainSuit/Fuse,
]
## The parts that lie on the ground. The fuse does not: it rests in the lap of
## the captain's suit and is put down with it.
@onready var _ground_items: Array[Carryable] = [$DebrisField/Cable, $DebrisField/PryBar]
@onready var _alignment: DishAlignment = $AntennaMast/Alignment
@onready var _heat_sources: Array[HeatSource] = [$RouteHeat, $FieldHeat]
@onready var _sites: Array[Node3D] = [
	$AntennaMast,
	$DebrisField,
	$RidgeFoot,
	$EscapePod,
	$RouteHeat,
	$FieldHeat,
]
## Loose wreckage that sits on the ground by itself, apart from its site.
@onready var _debris: Array[Node3D] = [
	$DebrisField/HullPlate,
	$DebrisField/Strut,
	$RidgeFoot/Wreckage,
]
## What the captain left on the ridge. It sits on the ground by itself.
@onready var _captain_remains: Array[Node3D] = [$CaptainSuit, $SuitRock]
## Holds the mounds of the crash scar: one at the ship's nose, a line along
## each flank of its aft half and on down each side of the trench behind its
## engines.
@onready var _crash_scar: Node3D = $CrashScar


func _ready() -> void:
	for point in repair_points:
		point.completed.connect(repair_completed.emit)
		point.refused.connect(refused.emit)
	_alignment.reading_changed.connect(reading_changed.emit)

	for item in carryables:
		item.pick_up_requested.connect(pick_up_requested.emit)
		item.refused.connect(refused.emit)
		item.used.connect(item_used.emit)


## Puts every site, piece of wreckage and part on the ground. height_at is
## `func(x: float, z: float) -> float` and returns the ground height at a
## world position.
func setup(height_at: Callable) -> void:
	# Sites first: moving one moves the wreckage and parts under it.
	for site in _sites:
		_settle(site, height_at)
	for piece in _debris:
		_settle(piece, height_at)
	for piece in _captain_remains:
		_settle(piece, height_at)
	for item in _ground_items:
		_settle(item, height_at)
	for mound: Node3D in _crash_scar.get_children():
		_settle(mound, height_at)


func set_conditions(conditions: GameConditions) -> void:
	for point in repair_points:
		point.set_conditions(conditions)


## Whether a world-space point is close enough to a heat source to hold warmth.
func is_warm_at(point: Vector3) -> bool:
	for source in _heat_sources:
		if source.warms(point):
			return true
	return false


## Takes a signal reading for the dish alignment. The result arrives through
## reading_changed.
func read_signal() -> void:
	_alignment.read_signal()


## Puts the sites in the state they have after that many repairs, for a run
## restored from a checkpoint. The parts those repairs used up are taken away
## by Main, through consume_item(), because some are kept in the ship.
func apply_progress(repairs: int) -> void:
	var conditions := GameConditions.new()
	conditions.repairs_completed = repairs
	set_conditions(conditions)

	if _alignment.state == RepairPoint.State.DONE:
		reading_changed.emit(DishAlignment.LOCKED_TEXT)


## Takes a part lying on the surface out of the game, for a run saved after it
## was used or installed.
func consume_item(item_id: StringName) -> void:
	for item in carryables:
		if item.item_id == item_id:
			item.consume()


func _settle(node: Node3D, height_at: Callable) -> void:
	var at := node.global_position
	at.y = height_at.call(at.x, at.z)
	node.global_position = at
