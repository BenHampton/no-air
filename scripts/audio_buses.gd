class_name AudioBuses
extends RefCounted
## Names of the audio buses in default_bus_layout.tres. World carries sounds
## in the scene (hull, surface, generator, airlock), Suit what is heard inside
## the helmet (breath, heartbeat, radio) and Ui the menus.

const MASTER: StringName = &"Master"
const WORLD: StringName = &"World"
const SUIT: StringName = &"Suit"
const UI: StringName = &"Ui"
