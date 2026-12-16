class_name CockpitSet
extends Node3D
## The Kestrel's cockpit as the intro shows it, before the crash: a light
## copy of the cockpit in ship.tscn, in the same coordinates, with the two
## crew who are in it, the wall that tears open and a radar scope on the
## console. It does nothing by itself; the shot that owns it poses it.

## Radius of the radar scope's face, in metres.
const RADAR_RADIUS: float = 0.27

## Where on the scope the contact comes in from, anticlockwise from its right.
@export var contact_bearing_degrees: float = 62.0

@onready var crewmate: CrewFigure = $Crewmate
@onready var captain: CrewFigure = $Captain
## The wall panels that come away in the breach.
@onready var breach_panels: Array[Node3D] = [$BreachPanelUpper, $BreachPanelLower]
## Its children are the loose things the breach takes, in the order they go.
@onready var loose: Node3D = $Loose
## The ceiling member that comes down across the hole, and where it wedges.
@onready var pin_beam: MeshInstance3D = $PinBeam
@onready var pin_beam_wedged: Marker3D = $PinBeamWedged
@onready var sparks: CPUParticles3D = $ConsoleSparks
@onready var vapour: CPUParticles3D = $Vapour
@onready var breach_burst: CPUParticles3D = $BreachBurst

@onready var _alarm_light: OmniLight3D = $AlarmLight
@onready var _cabin_light: OmniLight3D = $CabinLight
@onready var _spark_flash: OmniLight3D = $ConsoleSparks/Flash
@onready var _sweep_pivot: Node3D = $Radar/SweepPivot
@onready var _blip: MeshInstance3D = $Radar/Blip


## Sets the energy of the red alarm light, the cabin light and the flash of
## the console sparks.
func set_lights(alarm: float, cabin: float, spark: float) -> void:
	_alarm_light.light_energy = alarm
	_cabin_light.light_energy = cabin
	_spark_flash.light_energy = spark


## Turns the radar's sweep line to an angle in radians and puts the contact
## at a share of the scope's range from the middle, 1 being the edge. A
## negative range shows no contact.
func set_radar(sweep_angle: float, contact_range: float) -> void:
	_sweep_pivot.rotation.z = -sweep_angle
	_blip.visible = contact_range >= 0.0
	var bearing := deg_to_rad(contact_bearing_degrees)
	var across := Vector2.from_angle(bearing) * RADAR_RADIUS * maxf(contact_range, 0.0)
	_blip.position = Vector3(across.x, across.y, _blip.position.z)
