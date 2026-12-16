class_name BreachShot
extends IntroShot
## The intro's fourth shot, from the flight engineer's seat behind the two
## pilot seats, just after the comet: alarms and sparks, then the wall beside
## the crew member who is out of their seat tears open. The air leaves hard.
## It takes the crew member first. A ceiling member comes down and wedges
## across the hole. Then the air drags the captain out of the seat and slams
## them against it: pinned over the hole, struggling, while everything loose
## in the cabin goes out past them. The shot ends with the captain still
## pinned and the air gone.

## Emitted once, when the wall tears open.
signal breached
## Emitted with each burst of sparks from the console.
signal sparked

## Metres from the middle of a CrewFigure to its hands with the arms overhead.
const HAND_REACH: float = 1.05

@export_group("Timing")
@export var breach_time: float = 3.2
## Seconds from the breach until the crew member has hold of the frame.
@export var grab_time: float = 0.35
## Seconds they hold on.
@export var hang_time: float = 1.3
## Seconds from someone letting go until they are out of sight. This is
## decompression into vacuum: once loose, a body is gone at once.
@export var lost_time: float = 0.32
## Seconds from the breach for the cabin air to go. The pull lasts as long.
@export var air_loss_time: float = 6.6
## Seconds from the breach at which the ceiling member starts to fall, and
## how long it takes to wedge across the hole.
@export var beam_fall_time: float = 1.75
@export var beam_fall_length: float = 0.25
## Seconds from the breach at which the captain's harness gives, and how
## long the drag from the seat to the hole takes.
@export var captain_pull_time: float = 2.0
@export var captain_drag_time: float = 0.38
## Seconds after the cut of each burst of sparks from the console.
@export var spark_times: Array[float] = [0.3, 1.4, 1.8, 2.7, 3.2, 5.0]

@export_group("Crew")
## Where the crew member's hands hold the frame, in the shot's space.
@export var grip_point := Vector3(-3.98, 1.75, 2.56)
## The direction from their feet to their head while they hang on.
@export var hang_direction := Vector3(-0.8, 0.2, -0.55)
## Roughly where their visor faces while they hang on: back into the cabin.
@export var hang_facing := Vector3(0.3, 0.0, -1.0)
## The direction they leave in, and how far they are after lost_time.
@export var lost_direction := Vector3(0.5, 0.1, 1.0)
@export var lost_distance: float = 26.0
## How far the captain turns in the seat towards the hole.
@export var captain_turn_degrees: float = 85.0
## Where the middle of the captain's body is pinned, against the member
## across the hole.
@export var pin_point := Vector3(-3.45, 1.38, 2.5)
## The direction from the captain's feet to their head while pinned, and
## where their chest is pressed: out, at the hole.
@export var pin_up := Vector3(-0.38, 1.0, 0.0)
@export var pin_facing := Vector3(0.0, 0.0, 1.0)
## Times per second the captain strains to get free.
@export var struggle_rate: float = 1.3
## How hard the air going past throws a hanging body about, in radians.
@export var whip_angle: float = 0.13

@export_group("Set")
## The middle of the hole in the wall.
@export var hole_center := Vector3(-3.4, 1.5, 2.85)
## Seconds a wall panel takes to fly panel_distance metres from the hull.
@export var panel_time: float = 0.7
@export var panel_distance: float = 30.0
## Seconds after the breach at which each loose thing starts to move, in the
## order of the set's Loose node: a few with the breach, the rest one after
## the other past the captain.
@export var loose_release_times: Array[float] = [
	0.0, 0.12, 0.4, 2.2, 2.6, 3.0, 3.4, 3.9, 4.3, 4.7, 5.1, 5.4,
]
## Whether each of them glances off the pinned captain on the way out.
@export var loose_glances: Array[bool] = [
	false, false, false, false, false, false, true, false, false, false, true, false,
]
## Where those hit, from the middle of the hole.
@export var glance_offset := Vector3(0.25, -0.2, -0.5)
## Seconds a loose thing takes to cross the cabin to the hole, and its speed
## in metres per second once it is through.
@export var loose_travel_time: float = 0.42
@export var loose_exit_speed: float = 45.0
## Radians per second the whole ship turns, which is what moves the stars
## past the window.
@export var yaw_rate: float = 0.16
@export var alarm_energy: float = 1.5
## Flashes per second of the alarm light.
@export var alarm_rate: float = 1.0
@export var cabin_energy: float = 0.9
## How much of the cabin light is left after the breach, from 0 to 1.
@export var breached_cabin_light: float = 0.55
@export var spark_flash_energy: float = 3.0
@export var spark_flash_time: float = 0.18
## Size of the camera shake in metres: all the time, added at the breach,
## added while the air is leaving and added when something hits: the member
## wedging, the captain against it, or a loose thing against the captain.
@export var shake_amount: float = 0.012
@export var breach_shake_amount: float = 0.09
@export var breach_shake_time: float = 1.2
@export var wind_shake_amount: float = 0.035
@export var hit_shake_amount: float = 0.05
@export var hit_shake_time: float = 0.25
## Metres the camera moves in on the captain once they are pinned.
@export var captain_push_in: float = 0.7

var _air: float = 1.0
var _breached: bool = false
var _next_spark: int = 0
var _yaw: float = 0.0
var _camera_rest := Transform3D.IDENTITY
var _crewmate_rest := Transform3D.IDENTITY
var _captain_rest := Transform3D.IDENTITY
var _beam_rest := Transform3D.IDENTITY
var _panel_rests: Array[Transform3D] = []
var _loose_rests: Array[Transform3D] = []
var _crewmate: CrewFigure
var _captain: CrewFigure

@onready var _cockpit: CockpitSet = $Cockpit


func _ready() -> void:
	_yaw = rotation.y
	_camera_rest = _camera.transform
	_crewmate = _cockpit.crewmate
	_captain = _cockpit.captain
	_crewmate_rest = _crewmate.transform
	_captain_rest = _captain.transform
	_beam_rest = _cockpit.pin_beam.transform
	for panel in _cockpit.breach_panels:
		_panel_rests.append(panel.transform)
	for item: Node3D in _cockpit.loose.get_children():
		_loose_rests.append(item.transform)
	assert(_loose_rests.size() == loose_release_times.size(), "one release time per loose thing")
	assert(_loose_rests.size() == loose_glances.size(), "one glance flag per loose thing")


func animate(time: float) -> void:
	var since_breach := time - breach_time
	_air = pow(1.0 - progress(time, breach_time, air_loss_time), 2.0)
	rotation.y = _yaw + yaw_rate * time

	_animate_set(time, since_breach)
	_animate_crewmate(time, since_breach)
	_animate_captain(time, since_breach)

	var amount := shake_amount
	if since_breach >= 0.0:
		amount += breach_shake_amount * (1.0 - progress(time, breach_time, breach_shake_time))
		amount += wind_shake_amount * _air
		amount += hit_shake_amount * _get_hit_jolt(since_breach)
	var push := smoothstep(0.0, 1.0, progress(since_breach, captain_pull_time, 1.5))
	var offset := Vector3.FORWARD * captain_push_in * push + shake(time, amount)
	_camera.transform = _camera_rest.translated_local(offset)

	if since_breach >= 0.0 and not _breached:
		_breached = true
		_cockpit.breach_burst.restart()
		breached.emit()
	while _next_spark < spark_times.size() and time >= spark_times[_next_spark]:
		_next_spark += 1
		_cockpit.sparks.restart()
		sparked.emit()


func get_air() -> float:
	return _air


func _begin() -> void:
	_breached = false
	_next_spark = 0


## The lights, the wall panels, the loose things and the escaping air.
func _animate_set(time: float, since_breach: float) -> void:
	var pulse := 0.5 + 0.5 * sin(TAU * alarm_rate * time)
	# The cabin light flickers all the time and dims with the breach. The
	# rates only have to look irregular.
	var flicker := 0.8 + 0.2 * sin(time * 47.0) * sin(time * 13.0)
	var cabin := cabin_energy * flicker * (1.0 if since_breach < 0.0 else breached_cabin_light)
	var spark_age := time - spark_times[_next_spark - 1] if _next_spark > 0 else spark_flash_time
	var spark := spark_flash_energy * (1.0 - progress(spark_age, 0.0, spark_flash_time))
	_cockpit.set_lights(alarm_energy * pulse * pulse, cabin, spark)
	# The scope froze with the hit.
	_cockpit.set_radar(0.0, -1.0)

	var panels := _cockpit.breach_panels
	var out := progress(time, breach_time, panel_time)
	for i in panels.size():
		# Each panel leaves on its own line and with its own spin.
		var side := 1.0 if i == 0 else -1.0
		var drift := Vector3(-0.3 * side, 0.25 * side, 1.0) * panel_distance * out
		var spin := Basis(Vector3(1.0, side, 0.3).normalized(), 9.0 * out)
		var rest := _panel_rests[i]
		panels[i].transform = Transform3D(rest.basis * spin, rest.origin + drift)
		panels[i].visible = out < 1.0

	# The member drops out of the ceiling and the air slams it into the frame.
	var fall := progress(since_breach, beam_fall_time, beam_fall_length)
	var wedged := _cockpit.pin_beam_wedged.transform
	_cockpit.pin_beam.transform = _beam_rest.interpolate_with(wedged, fall * fall)

	for i in _loose_rests.size():
		_animate_loose(i, since_breach - loose_release_times[i])

	_cockpit.vapour.emitting = since_breach >= 0.0 and _air > 0.03


## One loose thing, `age` seconds after the air took hold of it: across the
## cabin to the hole, faster and faster, and away. Some glance off the captain
## first and go out spinning the other way.
func _animate_loose(index: int, age: float) -> void:
	var item: Node3D = _cockpit.loose.get_child(index)
	var rest := _loose_rests[index]
	if age <= 0.0:
		item.transform = rest
		item.visible = true
		return

	var hits := loose_glances[index]
	var through := hole_center + (glance_offset if hits else Vector3.ZERO)
	var pull := minf(age / loose_travel_time, 1.0)
	var outside_time := maxf(age - loose_travel_time, 0.0)
	var origin := rest.origin.lerp(through, pull * pull * pull)
	origin += lost_direction.normalized() * loose_exit_speed * outside_time
	# Each thing tumbles about its own axis; the numbers only have to differ.
	var axis := Vector3(sin(index * 1.7), cos(index * 2.3), 0.6).normalized()
	var turns := (9.0 + 2.0 * index) * pull * pull
	if hits and outside_time > 0.0:
		turns -= 60.0 * outside_time
	item.transform = Transform3D(rest.basis * Basis(axis, turns), origin)
	item.visible = outside_time < 0.5


## How much of the latest hit's jolt is left, from 1 at the hit down to 0.
func _get_hit_jolt(since_breach: float) -> float:
	var jolt := 0.0
	for hit_time: float in [
		beam_fall_time + beam_fall_length,
		captain_pull_time + captain_drag_time,
	]:
		if since_breach >= hit_time:
			jolt = maxf(jolt, 1.0 - progress(since_breach, hit_time, hit_shake_time))
	for i in loose_glances.size():
		if not loose_glances[i]:
			continue

		var age := since_breach - loose_release_times[i] - loose_travel_time
		if age >= 0.0:
			jolt = maxf(jolt, 1.0 - progress(age, 0.0, hit_shake_time))
	return jolt


## The pose of a figure hanging by its hands from `grip`, its body streaming
## along `towards` (feet to head) and thrown about by the air going past.
func _get_hang(grip: Vector3, towards: Vector3, facing: Vector3, time: float) -> Transform3D:
	var up := towards.normalized()
	var back := -(facing - up * facing.dot(up)).normalized()
	var strength := whip_angle * sqrt(_air)
	var whip := Basis(Vector3.RIGHT, strength * sin(time * 23.0))
	whip *= Basis(Vector3.BACK, 0.8 * strength * sin(time * 17.0))
	var turned := Basis(up.cross(back), up, back) * whip
	return Transform3D(turned, grip - turned.y * HAND_REACH)


## Working at the wall, then dragged into the hole, holding on, and gone.
func _animate_crewmate(time: float, since_breach: float) -> void:
	var hang := _get_hang(grip_point, hang_direction, hang_facing, time)
	var grab := smoothstep(0.0, 1.0, progress(time, breach_time, grab_time))
	var lost := progress(time, breach_time + grab_time + hang_time, lost_time)
	var pose := _crewmate_rest.interpolate_with(hang, grab)
	if lost > 0.0:
		pose.origin += lost_direction.normalized() * lost_distance * lost * lost
		pose.basis = pose.basis * Basis(Vector3.RIGHT, 5.0 * lost)

	_crewmate.transform = pose
	_crewmate.visible = lost < 1.0
	if lost > 0.0:
		_crewmate.blend(CrewFigure.Pose.HANGING, CrewFigure.Pose.FLAIL_OPEN, lost)
	else:
		_crewmate.blend(CrewFigure.Pose.BRACED, CrewFigure.Pose.HANGING, grab)

	# Before the breach they sway with the ship as they work.
	if since_breach < 0.0:
		_crewmate.rotation.z = 0.04 * sin(time * 2.3)


## In the seat, turning to the hole when it opens. Then the harness gives:
## dragged across the cabin and slammed flat against the member wedged over
## the hole, and held there by the air going out, straining to get free.
func _animate_captain(time: float, since_breach: float) -> void:
	var turn := smoothstep(0.0, 1.0, progress(since_breach, 0.15, 0.5))
	var seated := Transform3D(
		_captain_rest.basis.rotated(Vector3.UP, deg_to_rad(captain_turn_degrees) * turn),
		_captain_rest.origin
	)
	var up := pin_up.normalized()
	var back := -(pin_facing - up * pin_facing.dot(up)).normalized()
	# Shaken by the air while it lasts, and by their own effort after.
	var strain := 0.5 - 0.5 * cos(TAU * struggle_rate * time)
	var twist := whip_angle * (0.5 * sqrt(_air) * sin(time * 23.0) + 0.5 * strain)
	var pinned := Transform3D(Basis(up.cross(back), up, back) * Basis(Vector3.UP, twist), pin_point)

	var drag := progress(since_breach, captain_pull_time, captain_drag_time)
	# Snatched out of the seat: slow for an instant, then all at once.
	_captain.transform = seated.interpolate_with(pinned, drag * drag)
	if drag >= 1.0:
		_captain.blend(CrewFigure.Pose.PINNED, CrewFigure.Pose.STRUGGLING, strain)
	elif drag > 0.0:
		_captain.blend(CrewFigure.Pose.REACHING, CrewFigure.Pose.PINNED, drag)
	else:
		_captain.blend(CrewFigure.Pose.SEATED, CrewFigure.Pose.REACHING, turn)
