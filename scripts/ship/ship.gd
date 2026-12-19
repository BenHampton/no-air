class_name Ship
extends Node3D
## Owns the ship's air supply: it refills while the generator runs and drains
## while it is stalled. The airlock chamber shares that air only while it is
## pressurised. Interior lights and their fixtures follow the generator's
## charge, each dipping and stuttering on its own, and go out when its power
## cell is pulled, which also shuts down the terminal and the sparking faults
## in the wreck. The lamp over the airlock door outside is on the same supply
## and flickers harder. A wall gauge shows how much of the day or night is
## left, and the cockpit readout shows the relay signal. Aft of the main bay a
## corridor leads to three sealed sections; each takes some of the ship's air
## when it is first opened, and is outside the pressurised interior until
## then. Their lights are on a bus that is dead until engineering is open,
## which also loads the generator, and the lab's goes out for good when the
## amplifier is taken from it.

## The pressurised interior in the ship's local space. Matches Hull/Interior.
const INTERIOR := AABB(Vector3(-5.7, 0.05, -2.7), Vector3(23.4, 2.95, 5.4))
## The airlock chamber and its walls in the ship's local space. Matches
## Hull/AirlockWallWest, AirlockWallEast and AirlockWallInner.
const AIRLOCK_CHAMBER := AABB(Vector3(2.1, 0.05, 0.9), Vector3(1.8, 2.95, 1.8))
## The outside of the hull in the ship's local space. Matches Hull/Outer.
const HULL := AABB(Vector3(-6.0, -0.2, -3.0), Vector3(24.0, 3.5, 6.0))
## The corridor aft of the main bay in the ship's local space: the gap between
## Hull/CorridorWallCrew and Hull/CorridorWallEngineering.
const CORRIDOR := AABB(Vector3(6.0, 0.05, -1.0), Vector3(7.0, 2.95, 2.0))
## The three sealed sections in the ship's local space: the rooms those two
## walls and Hull/LabWall divide the aft hull into.
const CREW_QUARTERS := AABB(Vector3(6.0, 0.05, 1.2), Vector3(7.0, 2.95, 1.5))
const ENGINEERING := AABB(Vector3(6.0, 0.05, -2.7), Vector3(7.0, 2.95, 1.5))
const LAB := AABB(Vector3(13.2, 0.05, -2.7), Vector3(4.5, 2.95, 5.4))
const SECTION_ROOMS: Dictionary[StringName, AABB] = {
	Sections.CREW_QUARTERS: CREW_QUARTERS,
	Sections.ENGINEERING: ENGINEERING,
	Sections.LAB: LAB,
}
## The section each of _lights is in, in the same order. A light in a section
## stays dark until that section and engineering are both open; an empty id is
## a light that is always on the supply.
const LIGHT_SECTIONS: Array[StringName] = [
	&"",
	&"",
	&"",
	&"",
	Sections.CREW_QUARTERS,
	Sections.ENGINEERING,
	Sections.LAB,
]
const MIN_LIGHT: float = 0.1
const DAY_CLOCK_TEXT: String = "DAYLIGHT"
const NIGHT_CLOCK_TEXT: String = "NIGHT"
const DAY_CLOCK_COLOR := Color(1.0, 0.8, 0.3)
const NIGHT_CLOCK_COLOR := Color(0.45, 0.4, 1.0)
## The repair, counting from 0, that is done with the signal readout. Matches
## repair_index of AntennaMast/Alignment in surface.tscn.
const ALIGNMENT_REPAIR: int = 3
## How much of its light the exterior lamp keeps while it flickers out.
const FLICKER_DIM: float = 0.15

## Seconds for a full ship to empty with the generator stalled.
@export var drain_time: float = 60.0
## Seconds for an empty ship to fill with the generator running.
@export var refill_time: float = 30.0
## How much of the ship's air a sealed section takes when it is first opened.
@export var section_air_cost: float = 0.25

## The share of the time the exterior lamp is flickered out.
@export_range(0.0, 1.0) var flicker_chance: float = 0.3
## The shortest and longest the exterior lamp holds one state, in seconds.
@export var flicker_min_time: float = 0.04
@export var flicker_max_time: float = 0.7

@export_group("Interior flicker")
## For each of the interior lights (main bay, cockpit, airlock chamber,
## corridor, crew quarters, engineering, lab), the chance that it dips each
## time its flicker is rolled again.
@export var dip_chances: Array[float] = [0.25, 0.6, 0.35, 0.45, 0.3, 0.5, 0.7]
## The shortest and longest an interior light holds steady, in seconds.
@export var steady_min_time: float = 0.3
@export var steady_max_time: float = 3.0
## The shortest and longest an interior light holds one dip, in seconds.
@export var dip_min_time: float = 0.04
@export var dip_max_time: float = 0.2
## The least and most of its light an interior light keeps in a dip.
@export_range(0.0, 1.0) var dip_min_level: float = 0.2
@export_range(0.0, 1.0) var dip_max_level: float = 0.7

var air: float = 1.0

## The energy each of _lights has in the scene, at full charge.
var _light_energies: Array[float] = []
## The material of each fixture's lens, and how bright it glows at full
## charge. In the order of _lights.
var _lens_materials: Array[StandardMaterial3D] = []
var _lens_energies: Array[float] = []
var _exterior_energy: float = 0.0
var _exterior_lens_material: StandardMaterial3D
var _exterior_lens_energy: float = 0.0
var _flicker_time: float = 0.0
var _flicker_level: float = 1.0
## Seconds until each of _lights rolls its flicker again, and the share of its
## light it keeps until then. In the order of _lights.
var _dip_times: Array[float] = []
var _dip_levels: Array[float] = []
## Whether the amplifier has been lifted off the lab's table in this run.
var _amplifier_taken: bool = false

@onready var generator: Generator = $Generator
## The cell that runs the generator, in its socket until the player pulls it.
@onready var power_cell: Carryable = $Generator/PowerCell
@onready var signal_readout: SignalReadout = $SignalReadout
@onready var terminal: Terminal = $Terminal
@onready var airlock: Airlock = $Airlock
@onready var sections: Sections = $Sections
@onready var _amplifier: Carryable = $Sections/Amplifier
@onready var _air_gauge: Node3D = $AirGaugePivot
@onready var _clock_gauge: Node3D = $ClockGaugePivot
@onready var _clock_gauge_mesh: MeshInstance3D = $ClockGaugePivot/Gauge
@onready var _clock_material: StandardMaterial3D = _clock_gauge_mesh.material_override
@onready var _clock_label: Label3D = $ClockLabel
@onready var _lights: Array[OmniLight3D] = [
	$MainBayLight,
	$CockpitLight,
	$Airlock/ChamberLight,
	$CorridorLight,
	$CrewLight,
	$EngineeringLight,
	$LabLight,
]
# The fixture each of _lights hangs from, in the same order. They are imported
# scenes, so the lens can only be reached by path.
@onready var _lenses: Array[MeshInstance3D] = [
	$MainBayFixture/EmergencyLight/Lens,
	$CockpitFixture/EmergencyLight/Lens,
	$AirlockFixture/EmergencyLight/Lens,
	$CorridorFixture/EmergencyLight/Lens,
	$CrewFixture/EmergencyLight/Lens,
	$EngineeringFixture/EmergencyLight/Lens,
	$LabFixture/EmergencyLight/Lens,
]
@onready var _exterior_light: OmniLight3D = $ExteriorLight
# Part of the imported hull model, so it can only be reached by path.
@onready var _exterior_lens: MeshInstance3D = $Exterior/ShipExterior/ExteriorLight
@onready var _spark_points: Array[SparkPoint] = [
	$JunctionSparks,
	$ScreenSparks,
	$CableSparks,
]


func _ready() -> void:
	assert(dip_chances.size() == _lights.size(), "dip_chances needs one entry per interior light")
	assert(LIGHT_SECTIONS.size() == _lights.size(), "LIGHT_SECTIONS needs one entry per light")
	for light in _lights:
		_light_energies.append(light.light_energy)
		_dip_times.append(randf_range(steady_min_time, steady_max_time))
		_dip_levels.append(1.0)
	for i in _lenses.size():
		# The imported material is shared by every fixture; each lens takes the
		# colour of its own light.
		var material: StandardMaterial3D = _lenses[i].get_active_material(0).duplicate()
		material.albedo_color = _lights[i].light_color
		material.emission = _lights[i].light_color
		_lenses[i].material_override = material
		_lens_materials.append(material)
		_lens_energies.append(material.emission_energy_multiplier)

	_exterior_energy = _exterior_light.light_energy
	_exterior_lens_material = _exterior_lens.get_active_material(0).duplicate()
	_exterior_lens.material_override = _exterior_lens_material
	_exterior_lens_energy = _exterior_lens_material.emission_energy_multiplier

	power_cell.picked_up.connect(_on_power_cell_picked_up)
	_amplifier.picked_up.connect(_on_amplifier_picked_up)
	sections.section_opened.connect(_on_sections_section_opened)
	generator.cell_removed.connect(terminal.set_powered.bind(false))
	for point in _spark_points:
		generator.cell_removed.connect(point.set_powered.bind(false))


func _process(delta: float) -> void:
	if generator.running:
		air = minf(air + delta / refill_time, 1.0)
	else:
		air = maxf(air - delta / drain_time, 0.0)

	_air_gauge.scale.y = maxf(air, 0.001)
	var light_level := lerpf(MIN_LIGHT, 1.0, generator.charge) if generator.has_cell else 0.0
	for i in _lights.size():
		_dip_times[i] -= delta
		if _dip_times[i] <= 0.0:
			_roll_dip(i)
		var level := light_level * _dip_levels[i] if _is_light_fed(i) else 0.0
		# A light with no energy would still be drawn and cast its shadows.
		_lights[i].visible = level > 0.0
		_lights[i].light_energy = _light_energies[i] * level
		_lens_materials[i].emission_energy_multiplier = _lens_energies[i] * level

	_flicker_time -= delta
	if _flicker_time <= 0.0:
		_flicker_time = randf_range(flicker_min_time, flicker_max_time)
		_flicker_level = FLICKER_DIM if randf() < flicker_chance else 1.0
	var exterior_level := light_level * _flicker_level
	_exterior_light.light_energy = _exterior_energy * exterior_level
	_exterior_lens_material.emission_energy_multiplier = _exterior_lens_energy * exterior_level


func set_conditions(conditions: GameConditions) -> void:
	signal_readout.set_active(conditions.repairs_completed == ALIGNMENT_REPAIR)
	terminal.set_conditions(conditions)
	airlock.set_player_position(airlock.to_local(conditions.player_position))
	sections.set_conditions(conditions)


## Whether a world-space point is inside the pressurised interior. The airlock
## chamber is part of it only while the airlock is pressurised, and a sealed
## section only once it has been opened.
func contains(point: Vector3) -> bool:
	var local := to_local(point)
	if not INTERIOR.has_point(local):
		return false
	for id in SECTION_ROOMS:
		if SECTION_ROOMS[id].has_point(local) and not sections.is_open(id):
			return false
	return airlock.pressurised or not AIRLOCK_CHAMBER.has_point(local)


## Puts the sections in the state they had when the run was saved, with no
## air lost: see Sections.restore().
func restore_sections(opened: Array[StringName], fuse_was_fitted: bool) -> void:
	sections.restore(opened, fuse_was_fitted)
	generator.set_section_load(sections.is_open(Sections.ENGINEERING))


## A random world-space point on the outside of the hull: one of the four
## walls or the roof.
func random_hull_point() -> Vector3:
	var point := HULL.position + HULL.size * Vector3(randf(), randf(), randf())
	match randi_range(0, 4):
		0:
			point.x = HULL.position.x
		1:
			point.x = HULL.end.x
		2:
			point.z = HULL.position.z
		3:
			point.z = HULL.end.z
		4:
			point.y = HULL.end.y
	return to_global(point)


## Shows the time of day on the wall clock. remaining is how much of the
## current day or night is left, from 1 down to 0.
func set_clock(night: bool, remaining: float) -> void:
	var color := NIGHT_CLOCK_COLOR if night else DAY_CLOCK_COLOR
	_clock_gauge.scale.y = maxf(remaining, 0.001)
	_clock_material.albedo_color = color
	_clock_material.emission = color
	_clock_label.text = NIGHT_CLOCK_TEXT if night else DAY_CLOCK_TEXT


## Whether interior light i has power to it, whatever the generator's charge.
func _is_light_fed(i: int) -> bool:
	var id := LIGHT_SECTIONS[i]
	if id == &"":
		return true
	if not sections.is_open(id) or not sections.is_open(Sections.ENGINEERING):
		return false
	# The lab's light goes out for good once the amplifier is carried off.
	return id != Sections.LAB or not (_amplifier_taken or _amplifier.consumed)


## Picks whether interior light i dips or holds steady, and for how long.
func _roll_dip(i: int) -> void:
	if randf() < dip_chances[i]:
		_dip_times[i] = randf_range(dip_min_time, dip_max_time)
		_dip_levels[i] = randf_range(dip_min_level, dip_max_level)
	else:
		_dip_times[i] = randf_range(steady_min_time, steady_max_time)
		_dip_levels[i] = 1.0


func _on_amplifier_picked_up(_item: Carryable) -> void:
	_amplifier_taken = true


# A section's door has just opened for the first time: the air that fills it
# comes out of the ship's supply, and engineering goes on the generator.
func _on_sections_section_opened(id: StringName) -> void:
	air = maxf(air - section_air_cost, 0.0)
	if id == Sections.ENGINEERING:
		generator.set_section_load(true)


func _on_power_cell_picked_up(_item: Carryable) -> void:
	if generator.has_cell:
		generator.remove_cell()
