# No Air: Story Outline

Working title: "No Air" (alternative: "Last Breath"). This is a high-level outline to build on, not a script.

## Logline

After a crash on an airless moon, a lone astronaut must keep a broken air generator alive by hand while making short, timed trips to repair a way off the surface. The lower the air gets, the less they can trust what they see and hear, including the voice on the radio that sounds like their missing crewmate.

## Setting and player character

- **Place:** the wreck of a small two-person survey ship, the *Kestrel*, lying broken on the floor of a crater on an unnamed moon. Grey dust, black sky, hard shadows. The playable space is the wreck (generator room, cockpit, crew cabin, cargo bay, airlock) and a small patch of surface around it (debris field, the torn-off antenna mast, the escape pod thrown clear in the crash, a ridge on the crater rim).
- **Player:** the ship's flight engineer. No name, no face, no voice beyond breathing. They know how to fix things, which is why the repairs are plausible. Everything else is left to the player.
- **The other crew member:** the pilot. Never seen alive. Their suit is missing from the rack when the player wakes up, and the airlock log shows one exit and no return.

## Three-act outline

### Act 1: Breathe (about 10 minutes)

1. **Wake up.** Alarms, dark cabin, thin air. The player finds the generator and learns to pump it. First full charge, first moment of quiet.
2. **First trips inside.** Short runs from the generator to the cockpit and cabin teach the loop: pump, go, come back before the charge is gone. The ship computer lists what is broken: antenna, power to the escape pod, the generator itself (not repairable).
3. **The missing pilot.** Empty suit rack, airlock log, a half-finished note. Goal set: get the radio working.
4. **First low-air moment.** A scripted trip that runs slightly long. The player hears knocking on the hull on the way back. It stops once the air is restored.

### Act 2: Reach (about 20 to 30 minutes)

5. **First surface trip.** Suit on, small air tank, a second timer on top of the generator's. The player collects the first antenna part from the debris field.
6. **Repairs in stages.** Three or four parts, each further out than the last, each needing a longer absence. Between trips: pump, read logs, install the part.
7. **The voice.** With the radio partly working, a weak transmission comes through on the suit channel. It sounds like the pilot. It asks the player to come outside. It is clearest when the air is lowest.
8. **Things that do not add up.** Footprints by the airlock that were not there before. Log entries on the ship computer written in the player's own name during low-air periods, which the player does not remember writing.
9. **The discovery.** On the furthest trip, the player finds the pilot's suit sitting against a rock on the ridge, facing the ship, tank at zero. The suit's clock shows the air ran out hours before the first radio call.

### Act 3: Leave (about 10 to 15 minutes)

10. **Contact.** The antenna is finished. A real, dry, text-only reply arrives from a relay in orbit: a pickup is possible, but only from orbit. The player must launch in the escape pod.
11. **The catch.** The pod has no power. The only working power cell on the ship is the one in the air generator. Pulling it stops the generator for good.
12. **One last full charge.** The player pumps the generator to full one final time, knowing it will not be pumped again.
13. **The last run.** Pull the cell, cross the surface to the pod, install the cell, launch. No return trip is possible. The hallucinations are at their worst here, and the voice asks the player not to leave.

## The horror element

The core idea is the developer's: **low air makes the player an unreliable witness.** There is no enemy and no AI. A single "air level" value, already needed for the core mechanic, drives everything.

- **High air:** the world is quiet and literal. What the player sees is true.
- **Falling air:** audio first. Knocking, breathing that is not in sync with the player's own, footsteps on the hull, the radio voice. Then visuals: tunnel vision, shadows that move at the edge of view, a suited figure standing still on the ridge that is gone when looked at again, doors that are closed when they were left open.
- **Restored air:** most of it stops. Some of it leaves traces that stay (footprints, the log entries, a moved object). This is what keeps it ambiguous: the player can explain almost everything as hypoxia, but not quite all of it.

Escalation comes from the structure, not from scripting more scares: each repair needs a longer trip, so each act pushes the player deeper into low air, where the effects are stronger. The player chooses how much risk to take, and the game punishes greed with fear before it punishes it with death.

A rule that makes it fair: **nothing seen at low air can hurt the player.** Only running out of air kills. The danger of the hallucinations is that they waste time and pull the player away from the generator.

Build cost: audio cues, screen effects, a static suit mesh shown and hidden at a few fixed points, and decals or text swapped by trigger.

## Endings

- **Launch (main ending).** The player reaches the pod, installs the cell and launches. Black screen, then relay text confirming pickup. One last line of doubt is left open: the relay's crew count for the pod reads two.
- **Stay (optional second ending).** On the last run, the figure is standing on the ridge and the voice is calling. If the player walks to it instead of to the pod, the air runs out beside the pilot's suit. The final shot is two suits against the rock, facing the ship. Cheap to build, since it reuses the death sequence and one static scene.
- **Failure.** If the air runs out at any other time, vision narrows, the sounds peak, and the screen fades. The player restarts at the generator from the last completed repair. No game-over lore; dying is just the mechanic.

## How the story is delivered

- **Ship computer terminals:** damage report, airlock log, crew logs, and the player's own unremembered entries. Text only.
- **Radio:** the voice (audio, heavily distorted, so it is cheap to record) and the relay (text on screen).
- **Environment:** the empty suit rack, the unfinished note, footprints, the pilot's suit on the ridge, small objects that change position.
- **The generator itself:** its sound and gauge are the story's heartbeat. The player always knows how the ship is doing by ear.
- **No cutscenes, no faces, no animated characters.**

## Open questions for the developer

1. Is the voice ever confirmed as real or false, or is it left fully open? This outline leaves it open.
2. Is the "Stay" ending worth the extra work, or is one ending enough for a 30 to 60 minute game?
3. Checkpoints: restart from the last repair, or from the very beginning (shorter game, higher tension)?
4. How many repair trips fit the target length? Three to four is assumed here.
5. Should the pilot have recorded audio logs (more atmosphere, needs voice work) or text only?
6. Should hallucinations be fixed scripted moments, random from a pool, or a mix? A mix gives replay value at low cost.
7. Does the player's suit air refill at the generator, or from separate tanks that are a limited resource?
8. Title: "No Air" or "Last Breath"? Check Steam for existing games with either name.
