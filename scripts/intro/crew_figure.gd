class_name CrewFigure
extends Node3D
## A suited crew member in the crash intro. The model has no skeleton: its
## limbs are separate objects, turned here to blend between a few fixed
## poses. The node's origin is the middle of the body, 1 m above the soles,
## so that turning the node tumbles the figure about itself; it faces -Z.

enum Pose {
	STANDING,
	SEATED,
	REACHING,
	BRACED,
	HANGING,
	FLAIL_OPEN,
	FLAIL_TUCKED,
	PINNED,
	STRUGGLING,
}

## Rotations in degrees for each Pose, in the order of _limbs: left arm and
## forearm, right arm and forearm, left leg and shin, right leg and shin.
## X swings a limb forward, Z swings it out to the side.
const POSES: Array[Array] = [
	[
		Vector3(0.0, 0.0, 0.0), Vector3(0.0, 0.0, 0.0),
		Vector3(0.0, 0.0, 0.0), Vector3(0.0, 0.0, 0.0),
		Vector3(0.0, 0.0, 0.0), Vector3(0.0, 0.0, 0.0),
		Vector3(0.0, 0.0, 0.0), Vector3(0.0, 0.0, 0.0),
	],
	[
		Vector3(50.0, 0.0, 0.0), Vector3(40.0, 0.0, 0.0),
		Vector3(50.0, 0.0, 0.0), Vector3(40.0, 0.0, 0.0),
		Vector3(85.0, 0.0, -6.0), Vector3(-80.0, 0.0, 0.0),
		Vector3(85.0, 0.0, 6.0), Vector3(-80.0, 0.0, 0.0),
	],
	[
		Vector3(60.0, 0.0, -85.0), Vector3(15.0, 0.0, 0.0),
		Vector3(70.0, 0.0, 0.0), Vector3(50.0, 0.0, 0.0),
		Vector3(85.0, 0.0, -6.0), Vector3(-80.0, 0.0, 0.0),
		Vector3(85.0, 0.0, 6.0), Vector3(-80.0, 0.0, 0.0),
	],
	[
		Vector3(105.0, 0.0, -12.0), Vector3(25.0, 0.0, 0.0),
		Vector3(125.0, 0.0, 14.0), Vector3(15.0, 0.0, 0.0),
		Vector3(14.0, 0.0, -10.0), Vector3(-18.0, 0.0, 0.0),
		Vector3(-12.0, 0.0, 10.0), Vector3(-10.0, 0.0, 0.0),
	],
	[
		Vector3(172.0, 0.0, -8.0), Vector3(8.0, 0.0, 0.0),
		Vector3(168.0, 0.0, 8.0), Vector3(10.0, 0.0, 0.0),
		Vector3(-12.0, 0.0, -9.0), Vector3(-25.0, 0.0, 0.0),
		Vector3(-4.0, 0.0, 9.0), Vector3(-40.0, 0.0, 0.0),
	],
	[
		Vector3(40.0, 0.0, -80.0), Vector3(30.0, 0.0, 0.0),
		Vector3(110.0, 0.0, 55.0), Vector3(20.0, 0.0, 0.0),
		Vector3(35.0, 0.0, -22.0), Vector3(-25.0, 0.0, 0.0),
		Vector3(-20.0, 0.0, 18.0), Vector3(-45.0, 0.0, 0.0),
	],
	[
		Vector3(120.0, 0.0, -25.0), Vector3(75.0, 0.0, 0.0),
		Vector3(60.0, 0.0, 40.0), Vector3(60.0, 0.0, 0.0),
		Vector3(70.0, 0.0, -10.0), Vector3(-95.0, 0.0, 0.0),
		Vector3(30.0, 0.0, 12.0), Vector3(-70.0, 0.0, 0.0),
	],
	[
		Vector3(20.0, 0.0, -95.0), Vector3(30.0, 0.0, 0.0),
		Vector3(160.0, 0.0, 30.0), Vector3(10.0, 0.0, 0.0),
		Vector3(10.0, 0.0, -18.0), Vector3(-10.0, 0.0, 0.0),
		Vector3(-5.0, 0.0, 18.0), Vector3(-15.0, 0.0, 0.0),
	],
	[
		Vector3(-65.0, 0.0, -40.0), Vector3(45.0, 0.0, 0.0),
		Vector3(150.0, 0.0, 45.0), Vector3(25.0, 0.0, 0.0),
		Vector3(28.0, 0.0, -10.0), Vector3(-45.0, 0.0, 0.0),
		Vector3(-16.0, 0.0, 22.0), Vector3(-5.0, 0.0, 0.0),
	],
]

## Whether the figure wears the captain's orange stripes.
@export var command_stripe: bool = false
@export var start_pose: Pose = Pose.STANDING

@onready var _stripe: MeshInstance3D = $Model/CrewSuit/CommandStripe
@onready var _limbs: Array[Node3D] = [
	$Model/CrewSuit/ArmLeft,
	$Model/CrewSuit/ArmLeft/ForearmLeft,
	$Model/CrewSuit/ArmRight,
	$Model/CrewSuit/ArmRight/ForearmRight,
	$Model/CrewSuit/LegLeft,
	$Model/CrewSuit/LegLeft/ShinLeft,
	$Model/CrewSuit/LegRight,
	$Model/CrewSuit/LegRight/ShinRight,
]


func _ready() -> void:
	_stripe.visible = command_stripe
	blend(start_pose, start_pose, 0.0)


## Puts the limbs `weight` of the way from one pose to another.
func blend(from: Pose, to: Pose, weight: float) -> void:
	for i in _limbs.size():
		var a: Vector3 = POSES[from][i]
		var b: Vector3 = POSES[to][i]
		_limbs[i].rotation_degrees = a.lerp(b, weight)
