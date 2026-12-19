# No Air: Story Outline

Working title: "No Air" (alternative: "Last Breath"). This is a high-level outline to build on, not a script. Mechanics and numbers live in `docs/SPEC.md`; where the two disagree, the spec wins.

## Logline

After a comet strike and a crash on an airless moon, a lone astronaut must keep a broken air generator alive by hand while repairing a way off the surface. The short days are for fetching parts. The nights are black, too cold to survive outside for more than a few seconds, and the only time the last repairs can be done. At night something walks around the wreck and knocks on the hull, and the lower the air gets, the less the astronaut can trust that it is real.

## Setting and player character

- **Place:** the wreck of a small three-person survey ship, the *Kestrel*, on a crater floor on an unnamed moon. The playable space is the wreck and a small patch of surface: the debris field, the torn-off antenna mast (a few seconds from the airlock), the escape pod thrown clear in the crash, and a ridge on the crater rim. Inside, the cockpit, main bay and airlock are open from the start; behind the main bay a corridor runs aft past three sealed rooms (see "The aft rooms").
- **Day and night:** the moon turns fast. About four minutes of hard sunlight, then about three minutes of night. At night the suit loses its warmth outside in about 40 seconds, and it is truly dark: without the flashlight the player sees stars, the horizon line and little else. Unlit parts of the wreck are the same.
- **Player:** the ship's flight engineer. No name, no face, no voice beyond breathing. They carry a flashlight and can fix things.
- **The captain:** dragged to the cockpit breach after the surveyor and pinned in it until the ship hit the ground, then thrown out of it by the impact. Missing, not confirmed dead. Seen only in the intro, as a suited figure with a command stripe; never seen alive in the game. A suit is missing from the rack: the captain's own was spent, so they went out in one off the rack, and the suit at the ridge has no command stripe. The airlock log shows one entry, by day, then one exit, at night, and no return. While back aboard the captain left a work list on the ship computer and pocketed the only spare fuse for the aft power bus, meaning to fit it once the engineer was awake. It went out of the airlock with them.
- **The surveyor:** the third of the crew. Pulled out through the cockpit breach, into the void, and lost. Never found, and present afterwards only in the logs and in what they left behind: the survey lab was theirs, they locked it from the corridor before descent, and the notes in the crew quarters and the lab are mostly in their hand.

## The crash (intro)

Played once, on a new game only, before the player wakes up. About 50 seconds, skippable, no dialogue beyond the radio subtitles. Shots and timings are in `docs/SPEC.md`.

1. **Routine.** The *Kestrel* is on its way down to the moon and checks in with mission control (callsign Control, heard through the orbital relay) and reports the last waypoint it cleared, K-7719. Everything is nominal:
   - KESTREL: Control, Kestrel. Last waypoint cleared, K-7719. On time. All systems nominal.
   - CONTROL: Kestrel, Control. Copy, last cleared K-7719. You are clear to begin descent.
   - KESTREL: Copy, Control. Crew of three, all well. Starting descent checks.
   - CONTROL: Understood, Kestrel. Your track is clear all the way to the—
2. **Contact.** A single return appears on the cockpit radar, already close, and closes on the centre in about a second. The captain gets out half a line (KESTREL: Contact, close. Where did that—). It did not show on radar until it was on top of them.
3. **The comet.** Seen from outside, in silence: a lump of ice and rock with a pale tail comes in from off screen and hits the hull. The radio is gone from here on. Control is never heard again; later only the relay answers, in text.
4. **The breach.** Inside, alarms. The cockpit's port wall tears open and the air leaves hard: explosive decompression, everything loose gone in a fraction of a second. The surveyor, out of their seat, is pulled to the hole, holds on for a moment and is gone. A ceiling member comes down and wedges across the hole. Then the air takes the captain: the harness gives, they are dragged out of the seat and slammed against the member, pinned flat over the hole, straining to get free while a toolbox, a crate, a helmet, a clipboard and papers go out past them, some glancing off them. The roar thins to nothing as the air runs out. The captain is still pinned there when the shot ends.
5. **Adrift.** Outside, silent: the surveyor tumbles away into the dark and is lost.
6. **The hit.** Close, from the ground: the ship comes down and hits. The blow throws the captain out through the breach they were pinned in, across the frame and out of it, tumbling, low over the dust. They are not shown landing.
7. **Coming down.** From further off: the ship, with only the flight engineer left in it, comes down from the bounce, ploughs a furrow and loses a wing. The last impact cuts to black.
8. **Black.** One line: "Crew aboard: 1". Then the player wakes up in the wreck.

The flight engineer is never shown: the interior shots are roughly their view from the back of the cockpit. What the intro leaves in the wreck: a harness that gave on the second seat, a hand smear on the cockpit glass, the sealed breach.

What the logs add afterwards: the captain survived, walked back to the wreck by dusk while the engineer was still unconscious, and went out again that night to see what was knocking on the hull.

## The aft rooms

Behind the main bay a short corridor runs aft. Three rooms open off it and all three are shut when the player wakes. Each is at low pressure, so the first time a room is opened the cabin air rushes in to fill it and the ship loses about a quarter of its air. A door that has been opened stays open.

| Room | Why it is shut | What opens it | What is inside |
| --- | --- | --- | --- |
| Crew quarters | The crash bent the door frame. The door is jammed | The pry bar, from the debris field | Three notes, one of them the lab code |
| Engineering | The aft power bus blew its fuse at impact, so the door has no power | The spare fuse, from the captain's suit at the foot of the ridge, then rerouting generator power at the fuse box while the generator is running | The spare dish panel (repair 2), the last oxygen tank, one note |
| Survey lab | The surveyor locked it from the corridor keypad before descent and told nobody the code | The code, 7719, once the aft bus has power: the keypad is dead until power is rerouted at the fuse box, so engineering always opens first | The spare signal amplifier (repair 3), two notes, an open sample locker, nothing else |

- **The pry bar.** The long bar lived in a tool locker on the outer hull. The locker went with the wing, and what was in it lies in the debris field beside the antenna cable. The player carries one thing at a time, so the bar is a second trip.
- **The fuse.** There was one fitted fuse and one spare. The fitted one blew in the crash. The captain took the spare from the corridor locker by day, put it in a suit pocket and wrote in the work list that it would wait until the engineer was awake: rerouting generator power to the aft bus pulls on the cell, and the captain wanted someone on the pump when the switch was thrown. The captain then went out at night with the fuse still on them. The player finds it on the suit at the ridge. The work list says a thigh pocket. It is not in a pocket.
- **The cost of engineering.** Once the aft bus runs off the generator cell, the generator loses charge faster for the rest of the game. A maintenance tag inside engineering, in the engineer's own hand from before the crash, says so. The player reads it after the door is open.
- **The code.** The surveyor reset the lab lock at every waypoint to that waypoint's number, so there was never anything to remember. The last waypoint cleared was K-7719, heard in the intro check-in. A card in the crew quarters says all of this, so a player who skipped the intro can still get in.
- **The lab.** It was the surveyor's room. They sealed something in a sample locker at K-7719, asked the captain for another orbit there and were refused, slept beside the locker for two nights and then would not go back in. The slips and notes left in the lab say three things and connect none of them: the tray in the locker got heavier and then weighed nothing, with the locker still sealed; the survey scope tracked a single return behind the ship from K-7719 on, holding its bearing through a burn, while the navigation radar and Control saw a clear track; and the return had no tail one day and had one the next. Nothing in the game says what was in the tray, what the return was, or whether one came for the other.
- **The knocking.** From the moment the player wakes, something knocks from inside the lab, at random intervals, by day and by night and at any air level, whenever the player is inside the ship. Close to the lab door it holds off while the flashlight is on and comes quicker in the dark, as the surveyor's scrap says it does. Notes written before the crash mention it too. It stops for good when the lab door opens. The room is empty. The ship computer reports motion in the lab and an occupancy of zero.

Things that are left not adding up, on purpose: the lab was locked from outside and is empty; the sample locker's seal was intact; the navigation radar saw nothing where the survey scope saw something for days; an entry in the engineer's own name knows where the captain is sitting and what is in their pocket; the fuse is not where the captain said it was.

## The repairs

Five, in order. The ship computer gives the reason for each night one in a line. The parts for repairs 2 and 3 are inside the ship, behind sealed doors; the walking is for what opens the doors. Parts are fitted at the mast by day, but doors can be opened and notes read at any hour, which gives the nights something to do.

| # | Repair | When | Why then |
| --- | --- | --- | --- |
| 1 | Antenna cable, from the debris field | Day | Nearest part, first trip outside |
| 2 | Dish panel, from engineering | Day | Engineering needs the fuse, and the fuse is the furthest trip, at the limit of suit air |
| 3 | Signal amplifier, from the survey lab | Day | The lab needs the code and a live keypad: the code is in the crew quarters, which need the pry bar, and the keypad is on the aft bus, which needs engineering open |
| 4 | Align the dish at the mast | Night | The relay is only above the horizon at night. Several short dashes: turn the dish, go back in to warm up and read the signal, go again |
| 5 | Power cell into the escape pod | Night | The pod lies in open sun and its cell bay is heat-locked until the hull is cold. The pickup pass is also at night. One way, with no warm ship to return to |

## Three-act outline

The rhythm of every cycle: **by day** go out for parts, **at dusk** get back in, **at night** pump, install, read logs and listen.

### Act 1: Breathe (about 10 minutes, first day and night)

0. **The crash.** The intro above, on a new game only.
1. **Wake up (mid-morning).** Alarms, thin air, dead lights. The player finds the flashlight, then the generator, and learns to pump. In the thin air they hear knocking on the hull; it stops as the air comes back. Lesson: low air makes noises.
2. **First trips inside.** Runs to the cockpit and cabin teach the loop. The rooms away from the generator are dark and are searched by flashlight. The computer lists what is broken: antenna, pod power, the generator (not repairable), and three aft rooms sealed at low pressure.
3. **The corridor.** Aft of the main bay, three shut doors: one bent in its frame, one dead, one with a dark keypad. Something knocks behind the keypad door. It does not stop when the air comes back. Lesson: that one is not the air.
4. **The missing crew.** The airlock log counts one crew aboard of three. Empty suit rack, the harness that gave, airlock log, the captain's half-finished note, and the captain's work list: the bar is out in the debris, the fuse is in the captain's pocket, the lab keypad is dead with the aft bus, the lab code is written down somewhere in the crew quarters. Goal: get the radio working.
5. **Repair 1 (day).** First trip outside, for the cable. The pry bar lies beside it, and the player has one free hand. The shadows are long on the way back.
6. **First night.** The sun sets while the player installs the cable. The computer warns the suit is not rated for night. Then, with the air full, something hits the hull once, on a wall the player can point to. Lesson: it is not only the air. If the player went back for the bar, this is the night for the crew quarters: the frame gives, a quarter of the air goes into the dark room, and the notes inside are the captain's doubts about the surveyor, the surveyor not sleeping, and the lab code.

### Act 2: Reach (about 20 to 30 minutes, three or four cycles)

7. **The fuse and the discovery (day).** The computer says the spare panel is in engineering and the spare fuse was signed out by the captain. An entry in the engineer's own name, which the player does not remember writing, says where the captain is: the foot of the ridge, 85 metres out past the nose. It is the longest walk in the game. In full sunlight the player finds the captain's suit sitting against a rock, facing the ship, tank at zero, with the fuse on it. It is where the shape stands at night, but it is sitting and is the size of a person.
8. **Engineering and repair 2 (day).** Fit the fuse, pump the generator up, reroute power, and the door grinds open on another quarter of the air. Inside: the dish panel, the last oxygen tank and the engineer's own maintenance tag. From here on the generator loses charge faster.
9. **The lab and repair 3 (day).** The keypad has been lit since power was rerouted, and with the code from the crew quarters it accepts 7719. The knocking stops as the door opens. The lab is empty: an open sample locker, a printed slip, a handwritten note, the amplifier on the bare centre table. The player carries the amplifier out through a ship that is now quiet in a way it has not been before.
10. **The nights between.** While the player pumps: a scrape that travels the length of a wall, weight on the roof, each night closer to the generator room. From the cockpit window the flashlight shows only its own reflection; with it off, a tall still shape stands on the ridge against the stars. In the morning there are drag marks in the dust that are not boot prints.
11. **The voice.** With the radio partly working, a weak transmission comes through on the suit channel, only after dark. It sounds like the captain and asks the player to come outside. It says it is at the ridge; by now the player has been to the ridge. It is clearest when the air is lowest.
12. **Things that do not add up.** Log entries in the player's own name, written at low air, that they do not remember writing. One knows where the captain is. One describes the shape. The first is stamped "Local night" and comes up after repair 1, which can be on the first day, before the player has been awake through a night. That is intended: it is uncanny, not an error.
13. **Repair 4 (night).** The first time the player opens the airlock in the dark. Three or four dashes to the mast, each inside the cold limit. The beam shows a few metres of dust and the mast; everything else is black. On one dash the shape is at the edge of the light by the debris field. When the beam swings to it, there is only a rock.

The crew quarters can be opened as soon as the player has the bar, so the code can be in hand before repair 1. The lab cannot: its keypad is dead until engineering has power, so the order of the doors is crew quarters or engineering, then the lab, and the knocking lasts at least until the trip to the ridge is done.

### Act 3: Leave (about 10 to 15 minutes, last day and night)

14. **Contact.** A dry, text-only reply from the relay: pickup is possible, from orbit, on the next night's pass. The player must launch in the pod.
15. **The catch (day).** The pod has no power. The only working cell is the one in the generator. Pulling it stops the air and the heat for good. The player walks the route to the pod in daylight and finds the cell bay locked by heat.
16. **One last full charge (dusk).** The player pumps to full one final time. The banging starts before the sun is fully down and comes from every wall.
17. **Repair 5, the last run (night).** Pull the cell; the ship goes dark. Cross to the pod by flashlight, install the cell, launch. Air and warmth both run down. The shape stands just outside the beam, to one side of the route, and the voice asks the player not to leave.

## The night creature

One thing, never named in the game. Internally: "the shape".

- **Silhouette:** upright, two legs, two arms, roughly a person but wrong. About one and a half times the player's height, narrow, arms hanging past the knees, head set low between the shoulders with no neck. No face, no lamp, no suit, no markings. One dark matte colour, so it reads as a black cut-out against starlit dust or the sky. No fine detail is needed: it is never closer than about 30 metres and the beam never lands on it.
- **Behaviour:** always standing still, facing the ship or the player. Never seen moving. Seen where the light falls off or against the stars with the light off; aim the beam at it, get close, or look away and back, and it is gone. A different place each time, and only after sunset.
- **What it does to the ship:** heavy single blows, long scrapes along a wall, weight on the roof, late on the outer airlock handle being tried. By morning: shallow dents and drag marks. It never gets in and never touches the player.
- **Never explained:** what it is, where it comes from, why only at night, what it wants, whether it is connected to the captain, whether it has anything to do with the lab, and whether it is there at all.

**How it relates to the captain and the voice.** The captain's suit is real: a fixed object found by day, at high air, that never moves. The figure on the ridge at night is the shape, not the suit; at that distance it passes for a person until the daytime discovery shows the sizes do not match. The voice is left unclear: the captain, the shape using the captain's voice, or the player's own low-air mind. It speaks only at night and asks for the one thing that would kill the player.

**How it relates to the lab.** It may not. The knocking in the lab is inside the ship, by day as well as by night, and ends when the door opens. The shape is outside, at night only, and never gets in. The player is left to wonder whether what knocked in the lab is what knocks on the hull, and if so which side of the door it was on when they opened it. The voice knows the lab has gone quiet.

## The horror element

Three inputs drive everything: **time of day**, **air level** and **the flashlight**. There is no enemy and no AI.

- **Day, high air:** quiet and literal. What the player sees is true. The captain's suit belongs here. The one exception is the lab.
- **The lab, until it is opened:** knocking from one fixed place inside the ship, at any hour and any air level. It is the only sound the player can walk up to, and the only one they can end. Standing at the door with the flashlight on, they hear nothing; with it off, the knocks come quicker. Ending it costs air and answers nothing.
- **Night:** the shape. Positional bangs and scrapes at random intervals while the player is inside; noises and distant glimpses outside. These happen at any air level, including full.
- **The dark:** the beam is narrow and short. The player chooses where to point it, and so chooses what they cannot see. Light on means a small safe circle and blindness beyond it; light off means the stars, the horizon and whatever is standing on it.
- **Low air, day or night:** hypoxia. Tunnel vision, distorted sound, breathing out of sync with the player's own, and copies of the night events: knocking in daylight, something in the beam that is not there a moment later. The voice gets clearer.
- **Traces:** dents, drag marks, the unremembered log entries and the notes in the aft rooms stay after the sun is up and the air is back. Some point to the shape, some to the player and some to the surveyor.

The ambiguity is the overlap: the night sounds happen at full air, so hypoxia cannot explain all of it, but hypoxia makes the same sounds by day, so the night ones cannot be fully trusted either.

Escalation comes from the structure. Day trips get longer, pushing the player into low air. Every room opened takes a quarter of the ship's air at once, and engineering makes the generator weaker for good, so the ship gets harder to keep alive as it gets bigger. Night events get more frequent and closer: far wall, near wall, roof, airlock; ridge, rocks, debris field, edge of the beam. Then the repairs themselves move into the night.

A rule that makes it fair: **nothing the player sees or hears can hurt them.** Only air and cold kill. The shape costs time: hesitating at the airlock, stopping the pump to listen, standing in the cold looking.

Build cost: one static creature mesh shown and hidden at fixed points by distance, line of sight and beam direction; positional audio emitters on the hull; decals swapped at dawn; the static captain's suit; three doors, a fuse box and a keypad; one positional emitter in the lab; six readable notes; a spotlight on the camera; screen effects; text swapped by trigger. A story-progress counter sets how often and how close.

## Endings

- **Launch (main ending).** The player installs the cell and launches. Black screen, then relay text confirming pickup. One doubt is left open: the relay's crew count for the pod reads two. The intro ended on "Crew aboard: 1". The text does not change with the aft rooms, but the empty lab gives the second count another possible owner.
- **Stay (optional second ending).** On the last run the shape is on the ridge and the voice is calling. If the player walks to it instead of the pod, the cold or the air runs out beside the captain's suit; the shape is not there when they arrive. Final shot at sunrise: two suits against the rock, facing the ship. Reuses the death sequence and one static scene.
- **Failure.** If the air runs out or the player freezes at any other time, vision narrows or frosts over, the sounds peak, and the screen fades. Restart at the generator from the last completed repair. No game-over lore.

## How the story is delivered

- **The cycle:** sunlight through the cockpit window and lengthening shadows tell the player how long they have. Sunset is the recurring deadline.
- **The flashlight:** what the beam catches (the note, the suit rack, drag marks, a dent, three shut doors) and what stays outside it.
- **Ship computer terminals:** damage report, airlock log, crew logs, the captain's work list, where each spare part is and what is in the way, the reason each night repair must wait for dark, and the player's own unremembered entries. Text only.
- **Notes:** six scraps and slips in the aft rooms, read on the same text panel as the terminal. Three in the crew quarters (the surveyor's card with the lab code, a page from the captain's notebook, a scrap from the surveyor's bunk), one in engineering (the engineer's own maintenance tag) and two in the lab (a printed slip from the sample locker and the surveyor's last note). All were written before the crash.
- **Radio:** the check-in with Control in the intro (subtitles over radio noise, no recorded speech), the voice (audio, night only, heavily distorted, so cheap to record) and the relay (text).
- **Sound at night:** positional bangs and scrapes. Inside, the player knows where the shape is by ear only.
- **Sound in the ship:** the knocking in the lab, until the door is opened.
- **Environment:** the empty suit rack, the captain's suit at the foot of the ridge, the empty lab and its open sample locker, dents and drag marks in the morning, the shape at a distance.
- **The generator:** its sound and gauge are the story's heartbeat. At night it is also the only heat and most of the light.
- **One cutscene, the crash intro; none after it. No faces.** The only animated characters are the two suited crew in the intro. The shape is a static mesh.

## Open questions for the developer

1. Is the voice ever confirmed as real or false, and is it connected to the shape? This outline leaves both open.
2. Is the "Stay" ending worth the extra work for a 30 to 60 minute game?
3. Repair split: two day and three night repairs would lean harder on the night idea, or a sixth repair could pad the length. Three day and two night is assumed.
4. Night pacing: on nights with no repair, three minutes of pumping and logs may drag. The aft rooms now give most nights an indoor task (a door to open, notes to read). Is that enough, or should the player also be able to shorten a night?
5. Repair 5 is one-way at night, so warmth (40 seconds), not suit air, is the limit. Is the pod close enough, or should the cell extend warmth, or the run start at dusk?
6. Closed: the flashlight runs on a battery, recharged in the powered ship, and dims and flickers when it is low (see the spec). It does not react to low air.
7. Does the shape ever come closer than about 30 metres for one scripted moment (for example at the airlock window)? That needs a more detailed model.
8. Is the shape silent outside and only heard through the hull, or does it have a sound of its own?
9. Night events: the spec says random intervals; a few fixed ones (first bang, repair 4, the last run) are assumed on top.
10. Captain's logs: recorded audio (needs voice work) or text only?
11. Title: "No Air" or "Last Breath"? Check Steam for clashes.
12. Closed: "I'm at the ridge." is kept. The voice starts after repair 2, and repair 2 needs the fuse, so the player has always been to the ridge by the time the voice says it is there.
13. Closed: the lab keypad is on the aft bus and is dead until power is rerouted at the fuse box, so the lab cannot be opened before engineering and the knocking cannot be lost early.
