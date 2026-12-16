class_name DriftShot
extends IntroShot
## The intro's fifth shot, from beside the hull, low over the moon: the crew
## member lost through the breach tumbles away into the dark until there is
## nothing to see, and the camera stays on the empty sky.

## Seconds until the figure is too far to see.
@export var recede_time: float = 6.0
@export var start_position := Vector3(-3.2, -0.6, -7.0)
@export var drift_direction := Vector3(0.14, 0.07, -1.0)
## The distance travelled is recede_scale * (e^(recede_rate * t) - 1) metres:
## slow enough at first to see who it is, then gone.
@export var recede_scale: float = 2.5
@export var recede_rate: float = 0.9
@export var tumble_axis := Vector3(0.6, 0.25, 0.75)
## Radians per second.
@export var tumble_rate: float = 1.5
@export var flail_rate: float = 1.7
## How far the camera turns after the figure, in radians.
@export var camera_turn: float = 0.05

@onready var _crewmate: CrewFigure = $Crewmate


func animate(time: float) -> void:
	var distance := recede_scale * (exp(recede_rate * time) - 1.0)
	_crewmate.position = start_position + drift_direction.normalized() * distance
	_crewmate.basis = Basis(tumble_axis.normalized(), tumble_rate * time)
	_crewmate.blend(
		CrewFigure.Pose.FLAIL_OPEN,
		CrewFigure.Pose.FLAIL_TUCKED,
		0.5 - 0.5 * cos(flail_rate * time)
	)
	_crewmate.visible = time < recede_time

	_camera.rotation.y = -camera_turn * smoothstep(0.0, duration, time)
