# No Air: base game spec

Working title "No Air" (alternative: "Last Breath"). Check Steam for name clashes before the store page goes up.

## Pitch

You are an astronaut in a crashed ship on an airless moon. The air generator is damaged and only runs while you pump it by hand. Pump it full and you buy yourself a short window to leave it, find parts, and repair the ship. Stay away too long and the air runs out.

- First-person, single-player, stylised medium-poly with flat base colours, grounded by realistic lighting and procedural surface detail (see "Look")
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
- Later in the game the decay rate increases, so the generator "dies" over the course of the story: each repair done scales the decay time by 0.85, and so does opening engineering (see "Aft sections").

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
- Ship interior: cockpit, main bay (generator), airlock, and aft of the bay a corridor with three sealed sections. Pressurised, apart from a section that is still sealed.
- Surface: vacuum. The debris field holds the cable and the pry bar and the captain's suit at the ridge foot holds the fuse; the other repair parts are in the aft sections. Further parts need a fuller charge and a better plan.
- The crash scar is a trench trailing behind the engines, with berms of thrown-up regolith along both flanks of the aft half of the hull and either side of the trench. Nothing of it stands in the way out of the airlock or on the walk to the mast.
- Black sky, hard sunlight, long shadows. Inside the ship: dim emergency lighting tied to generator charge.

### Aft sections

The hull is 24 m long (x -6 to 18 in the ship scene, nose at -x). An open archway in the main bay's rear wall leads to a corridor (x 6 to 13, 2 m wide) with crew quarters on the airlock side, engineering on the generator side and the survey lab across the end (x 13.2 to 17.7). Each is behind a door that starts shut, opens once and stays open.

| Section | Lock | Opens when | Refusal |
| --- | --- | --- | --- |
| Crew quarters | Jammed | The door is used while carrying the pry bar (kept, not used up) | "Jammed. It needs something to lever it." |
| Engineering | Unpowered | The fuse is fitted at the corridor fuse box (used up), then "Reroute power" is used there while the generator is running | "The fuse is blown." / "No power to reroute." |
| Survey lab | Coded | The right code, 7719, is entered on the keypad beside the door, which is dead until power has been rerouted at the fuse box | "The keypad is dead." / deny sound and "Code refused.", the door stays shut |

- The prompts are "Lever the door" on the crew quarters door, "Fit fuse" then "Reroute power" on the fuse box (its lever goes up when power is rerouted) and "Enter code" on the keypad.
- The crew quarters and engineering doors swing out into the corridor and the lab door swings into the lab (a leaf swung into either side room would cut its 0.9 m walking strip in two). An open leaf is solid, so the corridor is walked around the two leaves; it turns solid only once it has stopped and the player is clear of it.
- The keypad's screen is dark and using it gives "The keypad is dead." until the fuse box has rerouted power, so the lab cannot be opened before engineering; the screen lights red when power arrives. An open door's status light and the unlocked keypad show dim amber, not green. It then opens an on-screen pad: number keys or the mouse, as many digits as the code has, `pause` closes it. The game does not pause while it is up, and the pad does not open while the player is in the air. A saved run with the lab open and engineering shut still loads with the lab open.
- The first time a section opens, ship air drops by 0.25. A sealed section is dark and is not part of the pressurised interior. The lights of the three rooms are on the aft bus, which is dead until power is rerouted: a room's light joins the ship's flickering supply once that room and engineering are both open. They are dim (crew quarters 0.45, engineering 0.6, lab 0.3 against the main bay's 1.5), the lab's dips most often, and the one corridor light is at the archway end, so the lab end of the corridor is near dark.
- The lab's light goes out for good the first time the amplifier is picked up. A run restored with the amplifier already installed has it out; one restored with the amplifier back on its table has it on again.
- Once engineering is open the generator's charge decays 15% faster for the rest of the run, on top of the wear from repairs.
- Something knocks inside the lab at long random intervals until the lab is opened, heard only while the player is inside the ship: all but lost in the main bay, clear only at the corridor end, never loud, and each knock pitched a little differently. It follows the flashlight: within 4 m of it the wait does not run down while the flashlight is on, and runs down three times faster while it is off. The lab is empty.
- Where things are: the pry bar is in the debris field and the fuse lies in the lap of the captain's suit at the ridge foot; the oxygen tank and the dish panel (repair 2) are on the engineering workbench; the amplifier (repair 3) is on the specimen table in the lab; the cable (repair 1) stays in the debris field. The note with the lab code is in the crew quarters.
- Notes are papers read where they lie, in the same text panel as the terminal: three in the crew quarters, one in engineering, two in the lab.
- The furniture in the three rooms and the toppled locker beside the archway are solid.

| Value | Default |
| --- | --- |
| Ship air lost when a section first opens | 0.25 |
| Decay time scale once engineering is open | 0.85 |
| Lab code | 7719 |
| Wait between knocks | 40 to 150 s |
| Wait before the first knock | 60 to 90 s |
| Knock pitch | 0.93 to 1.06 |
| Knock radius that follows the flashlight | 4 m |
| Knock wait speed there in the dark | 3 times |
| Open leaf turns solid with the player clear by | 0.5 m |
| Lab light dip chance | 0.7 |
| Door swing | 1.4 s |
| Door open angle | 92 degrees |
| Fuse box lever, up | 70 degrees, in 0.25 s |

### Repairs and winning

- Three to five repair tasks, each "bring part X to system Y and interact". Final list comes from `docs/STORY.md`.
- Some repairs can only be done at night, each for a reason the player can see (the story gives the reasons). Night repairs come later and are harder: the cold allows only short dashes from the ship, in the dark, with the creature about. Trying one by day tells the player to come back after dark.
- Completing the last repair triggers the ending (launch or rescue).
- Death restarts from the last checkpoint. A checkpoint is saved after each repair, when a section opens and when the fuse is fitted, and keeps the repairs done, the time of day, whether the oxygen tank is used, the sections opened and the fuse.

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

Minimal: three thin gauges bottom left (AIR, WARMTH, LIGHT), a crosshair dot, the interaction prompt under it and the carried item bottom right, both on small dark chips that are hidden when empty. A gauge that is low turns red and pulses, label included. The crosshair brightens when there is something to interact with. Generator charge and ship air are read from the ship itself.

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

1. KESTREL: Control, Kestrel. Last waypoint cleared, K-7719. On time. All systems nominal.
2. CONTROL: Kestrel, Control. Copy, last cleared K-7719. You are clear to begin descent.
3. KESTREL: Copy, Control. Crew of three, all well. Starting descent checks.
4. CONTROL: Understood, Kestrel. Your track is clear all the way to the—
5. KESTREL: Contact, close. Where did that—

Every duration, time and line above is an `@export` on the intro scene's root or on the shot it belongs to.

### Look

The models stay stylised medium-poly with flat base colours. What carries the realism is light and surface: a clean, crisp, grounded look, not photoreal and not grimy. The lighting stays in service of the horror: night outside and a dead ship stay properly dark.

Image:

- 4x MSAA with SMAA on top, debanding, 16x anisotropic filtering, and 8192 shadow maps with high-quality soft-shadow filtering (`project.godot`).

Lighting:

- Bounced light from global illumination (SDFGI), so sunlight off the regolith fills shadows and the ship's lights spill onto the walls around them. Every light stays dynamic, because charge dims and flickers them.
- Ambient occlusion (SSAO) and screen-space indirect light (SSIL), so props sit on the floor and corners darken.
- Glow on emissive parts only (gauges, screens, lamps, the generator button), not on sunlit surfaces.
- Filmic tonemapping with a fixed exposure lift. AgX was tried and dropped: it turned the red emergency lighting orange-brown.
- A very faint haze inside the pressurised ship only, so lamps and the flashlight show a cone. None outside: vacuum has no haze.
- No auto-exposure. It lifted the night outside and the dark ship until they stopped being frightening.
- The flat ambient light drops, since bounced light now does its job.

Surfaces, from shaders in `assets/shaders/` with no image files: the regolith reads tiling noise textures that Godot generates at load (so they get mipmaps and anisotropic filtering and stay sharp at grazing angles), and hull wear uses hash noise in the shader. Both work in world or model space, so models need no UVs:

- Regolith (terrain, crash-scar mounds and berms, the intro's ground): dark grey, mottled at the metre scale and grainy up close, with low ripples and a scatter of small shallow pits of varied size as bump detail that catches a low sun. Rocks use it lighter, without pits, and stay faceted.
- Hull wear (the ship exterior and wreck debris), on top of each part's flat colour, kept clean: a slight tint per panel, regolith dust up the lower hull and on top faces, and scorching at the nose and the engines. Glass, ice and emissive parts are left alone. The ship exterior's materials are swapped in on import (`ship_exterior.glb.import`), so rebuilding the model keeps them.

| Value | Default |
| --- | --- |
| Ambient light, day / night | 0.12 / 0.03 |
| Tonemap exposure | 1.4 |
| Sun shadow blur | 0.15 |
| Sun angular size | 0.5 degrees |
| SSAO radius / intensity | 1.2 m / 2.5 |
| Glow intensity / HDR threshold | 0.7 / 1.2 |
| Interior haze density | 0.015 |
| Regolith base colour | sRGB (0.36, 0.355, 0.35) |
| Regolith ripple / pit depth | 6 mm / 15 mm |
| Hull dust height above the base | 1.4 m |

- Every value above is an `@export`, a shader uniform or a property in the scene that owns it (`main.tscn` for the environment and sun, `ship.tscn` for the haze).
- Before the Steam milestone, GI, SSIL and the haze get quality settings in the settings menu.
- Later, and only if it is still needed after this pass: crash damage in the ship exterior model (dents, torn and buckled plating at the nose, scorched nozzles). Making the wreck read as crashed is geometry work, not material work.

## Milestones

| # | Milestone | Contents |
| --- | --- | --- |
| 0 | Scaffold (current) | Project, docs, player movement and camera, greybox ship, terrain |
| 1 | Air loop | Interaction raycast, generator pumping, three air buffers, death and restart, HUD |
| 2 | Repairs | Carryable parts, repair points, win condition |
| 3 | Surface | Points of interest, airlock, final terrain layout |
| 4 | Night and horror | Day/night cycle, cold, night sounds and creature glimpses, hypoxia effects |
| 5 | Story | Logs, radio, ending |
| 6 | Polish | Low-poly models replace greybox, audio, menus, settings, save, lighting and surface shaders (see "Look") |
| 7 | Steam | GodotSteam, achievements, store page, builds |

## Out of scope for the base game

Multiplayer, combat, crafting, procedural levels, VR, controller remapping UI, localisation.

## Open questions

- Final name.
- Does the ship have gravity plating, or is everything low gravity? (Currently low gravity everywhere.)
- Is there a pause while pumping, or does opening the menu keep the air draining?
- Controller support at launch?
