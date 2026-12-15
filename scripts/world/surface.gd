class_name Surface
extends Node3D
## Everything on the moon's surface that the run depends on: the repair sites,
## the parts to carry and the heat sources, the pilot's suit on the ridge, and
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
	$DebrisField/OxygenTank,
	$PanelSite/DishPanel,
	$RidgeFoot/Amplifier,
]
@onready var _alignment: DishAlignment = $AntennaMast/Alignment
@onready var _heat_sources: Array[HeatSource] = [$RouteHeat, $FieldHeat]
@onready var _sites: Array[Node3D] = [
	$AntennaMast,
	$DebrisField,
	$PanelSite,
	$RidgeFoot,
	$EscapePod,
	$RouteHeat,
	$FieldHeat,
]
## Loose wreckage that sits on the ground by itself, apart from its site.
@onready var _debris: Array[Node3D] = [
	$DebrisField/HullPlate,
	$DebrisField/Strut,
	$PanelSite/Wreckage,
	$RidgeFoot/Wreckage,
]
## What the pilot left on the ridge. It sits on the ground by itself.
@onready var _pilot_remains: Array[Node3D] = [$PilotSuit, $SuitRock]
## Holds the mounds of the crash scar: one at the ship's nose and a line down
## each side of the trench behind its engines.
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
	for piece in _pilot_remains:
		_settle(piece, height_at)
	for item in carryables:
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
## restored from a checkpoint: the parts already installed are gone from where
## they lay, and so is the oxygen tank if it has been used.
func apply_progress(repairs: int, tank_used: bool) -> void:
	var conditions := GameConditions.new()
	conditions.repairs_completed = repairs
	set_conditions(conditions)

	for point in repair_points:
		if point.state == RepairPoint.State.DONE and point.required_item != &"":
			_consume(point.required_item)
	if tank_used:
		_consume(OXYGEN_TANK_ID)

	if _alignment.state == RepairPoint.State.DONE:
		reading_changed.emit(DishAlignment.LOCKED_TEXT)


func _settle(node: Node3D, height_at: Callable) -> void:
	var at := node.global_position
	at.y = height_at.call(at.x, at.z)
	node.global_position = at


func _consume(item_id: StringName) -> void:
	for item in carryables:
		if item.item_id == item_id:
			item.consume()
