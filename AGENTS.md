# No Air

Short first-person, low-poly survival game with a horror element, targeting Steam. You are an astronaut in a crashed ship on a moon, keeping a failing air generator alive by hand while you repair the ship and escape.

- Design and scope: `docs/SPEC.md` (source of truth; update it when a design decision changes)
- Story: `docs/STORY.md`

## Stack

- Godot 4 (4.4 or later), GDScript only, Forward+ renderer
- No addons or plugins yet. Ask before adding one (GodotSteam is planned for the Steam milestone)
- No test framework yet. Validation is running the game

## Commands

Requires the `godot` binary on PATH (`brew install --cask godot`).

```sh
godot --path .                      # run the game
godot --path . --editor             # open the editor
godot --path . --headless --quit    # import + parse check, prints script errors
```

After changing scripts or scenes, run the headless check and fix anything it reports.

## Layout

```
project.godot        engine config, input map, physics settings
scenes/              .tscn files; main.tscn is the entry scene
  player/  ship/
scripts/             .gd files, mirroring scenes/
  player/  ship/  world/
assets/              models, textures, audio (none yet)
docs/                SPEC.md, STORY.md
```

## Conventions

- GDScript style guide: tabs, `snake_case` files/functions/variables, `PascalCase` node and class names, static typing everywhere (`var x: float`, `:=`, typed returns)
- One script per scene root or per self-contained behaviour. Scripts live in `scripts/`, not next to scenes
- Tunable values are `@export` variables on the node that uses them, not constants buried in code. The numbers in `docs/SPEC.md` are the defaults
- Input goes through named actions in the input map (`move_forward`, `move_back`, `move_left`, `move_right`, `jump`, `sprint`, `interact`). No hard-coded keycodes
- Nodes talk upward with signals and downward with direct calls. No autoload singletons until two unrelated systems need the same state
- World scale is 1 unit = 1 metre. The player is 1.8 m tall with eyes at 1.6 m
- Level geometry is greyboxed with CSG nodes (`use_collision = true`) until real low-poly models replace it
- Scenes are hand-editable text: keep node names stable, since scripts reference them by path
- Art direction: low-poly, flat shaded, no textures beyond flat colours unless the spec says otherwise

## Assets

- Models are made in Blender and exported as glTF binary (`.glb`) into `assets/models/`. Keep the source `.blend` files in `assets/source/`
- Blender units are metres, +Y forward and +Z up on export (the glTF exporter converts to Godot's Y-up), origin at the base of the object, transforms applied
- Flat shading, flat-colour materials, no textures unless the spec says otherwise
- Collision comes from Godot (simple shapes or the `-col` / `-colonly` name suffixes), not from high-detail meshes

## Scope rules

- Build only what the current milestone in `docs/SPEC.md` calls for
- `.godot/` is generated; never edit or commit it
