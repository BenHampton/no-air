# No Air: code style

The rules for code, scenes, shaders and tool scripts in this repo. Written for coding agents and for a developer who knows programming but is new to Godot.

- This file is the source of truth for style. `AGENTS.md` carries a summary and the project facts (stack, world scale, art direction).
- Where this file is silent, follow the official [GDScript style guide](https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_styleguide.html) and [Best practices](https://docs.godotengine.org/en/stable/tutorials/best_practices/index.html) for Godot 4.7. Where the two disagree, this file wins; those places are marked "differs from the official guide".
- Some existing code predates a rule. Bring it in line when you are already changing those lines; do not make style-only edits to files outside your task.

## GDScript

### Formatting

- Tabs for indentation, LF line endings, one trailing newline, no trailing whitespace.
- Lines are at most 100 columns, counting a tab as 4.
- Two blank lines between functions; one blank line between the groups listed under "Script layout" and between logical steps inside a function.
- One statement per line. `and`, `or`, `not`, never `&&`, `||`, `!`.
- Double quotes. Floats always have a digit on both sides of the point (`0.5`, `2.0`), including in `@export` defaults.
- A call or constructor that does not fit on one line puts each argument on its own line at one extra indent, with the closing bracket on its own line (differs from the official guide, which uses two indents). Multi-line arrays, dictionaries and enums end with a trailing comma; multi-line calls do not.

```gdscript
collision.transform = Transform3D(
	Basis(Vector3.UP, angle),
	Vector3(x, ground, z)
)
```

### Naming

| Thing | Style | Example |
| --- | --- | --- |
| Files and folders | `snake_case` | `player_camera.gd`, `space_sky.gdshader` |
| `class_name`, nodes, enums, preloaded script or scene constants | `PascalCase` | `Generator`, `MainBayLight` |
| Functions, variables, signals, input actions | `snake_case` | `suit_air`, `move_forward` |
| Constants, enum members | `CONSTANT_CASE` | `PITCH_LIMIT` |
| Private members | leading `_` | `_press_tween`, `_find_interactable()` |

- A member is private unless another script uses it. `@onready` node references are private unless deliberately exposed (`Ship.generator`).
- Signals are past tense and say what happened, not what should happen next: `target_changed`, not `update_prompt`.
- Handlers written only to receive a signal are `_on_<source>_<signal>`. Connecting straight to an existing method with a matching signature is fine (`target_changed.connect(_hud.set_prompt)`).
- Acronyms are words: `Hud`, not `HUD`.
- Identifiers use American spelling to match the engine API (`color`, `center`). Comments and docs use British spelling, as `docs/` does.
- Durations are seconds and end in `_time` (`decay_time` is "seconds from full to empty"). Air and charge buffers are fractions from 0.0 to 1.0. Distances are metres, angles are radians unless the name ends in `_degrees`.

### Script layout

Every script follows this order. Leave out the groups it does not need.

```gdscript
class_name Generator          # only if another script needs the type
extends Node3D
## One to three lines: what this node is responsible for.

signal stalled

enum State { RUNNING, STALLED }

const MIN_LIGHT: float = 0.1

@export var decay_time: float = 90.0

var charge: float = 0.0       # public

var _press_tween: Tween       # private

@onready var _button: Node3D = $Button


func _ready() -> void:        # built-in callbacks, in the order below
	pass


func interact() -> void:      # public methods
	pass


func _update_gauge() -> void: # private methods
	pass
```

- Built-in callbacks go in this order: `_init`, `_enter_tree`, `_ready`, `_process`, `_physics_process`, then the rest (`_unhandled_input`, `_exit_tree`, ...).
- Every script has the `##` summary directly under `extends`.
- A variable used by one function is a local in that function, declared next to its first use.

### Static typing

Everything is typed. `project.godot` sets `debug/gdscript/warnings/untyped_declaration` to Error, so a variable, parameter, signal parameter, return value or loop variable without a type stops the script from loading.

- Functions always declare a return type, `-> void` included.
- Use `:=` when the right-hand side names its own type: a constructor, `.new()`, `preload`, a typed function call, an `as` cast. This covers almost every local.
- Write the type out for members, exports and constants initialised with a literal (`var suit_air: float = 1.0`, `const LOW_AIR: float = 0.25`), for every `@onready`, and wherever the right-hand side is a `Variant` (`Callable.call()`, `get()`, indexing an untyped array).

```gdscript
var noise := FastNoiseLite.new()               # good: type is on the line
var ground: float = height_at.call(x, z)       # good: call() returns Variant
var ground := height_at.call(x, z)             # bad: does not compile
@onready var _prompt := $Prompt                # bad: infers Node, not Label
```

- Collections are typed: `Array[OmniLight3D]`, `Dictionary[String, int]`, packed arrays for bulk numbers. `for i in count:` and loops over typed arrays need no annotation; loops over untyped data do (`for key: String in data:`).
- Use the typed maths functions: `minf`, `maxf`, `clampf`, `lerpf`, `floori`, `absf`. The untyped ones (`min`, `clamp`, `floor`, `abs`) return `Variant`.
- Never call a method or read a property through an untyped expression such as `$Light.light_energy`. Put the node in a typed variable first.
- `as` returns `null` without an error when the type does not match. Use it only to narrow a value that may legitimately be something else, and null-check the result or guard with `is`. For a node the scene guarantees, declare the type on the variable instead, which fails loudly at load:

```gdscript
@onready var _body: CharacterBody3D = get_parent()                     # good
@onready var _body: CharacterBody3D = get_parent() as CharacterBody3D  # bad: wrong parent becomes null
```

### `class_name` and `preload`

- Add `class_name` when another script needs the type: to type a reference, call its methods or read its state. The name is the file name in PascalCase (`hud.gd` is `Hud`). Scripts nobody refers to by type have none.
- Do not preload a script into a constant to get its type; use `class_name`.
- `preload` is for resources: a scene instanced at runtime, a shared material. Store it in a typed `PascalCase` constant at the top of the script. No `load()` and no `res://` strings anywhere else; a resource a scene can assign comes in through an `@export` (as `Terrain.material` does).

### Comments

- `##` doc comments: the script summary, any export whose unit or meaning is not plain from its name, and any public method with a contract the signature does not show (must be awaited, world space or local space, the signature of a `Callable` parameter).
- `#` comments say why, not what: the reason for a constant, an engine quirk, a non-obvious formula. On their own line above the code; inline only for a few words.
- No commented-out code, no `print` left in, no `TODO` without the milestone it belongs to.

### Exports, constants and numbers

- A value someone will tune by playing is an `@export` on the node that uses it, with the default in the script. The tables in `docs/SPEC.md` list those defaults; changing one changes both in the same commit.
- A fixed value is a `const`.
- A bare numeric literal is allowed only when it is 0, 1, 2, 0.5 or -1 in plain arithmetic, or a one-off nobody will tune (an epsilon, a noise offset) with a comment saying what it is. Durations, distances, speeds, colours and thresholds always get a name.
- Group related exports with `@export_group` once a script has more than about eight.
- Scenes override an export only when that instance must differ from the script default.

### Node references

- Reference nodes through typed `@onready` variables at the top of the script. No `$Path` or `get_node()` inside function bodies.
- `$Child` and `$Child/Grandchild` are fine. For anything deeper, or any node in a Control layout that is likely to be re-nested, mark the node "Access as Unique Name" and use `%Name` (`unique_name_in_owner = true` in the `.tscn`).
- A script only addresses nodes in its own scene. To reach something inside an instanced scene, that scene's root script exposes it.

```gdscript
$Player/Head/Camera/Interactor.target_changed.connect(_hud.set_prompt)  # bad: main reaching into player.tscn
_player.interactor.target_changed.connect(_hud.set_prompt)             # good: Player exposes `interactor`
```

- A node elsewhere in the same scene (not a descendant) is handed in as a typed export assigned in the scene, `@export var sun: DirectionalLight3D`, not found by path.
- A child script may refer upward only to its direct parent or to `owner` (its scene root). No `../..`, no `/root/...`, no `find_child()`, no paths built from strings.

### Communication between nodes

- Down the tree: direct method calls and reads of public variables.
- Up the tree: signals. A child never calls methods on its parent.
- Sideways: never. The nearest common ancestor wires siblings together in its `_ready()` (`game.gd` connects the interactor to the HUD).
- When a child needs data from its parent, the parent passes it in as an argument or a `Callable`, documented in the method's `##` comment (`Rocks.scatter(height_at)`).
- Connect signals in code, not in the editor's Node dock, so every connection can be found with grep. Scenes contain no `[connection]` entries.
- Each piece of state has one owner (`Generator.charge`, `Ship.air`, `Game.suit_air`). Other scripts read public variables but only the owner assigns them; changes from outside go through a method. UI owns no game state: it is told what to show.
- The one case where a parent assigns a child's public variable is an input the child only reads. Its `##` comment says who sets it ("Set by Main every frame").

### Input

- Only named actions from the `[input]` section of `project.godot` (`move_forward`, `jump`, `interact`, ...). Add a new action there in the same change that first uses it.
- No keycodes and no key names in scripts, including in prompt text.
- One-off presses are handled in `_unhandled_input()` with `event.is_action_pressed()`. Held state and movement axes are polled with `Input` in `_physics_process()`.
- Allowed exceptions: `jump` is polled in `_physics_process()` because it has to be resolved against `is_on_floor()` in the same tick; the built-in `ui_cancel` action and a left click release and recapture the mouse in `player_camera.gd`; the digit buttons of `scenes/ui/keypad_panel.tscn` carry `Shortcut` resources with the `physical_keycode` of their number key (top row and numpad), because typing a code is typing digits, not an action to rebind.
- Call `get_viewport().set_input_as_handled()` when an event is consumed and must not reach anything else.

### `_process` and `_physics_process`

- `_physics_process`: moving physics bodies, reading ray casts and anything else that depends on collision state.
- `_process`: visuals, camera effects, UI, and the air simulation (charge, ship air, suit air).
- Every rate is multiplied by `delta`. Smoothing uses `1.0 - exp(-rate * delta)` as the lerp weight, never a constant weight, which would change with the frame rate.
- Compare a float with `==` only against a value it has just been clamped to (`maxf(x, 0.0)` then `x == 0.0`). Otherwise use `is_equal_approx()`.
- A script with nothing to do per frame has no per-frame callback. To stop a node, call `set_process(false)` or `set_physics_process(false)` on it.

### `await` and tweens

- A function that contains `await` is a coroutine. Its `##` comment says so, and callers `await` it unless they mean to fire and forget.
- Firing a coroutine from a per-frame callback is allowed only behind a flag that stops it starting twice (`_dead` in `game.gd`).
- After an `await`, the scene may have changed. Do not touch nodes outside your own scene after one without checking `is_instance_valid()`.
- Create tweens with `create_tween()` on the node that owns the animated property, so the tween dies with the node. Never `get_tree().create_tween()`.
- A tween that can be retriggered is kept in a member and killed before it is rebuilt (`_press_tween` in `generator.gd`).
- One-shot delays use `tween_interval()` or `await get_tree().create_timer(t).timeout`. Anything that accumulates over time (air, charge) is advanced with `delta` in `_process`, never with timers.

### Errors and assertions

- A node the scene must contain is a typed `@onready`; a missing or wrong node then fails at load. Do not add null checks for things the scene guarantees.
- `assert(condition, "message")` for programmer mistakes, such as an export that must be positive. Asserts are removed from release builds, so the condition must have no side effects.
- `push_error("...")` and an early return for a failure the game has to survive in a release build. `push_warning()` for something recoverable that should be looked at.
- Never ignore a warning with `@warning_ignore` without a comment giving the reason.

### Not allowed, and the exceptions

| Not allowed | Why | Exception |
| --- | --- | --- |
| Autoload singletons | Global state that any script can change | Only once two unrelated systems need the same state, and after asking |
| Groups, `call_group()`, `get_nodes_in_group()` | Hidden, untyped coupling | None yet |
| String-based access: `call()`, `get()`, `set()`, `has_method()`, `connect("name", ...)` | Not type checked, breaks silently on rename | The interactable contract below; property paths in `tween_property()`; `set_shader_parameter()` with the name in a `StringName` constant |
| Magic numbers | See "Exports, constants and numbers" | |
| Addons, new dependencies | See `AGENTS.md` | After asking |

The interactable contract is the one piece of duck typing in the project. An interactable is any node with an `interact() -> void` method and a `prompt: String` variable; the ray may hit one of its children. `scripts/player/interactor.gd` is the only script that looks these up by name. Do not copy the pattern for anything else.

## Scenes and nodes

### Naming and scripts

- Scene files are `scenes/<area>/<name>.tscn`. The root node is the file name in PascalCase (`ship.tscn` has root `Ship`), and an instance keeps that name unless there are several.
- Nodes are named for their role (`Sun`, `MainBayLight`, `AirGaugePivot`). Add the type only to tell siblings apart (`SuitAir` and `SuitAirLabel`).
- A scene root has at most one script, named after the scene and in the mirrored folder: `scenes/ship/ship.tscn` and `scripts/ship/ship.gd`.
- A child node gets its own script only for a self-contained behaviour inside that scene (`Head` has `player_camera.gd`, `Generator` has `generator.gd`). It is named for the behaviour and lives in the same `scripts/<area>/` folder.
- Move a node into its own scene when it is needed in a second place or instanced at runtime, not before.

### Composition

- `scenes/main.tscn` composes the game from instanced scenes. Its root script is the only place that knows about the player, the ship and the HUD together.
- A scene must run on its own (`godot --path . res://scenes/ship/ship.tscn`) without errors. Anything it needs from outside is passed in by whoever instances it.
- A node is a child of another only if removing the parent should remove it too.

### What goes in the `.tscn` and what is built in code

- In the scene: everything fixed at design time. Node structure, transforms, collision shapes, lights, materials, UI layout, greybox CSG.
- In code: only what is procedural or driven by a count or seed (terrain mesh, rocks, the boundary wall).
- Nodes built in code have all their properties set before `add_child()`. Keep a reference in a variable if they are needed later; do not look them up by name.
- Materials and meshes stay as sub-resources of the scene that uses them until a second scene needs one. Then move it to `assets/materials/<name>.tres`.
- Never scale a physics body or collision shape non-uniformly. Bake the size into the shape and scale only the visual (see `rocks.gd`).
- HUD controls never take mouse input: `mouse_filter = 2` on anything that is not a `Label`.
- If code has to repeat a value that lives in a scene (`Ship.INTERIOR` repeats the size of `Hull/Interior`), a comment names the node it must match.

### Hand-editing `.tscn` files

Scenes are text and may be edited by hand. Godot rewrites the file when the scene is saved from the editor, so match what it writes.

- Header is `[gd_scene format=3]`. Do not write `load_steps` or invent `uid="uid://..."` values; keep a `uid` the editor has added.
- Order: `ext_resource` entries, `sub_resource` entries (a sub-resource comes before anything that uses it), nodes with parents before children.
- `ext_resource` ids are `"<n>_<short_name>"`, numbered in order (`"2_generator"`). `sub_resource` ids are `"<Type>_<snake_name>"` (`"BoxMesh_air_gauge"`), with `Material_` for a `StandardMaterial3D`. Ids are unique within the file. Leave existing ids alone, including random ones the editor generated (`"1_ohy15"`).
- Every declared resource is used and every `ExtResource("...")` or `SubResource("...")` points at a declared id.
- Write only properties that differ from the node's default.
- Node names and paths are an API. Before renaming, moving or deleting a node, search for its name (`grep -rn "GaugePivot" scripts scenes`) and change the scripts in the same commit.
- Every `.gd` and `.gdshader` has a `.uid` file beside it, and every imported asset an `.import` file. Godot creates them; commit them, and move or rename them together with their file.

### Collision layers

Everything is on the default layer 1 and mask 1 today, and stays there until a node has to be filtered. When that happens, use this allocation, add the names to `project.godot` under `[layer_names]` (`3d_physics/layer_1="world"`, ...) in the same change, and extend this table before using a fifth layer.

| Layer | Name | Contents |
| --- | --- | --- |
| 1 | `world` | Terrain, rocks, boundary wall, ship hull, anything solid and static |
| 2 | `player` | The player body |
| 3 | `interactable` | Bodies the interact ray should find: buttons, parts, repair points |
| 4 | `trigger` | `Area3D` volumes: airlock, scripted events |

The interact ray keeps `world` in its mask so that walls block it.

## Project structure

```
project.godot            engine config, input map, physics, GDScript warnings
scenes/<area>/           .tscn files; scenes/main.tscn is the entry scene
scripts/<area>/          .gd files, same <area> folders as scenes/
assets/shaders/          .gdshader files
assets/materials/        shared .tres materials (create when first needed)
assets/models/<cat>/     .glb, generated by tools/blender
assets/source/<cat>/     .blend, generated; hidden from Godot by .gdignore
assets/previews/         preview renders and README, generated
assets/audio/<set>/      .wav, generated by tools/audio
tools/                   Python scripts that generate assets; hidden from Godot by .gdignore
  blender/  audio/
docs/                    SPEC.md, STORY.md, CODE_STYLE.md
```

- Scripts live in `scripts/`, never beside their scene (differs from the official guide, which groups by scene). `scripts/<area>/` mirrors `scenes/<area>/`; current areas are `creatures`, `intro`, `player`, `ship`, `ui`, `world`.
- A root script has the same base name as its scene.
- No new top-level folder without asking. `.godot/` is generated and never edited or committed.

## Shaders

- One effect per file in `assets/shaders/`, named for what it draws.
- `shader_type` on line 1, then a `//` comment saying what the shader does and what it expects from the scene.
- Tabs, braces on the same line, 100 columns, floats written with a decimal point.
- Uniforms and functions are `snake_case`; uniforms are declared at the top in groups separated by a blank line. Every uniform has a default that gives the intended look. Colours carry `source_color`, bounded values carry `hint_range`, and angles exposed in degrees end in `_degrees`.
- Anything worth tuning is a uniform. Literals are fine inside hash and noise functions.
- The `ShaderMaterial` is a sub-resource of the scene that uses it. Scripts set uniforms with `set_shader_parameter()` and keep the uniform name in a `StringName` constant.

## Blender tool scripts

The module docstring of `tools/blender/common.py` is the reference; this is the short version.

- One asset per file: `tools/blender/<category>/<asset>.py`. The file name is the name of the `.blend`, `.glb` and preview it produces.
- Each asset script has a one-line docstring, a `META` dict (`based_on` and `references` are required), a `build()` that returns the root object, and ends with `if __name__ == "__main__": run(__file__, build, META)`.
- Geometry is built with the `common.Mesh` helpers and coloured with `PALETTE` keys. A new colour is added to `PALETTE`, never created in an asset script.
- Metres, +Y is the asset's front, +Z up, origin at the centre of the base.
- Object names are `PascalCase`; they become Godot node names that scripts depend on. A moving part is a separate child object with its origin at the pivot, described in `META["notes"]`.
- Python is PEP 8 with 4 spaces and a 120-column limit. Standard library and Blender's bundled modules only. The same applies to other generators under `tools/` (for example `tools/audio/`), which also start with a docstring giving the command that runs them and produce the same output on every run.
- Everything under `assets/models/`, `assets/source/`, `assets/previews/` and `assets/audio/`, and `tools/blender/manifest.json`, is generated. Change the script, rebuild, and commit the script with its outputs.

```sh
blender --background --python tools/blender/<category>/<asset>.py   # one asset
blender --background --python tools/blender/build_all.py            # all of them
```

## Verification

Run all three after any change to a script, scene, shader or `project.godot`:

```sh
godot --path . --headless --import
godot --path . --headless --quit-after 120
find scripts -name '*.gd' -exec godot --path . --headless --check-only -s {} \;
```

- The first imports assets and refreshes the class cache. The second runs the main scene for 120 frames and reports load and runtime errors. The third parses every script, including ones no scene uses yet, which the first two do not load.
- Clean means none of them prints a line containing `ERROR` or `WARNING`. Godot exits with status 0 even when scripts fail to parse, so read the output.
- Ordinary GDScript warnings (unused variable, shadowed name and so on) show only in the editor's script panel, not in headless output. Only warnings set to Error in `project.godot` reach these commands.
- To check a scene other than main: `godot --path . --headless --quit-after 120 res://scenes/<area>/<name>.tscn`.
- Headless runs exercise no input and render nothing. If a change affects how the game plays or looks, run `godot --path .` and try it, or say in your report that it was not played.

## Git

- A commit message is one or two plain sentences, starting with an imperative verb and ending with a full stop, that say what the change adds or fixes. For example: "Add the moon world: cratered terrain with edge hills and a boundary wall, scattered rocks, a procedural star sky with sun and planet, and zero-drag physics defaults."
- No bullet lists, no body, no `feat:` style prefixes, no `Co-Authored-By` or other trailers.
- One commit per coherent change. Scene renames and the script edits they force go together.
- Agents do not commit or push unless asked.
