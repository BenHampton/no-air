# No Air

Short first-person, low-poly survival game with a horror element, targeting Steam. You are an astronaut in a crashed ship on a moon, keeping a failing air generator alive by hand while you repair the ship and escape.

- Design and scope: `docs/SPEC.md` (source of truth; update it when a design decision changes)
- Story: `docs/STORY.md`
- Code style: `docs/CODE_STYLE.md`

## Stack

- Godot 4 (4.4 or later), GDScript only, Forward+ renderer
- No addons or plugins yet. Ask before adding one (GodotSteam is planned for the Steam milestone)
- No test framework yet. Validation is running the game

## Commands

Requires `godot` and `blender` on PATH (`brew install --cask godot blender`).

```sh
godot --path .                      # run the game
godot --path . --editor             # open the editor
blender --background --python tools/blender/build_all.py   # rebuild every model and preview
```

After changing scripts, scenes or shaders, run the three verification commands in `docs/CODE_STYLE.md` ("Verification") and fix anything they report.

## Layout

```
project.godot        engine config, input map, physics settings
scenes/              .tscn files; main.tscn is the entry scene
  creatures/  intro/  player/  ship/  ui/
scripts/             .gd files, mirroring scenes/
  creatures/  intro/  player/  ship/  ui/  world/
assets/
  models/            .glb exports, by category (the only asset folder Godot imports models from)
  source/            .blend sources, by category
  previews/          screenshots of every model, by category; README.md is the index
  audio/  shaders/
tools/               generator scripts, not imported by Godot
  blender/           one Python script per model, plus common.py and build_all.py
  audio/             sound synthesis scripts
docs/                SPEC.md, STORY.md, CODE_STYLE.md
```

## Conventions

Code style is defined in `docs/CODE_STYLE.md`. Read it before writing or reviewing code, scenes, shaders or tool scripts; it is the source of truth and this list is only a reminder of the rules that matter most.

- Static typing everywhere. An untyped declaration is a parse error (`untyped_declaration` is set to Error in `project.godot`)
- Scripts live in `scripts/<area>/`, mirroring `scenes/<area>/`. Each script follows the layout order in the style guide
- Tunable values are `@export` variables with the defaults from `docs/SPEC.md`; fixed values are constants; no magic numbers
- Input goes through named actions in the input map, never keycodes
- Signals go up the tree, direct calls go down, and siblings are wired by their common parent. No autoloads, groups or string-based calls
- Node names and paths are an API: search the scripts before renaming or moving a node in a `.tscn`
- After every change, run the three verification commands in the style guide and fix anything they report

Project facts:

- World scale is 1 unit = 1 metre. The player is 1.8 m tall with eyes at 1.6 m
- Level geometry is greyboxed with CSG nodes (`use_collision = true`) until real low-poly models replace it
- Art direction: stylised medium-poly: round things are round and hard edges are lightly bevelled, smooth shaded with hard edges above 50 degrees (`common.py`). Rocks, wreck debris and terrain stay faceted. Models carry flat colours; surface detail (regolith, hull wear) comes from noise-only world-space shaders in Godot, never texture files ("Look" in the spec)

## Assets

- Models are made in Blender and exported as glTF binary (`.glb`) into `assets/models/`. Keep the source `.blend` files in `assets/source/`
- Blender units are metres, +Y forward and +Z up on export (the glTF exporter converts to Godot's Y-up), origin at the base of the object, transforms applied
- Smooth shading with sharp edges by angle (the `common.py` default; pass `smooth=False` for faceted parts), flat-colour materials, no textures. Godot adds surface detail with shaders, so models need no UVs for it
- Collision comes from Godot (simple shapes or the `-col` / `-colonly` name suffixes), not from high-detail meshes

## Scope rules

- Build only what the current milestone in `docs/SPEC.md` calls for
- `.godot/` is generated; never edit or commit it
