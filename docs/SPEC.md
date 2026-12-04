# No Air: base game spec

Working title "No Air" (alternative: "Last Breath"). Check Steam for name clashes before the store page goes up.

## Pitch

You are an astronaut in a crashed ship on an airless moon. The air generator is damaged and only runs while you pump it by hand. Pump it full and you buy yourself a short window to leave it, find parts, and repair the ship. Stay away too long and the air runs out.

- First-person, single-player, low-poly
- One sitting: 30 to 60 minutes
- Tone: tense, lonely survival with a horror element
- Engine: Godot 4, GDScript
- Platform: Steam (Windows first, macOS and Linux if cheap)

## Core loop

1. Pump the generator to build charge.
2. Leave to do a task (find a part, repair a system) while the charge decays.
3. Get back before the air runs out. Pump again.
4. Each repair moves the escape forward and makes the next trip longer or riskier.

The tension comes from one question the player keeps asking: "do I have enough air to do one more thing?"

## Systems

### Air (three buffers)

Air flows generator charge -> ship air -> suit air. Each buffer buys time for the next, so a mistake is felt gradually and not as an instant death.

| Buffer | Fills when | Drains when | At zero |
| --- | --- | --- | --- |
| Generator charge | Player presses the pump button | Always, slowly | Generator stalls |
| Ship air | Generator is running | Generator is stalled | Player starts breathing suit air inside the ship |
| Suit air | Player is inside the ship and ship air is above zero | Player is outside the ship, or the ship has no air | Player suffocates |

Suit air is the only thing that kills: the ship running out of air starts the last countdown and does not end the run on its own.

Starting values (all `@export`, expect to tune them by playing):

| Value | Default |
| --- | --- |
| Charge added per button press | 4% |
| Generator charge at the start of a run | 60% |
| Charge needed to restart a stalled generator | 20% |
| Charge decay, full to empty | 90 s |
| Ship air, full to empty with generator stalled | 60 s |
| Ship air refill, empty to full with generator running | 30 s |
| Suit air, full to empty outside | 75 s |
| Suit refill inside the ship | 10 s |

### Generator

- A machine in the ship's main bay with one large button. `interact` pressed repeatedly adds charge; holding does nothing.
- Charge is shown on the machine itself (gauge, light colour, sound pitch), not only on the HUD.
- As charge falls the machine visibly and audibly struggles: lights dim, hum drops, alarms start below 25%.
- Stalled generator: needs a burst of presses to restart before it produces air again, so letting it die costs more than keeping it alive.
- Later in the game the decay rate increases, so the generator "dies" over the course of the story.

### Player

- Walk, sprint, jump, look. Low gravity (1.62 m/s^2): jumps are slow and long.
- `interact` (E) on whatever is under the crosshair within about 2 m.
- Carries one item at a time (a repair part).
- No combat, no inventory screen.

| Value | Default |
| --- | --- |
| Walk / sprint speed | 3.5 / 5.5 m/s |
| Jump velocity | 2.0 m/s (about 1.2 m high) |
| Eye height | 1.6 m |
| Field of view | 80 degrees |

### World

- One map: the wreck plus roughly 200 m of moon surface around it.
- Ship interior: cockpit, main bay (generator), airlock. Pressurised.
- Surface: vacuum. Crash debris and points of interest hold the repair parts, placed so that further parts need a fuller charge and a better plan.
- Black sky, hard sunlight, long shadows. Inside the ship: dim emergency lighting tied to generator charge.

### Repairs and winning

- Three to five repair tasks, each "bring part X to system Y and interact". Final list comes from `docs/STORY.md`.
- Completing the last repair triggers the ending (launch or rescue).
- Death restarts from the last completed repair.

### Horror element

- No enemy AI in the base game.
- Low air causes hypoxia: vision narrows, sound distorts, and the player starts seeing and hearing things that may not be there. The lower the air, the less the world can be trusted.
- Scripted events on the surface as the story escalates. Details in `docs/STORY.md`.

### HUD

Minimal: suit air gauge, crosshair dot, interaction prompt. Generator charge and ship air are read from the ship itself.

## Milestones

| # | Milestone | Contents |
| --- | --- | --- |
| 0 | Scaffold (current) | Project, docs, player movement and camera, greybox ship, terrain |
| 1 | Air loop | Interaction raycast, generator pumping, three air buffers, death and restart, HUD |
| 2 | Repairs | Carryable parts, repair points, win condition |
| 3 | Surface | Points of interest, airlock, final terrain layout |
| 4 | Horror | Hypoxia effects, scripted events |
| 5 | Story | Logs, radio, ending |
| 6 | Polish | Low-poly models replace greybox, audio, menus, settings, save |
| 7 | Steam | GodotSteam, achievements, store page, builds |

## Out of scope for the base game

Multiplayer, combat, crafting, procedural levels, VR, controller remapping UI, localisation.

## Open questions

- Final name.
- Does the ship have gravity plating, or is everything low gravity? (Currently low gravity everywhere.)
- Is there a pause while pumping, or does opening the menu keep the air draining?
- Controller support at launch?
