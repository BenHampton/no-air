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
- Flashlight on F.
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
- Some repairs can only be done at night, each for a reason the player can see (the story gives the reasons). Night repairs come later and are harder: the cold allows only short dashes from the ship, in the dark, with the creature about. Trying one by day tells the player to come back after dark.
- Completing the last repair triggers the ending (launch or rescue).
- Death restarts from the last completed repair.

### Day and night

The moon turns fast: a full cycle takes a few minutes. Day is for long surface trips; night is cold and is when the horror happens.

- The sun moves across the sky and sets. At night the surface is lit only by stars and the planet, which is close to black.
- The player carries a flashlight, toggled with F. Without it, night outside shows little more than the horizon and large shapes, and the ship interior is dark at night or when generator charge is low. Gauges and the generator button glow, so they stay readable.
- The flashlight runs on a battery: 120 s of light from full. It recharges in 20 s inside the ship while the generator runs, whether the light is on or off. Below 20% the beam dims and flickers; at zero it goes out and will not switch on until it has some charge.
- The clock is visible in the world (light through the cockpit window, a clock or indicator in the ship), so the player can plan a trip before sunset.

| Value | Default |
| --- | --- |
| Day length | 240 s |
| Night length | 180 s |
| Dusk / dawn transition | 20 s each, inside the lengths above |
| Time of day at the start of a run | Mid-morning |

### Cold (suit warmth)

A fourth buffer next to the three air buffers. It limits night trips more tightly than suit air does.

| Buffer | Fills when | Drains when | At zero |
| --- | --- | --- | --- |
| Suit warmth | Player is inside the ship with the generator running, or outside in daylight | Player is outside at night; slowly inside the ship at night while the generator is stalled | Player freezes to death |

| Value | Default |
| --- | --- |
| Warmth, full to empty outside at night | 40 s |
| Warmth, full to empty inside a ship with a stalled generator at night | 120 s |
| Warmth refill | 15 s |

Freezing uses the same death and restart as running out of air, with its own message. The HUD shows warmth next to suit air, and the screen frosts at the edges as it falls.

### Horror element

- Night is when it happens. Something is out there after dark: it bangs on the hull, scrapes along it, and makes noises out on the surface, at random intervals. The sounds are positional, so the player can tell which wall or which direction.
- The creature is glimpsed, never met: a shape at a distance at night, on a ridge or beside a rock, gone when the player gets close or looks away and back. It does not chase or attack in the base game, so there is still no enemy AI. Cold and air are what kill.
- Night events get more frequent and closer as the story goes on.
- Low air causes hypoxia: vision narrows, sound distorts, and the player starts seeing and hearing things that may not be there. This keeps it uncertain whether the creature is real.
- Details and escalation in `docs/STORY.md`.

### HUD

Minimal: suit air gauge, suit warmth gauge, flashlight battery gauge, crosshair dot, interaction prompt. Generator charge and ship air are read from the ship itself.

### Intro

- A cutscene of the crash, `scenes/intro/crash_intro.tscn`, plays when the player picks New game in the main menu, and only then. Continue goes straight to the game, and a death or a checkpoint reload never replays it. It does not read or write the checkpoint.
- `skip` (Space, Enter or Escape) ends it at once and starts the game. A small "[key] Skip" hint sits in the bottom right corner. `skip` is ignored for the first 0.6 s, so the key that started the game does not also skip.
- Seven shots cut together, then black. Exterior shots are near-silent; sound comes back on the cuts inside. Once the cabin air has gone, the World audio bus is muffled the way hypoxia muffles it in the game, and it is restored when the intro ends, however it ends.
- The story it tells, the crew and the waypoint (K-7719) are in `docs/STORY.md`.

| # | Shot | Starts (s) | Length (s) | What happens |
| --- | --- | --- | --- | --- |
| 1 | Cruise (outside) | 0.0 | 6.5 | The Kestrel over the moon. Radio check-in with Control as subtitles |
| 2 | Radar (cockpit) | 6.5 | 6.0 | The check-in goes on over the console and radar scope. At 11.3 s a contact appears close in, a proximity alarm sounds and the last radio line is cut off |
| 3 | Strike (outside) | 12.5 | 4.5 | A comet comes in from off screen and hits at 13.9 s. Silent. Flash, plates and ice; the ship is knocked into a tumble. No radio from here on |
| 4 | Breach (cockpit) | 17.0 | 11.0 | Klaxon and sparks. The wall tears open at 20.2 s. The surveyor is pulled out by 22.2 s. A ceiling member wedges across the hole. The captain is dragged from the seat and pinned against it from 22.6 s, struggling, while loose things fly out past them, and is still pinned when the shot ends. The air and the sound go over 6.6 s |
| 5 | Drift (outside) | 28.0 | 6.5 | The surveyor falls away into the dark. Silent |
| 6 | Eject (surface, close) | 34.5 | 2.4 | The ship hits the ground at 35.1 s. The captain is thrown out of the breach, crosses the frame tumbling and is out of it by 36.2 s. The ship bounces on out of the frame |
| 7 | Impact (surface, wide) | 36.9 | 7.3 | The ship comes down again at 37.9 s and ploughs on, a wing tears off at 38.7 s, a hull plate hits the camera |
| | Black | 44.2 | 5.0 | "Crew aboard: 1", then the game fades in |

Everything the breach takes is fast: a loose thing crosses the cabin in 0.42 s and the surveyor is out of sight 0.32 s after letting go.

Radio lines, shown in the HUD's subtitle style at 1.2, 4.3, 6.8 and 9.4 s, with the contact line at 11.3 s. The voices are the radio noise clips, not recorded speech.

1. KESTREL: Control, Kestrel. Waypoint K-7719, on time. All systems nominal.
2. CONTROL: Kestrel, Control. Copy K-7719. You are clear to begin descent.
3. KESTREL: Copy, Control. Crew of three, all well. Starting descent checks.
4. CONTROL: Understood, Kestrel. Your track is clear all the way to the—
5. KESTREL: Contact, close. Where did that—

Every duration, time and line above is an `@export` on the intro scene's root or on the shot it belongs to.

## Milestones

| # | Milestone | Contents |
| --- | --- | --- |
| 0 | Scaffold (current) | Project, docs, player movement and camera, greybox ship, terrain |
| 1 | Air loop | Interaction raycast, generator pumping, three air buffers, death and restart, HUD |
| 2 | Repairs | Carryable parts, repair points, win condition |
| 3 | Surface | Points of interest, airlock, final terrain layout |
| 4 | Night and horror | Day/night cycle, cold, night sounds and creature glimpses, hypoxia effects |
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
