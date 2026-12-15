class_name RadarShot
extends IntroShot
## The intro's second shot, over the console in the calm cockpit: the radar
## sweeps an empty scope while the check-in goes on, then a contact is there,
## already close and closing. The shot cuts as it reaches the middle.

## Emitted once, when the contact appears.
signal contact_appeared

## Seconds after the cut at which the contact appears. It closes for the
## rest of the shot.
@export var contact_time: float = 4.8
## The contact's range when it appears and at the end of the shot, as shares
## of the scope's range.
@export var contact_start_range: float = 0.95
@export var contact_end_range: float = 0.12
## Radians per second the sweep line turns.
@export var sweep_rate: float = 2.6
## Times per second the contact blinks.
@export var blink_rate: float = 7.0
@export var cabin_energy: float = 1.1
## Energy of the red alarm light once the contact is there.
@export var warning_energy: float = 1.2
## Radians per second the ship turns, which drifts the stars past the window.
@export var yaw_rate: float = 0.02
## Metres the camera pushes in on the scope once the contact is there.
@export var push_in: float = 0.35

var _contact_shown: bool = false
var _yaw: float = 0.0
var _camera_rest := Transform3D.IDENTITY

@onready var _cockpit: CockpitSet = $Cockpit


func _ready() -> void:
	_yaw = rotation.y
	_camera_rest = _camera.transform


func animate(time: float) -> void:
	var since_contact := time - contact_time
	var closing := progress(time, contact_time, duration - contact_time)
	rotation.y = _yaw + yaw_rate * time

	var contact_range := -1.0
	var warning := 0.0
	if since_contact >= 0.0:
		var blink := sin(TAU * blink_rate * since_contact)
		warning = warning_energy * (0.5 + 0.5 * blink)
		# Blinks, but never off for long enough to lose it.
		if blink > -0.6:
			contact_range = lerpf(contact_start_range, contact_end_range, closing)
	_cockpit.set_radar(sweep_rate * time, contact_range)
	_cockpit.set_lights(warning, cabin_energy, 0.0)

	# The captain looks up from the console at the scope.
	_cockpit.captain.blend(CrewFigure.Pose.SEATED, CrewFigure.Pose.REACHING, 0.4 * closing)
	var push := push_in * smoothstep(0.0, 1.0, closing)
	_camera.transform = _camera_rest.translated_local(Vector3.FORWARD * push)

	if since_contact >= 0.0 and not _contact_shown:
		_contact_shown = true
		contact_appeared.emit()


func _begin() -> void:
	_contact_shown = false
