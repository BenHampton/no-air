"""Aft dressing: the corridor, crew quarters, engineering and survey lab behind the main bay of the crashed ship."""
import importlib.util
import os
import random
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, run  # noqa: E402

# The helpers that place geometry in the ship scene's coordinates are those of interior_dressing.py.
_spec = importlib.util.spec_from_file_location(
    "interior_dressing", os.path.join(os.path.dirname(os.path.abspath(__file__)), "interior_dressing.py"))
_dressing = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_dressing)
P, rot, move = _dressing.P, _dressing.rot, _dressing.move
gbox, sbox, seg = _dressing.gbox, _dressing.sbox, _dressing.seg
patch, blob, stroke, clamps = _dressing.patch, _dressing.blob, _dressing.stroke, _dressing.clamps
Vector = _dressing.Vector


def cable(m, points, r, mat, segs=3):
    """As interior_dressing.cable, but three-sided by default: there are many more of them here."""
    _dressing.cable(m, points, r, mat, segs)

META = {
    "order": 11,
    "scale": "human",
    "based_on": "The working spaces behind a small ship's main compartment: a framed passage with a grating "
                "walkway, a berthing space of narrow bunks and lockers, a machinery space of pipe runs, gas "
                "racks and a switchboard, and a sample laboratory with benches, core tubes, transport cases "
                "and one restraint table (submarine berthing, ISS crew quarters, core repositories)",
    "references": [
        "https://en.wikipedia.org/wiki/Berth_(sleeping)",
        "https://en.wikipedia.org/wiki/Zvezda_(ISS_module)",
        "https://en.wikipedia.org/wiki/Engine_room",
        "https://en.wikipedia.org/wiki/Core_sample",
    ],
    "notes": "Visual dressing only, written in the coordinates of `scenes/ship/ship.tscn` like "
             "`interior_dressing` and instanced with the same transform (the nose is at +Y). It covers the "
             "corridor (x 6..13, z -1..1), crew quarters (z 1.2..2.7), engineering (z -2.7..-1.2) and the "
             "survey lab (x 13.2..17.7). Nothing is emissive. The three doorways, the fuse box and keypad "
             "positions and a 0.9 m walking strip in every room are left clear, and nothing overhead hangs "
             "below 2.1 m where the player can walk. Furniture gets collision boxes in the scene.",
}

FLOOR, CEILING = 0.05, 3.0
SIDE = 2.7
X0, X1 = 6.0, 13.0                # the corridor and the two side rooms
CORRIDOR = 1.0                    # half-width of the corridor
ROOM = 1.2                        # room-side face of the partition walls
LAB_X0, LAB_X1 = 13.2, 17.7
CREW_DOOR = (7.3, 8.7)
ENG_DOOR = (10.3, 11.7)
LAB_DOOR = 0.7                    # half-width of the lab doorway
RIB_X = (6.6, 9.3, 12.3)
LAB_RIB_X = (14.4, 16.5)
RIB_WIDTH = 0.12
PANEL = 0.03
LOWER = (0.1, 0.85)
UPPER = (0.95, 2.25)
WALK = 0.6                        # half-width of the corridor walkway
BUNK_Z = 2.1                      # the face of the bunks: 0.9 m from the partition
BUNK_X = (6.5, 8.5, 10.5)
BUNK_LENGTH = 1.9
BENCH = 0.9                       # height of the workbench and lab bench tops
ENG_Z = -2.1                      # the face of the engineering fittings
TABLE_X = (14.95, 15.85)          # the specimen table
TABLE_Z = 1.0


# ---------------------------------------------------------------- shared pieces

def ribs(m, xs, z0, z1, gussets=True):
    """Wall ribs on both walls of a space and the ceiling beam that joins them."""
    for x in xs:
        span = (x - RIB_WIDTH / 2, x + RIB_WIDTH / 2)
        gbox(m, span, (FLOOR, CEILING), (z0, z0 + 0.08), "dark_grey")
        gbox(m, span, (FLOOR, CEILING), (z1 - 0.08, z1), "dark_grey")
        gbox(m, span, (CEILING - 0.1, CEILING), (z0 + 0.08, z1 - 0.08), "dark_grey")
        for z in (z0 + 0.08, z1 - 0.28) if gussets else ():
            gbox(m, (x - 0.03, x + 0.03), (CEILING - 0.3, CEILING - 0.1), (z, z + 0.2), "charcoal")


def zpanel(m, at, sign, x, y, rng, state=""):
    """One panel on a wall that faces along z. at is the wall face, sign the direction into the room."""
    x = (x[0] + 0.015, x[1] - 0.015)
    cx, cy = (x[0] + x[1]) / 2, (y[0] + y[1]) / 2
    face = at + sign * PANEL
    if state == "missing":
        gbox(m, x, y, (at, at + sign * 0.008), "charcoal")
        for k, mat in enumerate(("warning", "metal_light", "dark_grey")):
            py = y[0] + (y[1] - y[0]) * (0.25 + 0.25 * k)
            seg(m, (x[0], py, at + sign * 0.035), (x[1], py, at + sign * 0.035), 0.018, mat, 5)
        gbox(m, (cx - 0.03, cx + 0.03), y, (at, at + sign * 0.05), "dark_grey")
        return
    mat = "hull_white" if state == "white" else ("panel_grey" if rng.random() < 0.65 else "hull_white")
    if state == "askew":
        xf = (move(x[0] + 0.05, y[1] - 0.05, at + sign * 0.05) @ rot("Z", -4) @ rot("Y", -sign * 4)
              @ move((x[1] - x[0]) / 2 - 0.05, -(y[1] - y[0]) / 2 + 0.05, 0))
        sbox(m, (x[1] - x[0], y[1] - y[0], PANEL), xf, mat)
        gbox(m, x, y, (at, at + sign * 0.008), "charcoal")
        return
    if state == "bulged":
        apex = (cx + 0.15, cy + 0.2, at + sign * 0.2)
        corners = [(x[0], y[0], face), (x[1], y[0], face), (x[1], y[1], face), (x[0], y[1], face)]
        back = [(px, py, at) for px, py, _ in corners]
        verts = [P(*p) for p in corners + back + [apex]]
        faces = [(k, (k + 1) % 4, 8) for k in range(4)]
        faces += [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)] + [(4, 5, 6, 7)]
        m.add(verts, faces, mat)
        return
    gbox(m, x, y, (at, face), mat)


def zpanels(m, at, sign, spans, rng, states=None, rows=(LOWER, UPPER)):
    for i, span in enumerate(spans):
        for row, y in enumerate(rows):
            zpanel(m, at, sign, span, y, rng, (states or {}).get((i, row), ""))


def xpanels(m, at, sign, spans, rng, mat=None, rows=(LOWER, UPPER)):
    """Panels on a wall that faces along x; spans are (z0, z1)."""
    for z in spans:
        for y in rows:
            colour = mat or ("panel_grey" if rng.random() < 0.65 else "hull_white")
            gbox(m, (at, at + sign * PANEL), y, (z[0] + 0.015, z[1] - 0.015), colour)


def seams(m, x0, x1, z0, z1):
    """Deck plate seams across a strip of floor, one a metre."""
    x = int(x0) + 1
    while x < x1 - 0.01:
        gbox(m, (x - 0.012, x + 0.012), (FLOOR, FLOOR + 0.004), (z0, z1), "charcoal")
        x += 1


def case(m, x, y, z, size=(0.5, 0.26, 0.34), turn=0.0, mat="hull_white"):
    """Closed sample transport case sitting on a surface at height y; size is (along x, height, along z)."""
    sx, sy, sz = size
    xf = move(x, y + sy / 2, z) @ rot("Y", turn)
    sbox(m, size, xf, mat)
    sbox(m, (sx + 0.012, 0.03, sz + 0.012), xf @ move(0, sy * 0.22, 0), "dark_grey")
    sbox(m, (sx * 0.5, 0.06, sz + 0.03), xf @ move(0, sy * 0.2, 0), "warning")                  # latches and handle


def core_tube(m, a, b, mat, r=0.045):
    """A core-sample tube from a to b, capped at b."""
    seg(m, a, b, r, mat, 6)
    start = tuple(b[k] + (a[k] - b[k]) * 0.14 for k in range(3))
    seg(m, start, b, r + 0.008, "metal_light", 6)


def strap(m, xf, length, mat="warning", width=0.07):
    """Flat restraint strap running along local x from the origin of xf."""
    sbox(m, (length, 0.008, width), xf @ move(length / 2, 0, 0), mat)


# ---------------------------------------------------------------- corridor

def corridor(m, rng):
    ribs(m, RIB_X, -CORRIDOR, CORRIDOR)
    # panels between the ribs, the doorways and the fuse box, which stay bare
    zpanels(m, CORRIDOR, -1, [(6.03, 6.52), (6.68, 7.22), (8.78, 9.22), (9.38, 10.8), (10.84, 12.22), (12.38, 12.97)],
            rng, {(3, 0): "missing", (4, 1): "askew"})
    zpanels(m, -CORRIDOR, 1, [(6.03, 6.52), (6.68, 7.95), (7.99, 9.22), (9.38, 9.7), (11.78, 12.22), (12.38, 12.97)],
            rng, {(1, 1): "white", (2, 1): "askew"})

    # trim round the archway from the main bay
    for s in (-1, 1):
        gbox(m, (X0, X0 + 0.035), (FLOOR, 2.27), (s * 0.6, s * 0.72), "dark_grey")
    gbox(m, (X0, X0 + 0.035), (2.15, 2.27), (-0.72, 0.72), "dark_grey")
    gbox(m, (X0, X0 + 0.045), (2.17, 2.25), (-0.3, 0.3), "warning")
    xpanels(m, X0, 1, [(-0.97, -0.75), (0.75, 0.97)], rng)

    # the lab end: hazard marking on the side away from the keypad, and a plate over the door
    gbox(m, (X1 - 0.02, X1), (2.16, 2.3), (-LAB_DOOR, LAB_DOOR), "warning")
    gbox(m, (X1 - 0.026, X1 - 0.02), (2.19, 2.27), (-0.32, 0.32), "charcoal")
    for y in ((0.3, 0.6), (0.9, 1.2), (1.5, 1.8)):
        gbox(m, (X1 - 0.02, X1), y, (-0.94, -0.76), "warning")

    # services overhead
    seg(m, (X0, 2.8, -0.8), (X1, 2.8, -0.8), 0.04, "metal_light", 6)
    seg(m, (X0, 2.84, 0.8), (X1, 2.84, 0.8), 0.03, "charcoal", 6)
    seg(m, (X0, 2.74, 0.88), (X1, 2.74, 0.88), 0.02, "metal_light", 5)
    clamps(m, (7.9, 10.8), 2.8, -0.8, 0.04)
    clamps(m, (7.9, 10.8), 2.84, 0.8, 0.03)
    # the feed to the fuse box: along the wall, then down to the top of the box
    seg(m, (X0, 2.6, -0.955), (10.0, 2.6, -0.955), 0.025, "warning", 6)
    seg(m, (10.0, 2.6, -0.955), (10.0, 1.5, -0.955), 0.025, "warning", 6)
    gbox(m, (9.96, 10.04), (1.9, 1.96), (-1.0, -0.915), "charcoal")
    # cables: a loop sagging between two beams, one along the wall, one pulled down by the lab door
    cable(m, [(6.66, 2.9, 0.3), (7.3, 2.62, 0.34), (7.95, 2.46, 0.36), (8.6, 2.6, 0.34), (9.24, 2.9, 0.3)],
          0.014, "charcoal")
    cable(m, [(9.36, 2.9, -0.35), (10.1, 2.58, -0.4), (10.8, 2.36, -0.42), (11.5, 2.55, -0.4), (12.24, 2.9, -0.35)],
          0.012, "charcoal")
    cable(m, [(12.36, 2.9, 0.5), (12.55, 2.62, 0.54), (12.66, 2.38, 0.56), (12.68, 2.22, 0.55)], 0.014, "charcoal")
    seg(m, (12.68, 2.22, 0.55), (12.685, 2.18, 0.55), 0.007, "metal_light", 4)
    cable(m, [(12.4, 2.9, 0.62), (12.5, 2.7, 0.66), (12.52, 2.5, 0.68)], 0.011, "warning")

    # floor: a grating walkway down the middle, plate either side
    top = FLOOR + 0.012
    for x0, x1 in ((X0 + 0.01, 9.99), (11.01, X1 - 0.01)):                       # either side of the loose panel
        gbox(m, (x0, x1), (FLOOR, FLOOR + 0.006), (-WALK, WALK), "charcoal")
        for z in (-WALK + 0.02, -0.2, 0.2, WALK - 0.02):
            gbox(m, (x0, x1), (FLOOR, top), (z - 0.02, z + 0.02), "dark_grey")
        for k in range(int(round(x1 - x0)) + 1):                                 # a cross bar at each panel joint
            x = min(max(round(x0) + k, x0 + 0.03), x1 - 0.03)
            gbox(m, (x - 0.03, x + 0.03), (FLOOR, top + 0.001), (-WALK, WALK), "dark_grey")
    loose = move(10.5, FLOOR + 0.03, 0.03) @ rot("Y", 5) @ rot("Z", 0.8)
    gbox(m, (10.01, 10.99), (FLOOR, FLOOR + 0.004), (-WALK, WALK), "glass_dark")
    sbox(m, (0.98, 0.006, 2 * WALK), loose, "charcoal")
    for z in (-WALK + 0.02, -0.2, 0.2, WALK - 0.02):
        sbox(m, (0.98, 0.012, 0.04), loose @ move(0, 0.004, z), "dark_grey")
    for s in (-1, 1):
        seams(m, X0, X1, s * WALK, s * CORRIDOR)
    # scuffs across the grating at the lab door
    for a, b, w in (((12.15, -0.25), (12.9, -0.1), 0.04), ((12.3, 0.05), (12.92, 0.12), 0.035),
                    ((12.05, 0.3), (12.6, 0.24), 0.03)):
        patch(m, "floor", top, stroke(a, b, w), "glass_dark")

    # left where it was dropped: an equipment case against the wall, a canister on its bracket
    case(m, 12.62, FLOOR, -0.8, (0.5, 0.24, 0.3), 4, "panel_grey")
    seg(m, (9.0, 0.95, 0.9), (9.0, 1.4, 0.9), 0.07, "warning", 8)
    seg(m, (9.0, 1.4, 0.9), (9.0, 1.48, 0.9), 0.03, "charcoal", 6)
    gbox(m, (8.9, 9.1), (1.1, 1.16), (0.9, 0.97), "dark_grey")


# ---------------------------------------------------------------- crew quarters

def bunk(m, x0, state, rng):
    """One berth against the hull wall, head towards the main bay. state is 'made' or 'torn'."""
    x1 = x0 + BUNK_LENGTH
    gbox(m, (x0, x1), (FLOOR, 0.42), (BUNK_Z, SIDE), "dark_grey")
    for a, b in ((x0 + 0.06, x0 + 0.9), (x0 + 1.0, x1 - 0.06)):                  # drawers under the berth
        gbox(m, (a, b), (0.12, 0.36), (BUNK_Z - 0.012, BUNK_Z), "panel_grey")
    gbox(m, (x0, x1), (0.42, 0.5), (BUNK_Z, BUNK_Z + 0.03), "dark_grey")         # lee board
    # overhead locker and a shelf along the wall
    bin_y = (1.72, 2.2)
    gbox(m, (x0, x1), bin_y, (2.28, SIDE), "hull_white")
    gbox(m, (x0 + 0.02, x1 - 0.02), (bin_y[0] - 0.012, bin_y[0]), (2.3, 2.6), "glass_dark")     # reading lamp strip
    shelf_y = 1.16
    if state == "made":
        gbox(m, (x0 + 0.04, x0 + 0.93), (bin_y[0] + 0.04, bin_y[1] - 0.04), (2.268, 2.28), "panel_grey")
        gbox(m, (x0 + 0.97, x1 - 0.04), (bin_y[0] + 0.04, bin_y[1] - 0.04), (2.268, 2.28), "panel_grey")
        gbox(m, (x0 + 0.5, x1 - 0.1), (shelf_y, shelf_y + 0.025), (2.52, SIDE), "panel_grey")
        gbox(m, (x0 + 0.03, x1 - 0.03), (0.42, 0.54), (BUNK_Z + 0.03, SIDE - 0.02), "accent_dark")   # mattress
        gbox(m, (x0 + 0.5, x1 - 0.03), (0.54, 0.565), (BUNK_Z + 0.03, SIDE - 0.02), "panel_grey")    # blanket
        gbox(m, (x0 + 0.5, x0 + 0.68), (0.565, 0.575), (BUNK_Z + 0.03, SIDE - 0.02), "hull_white")   # turned-down sheet
        gbox(m, (x0 + 0.08, x0 + 0.42), (0.54, 0.62), (2.2, 2.62), "hull_white")                     # pillow
        return
    # torn apart: the mattress heaved up against the wall and slashed, the base bare, the locker emptied
    gbox(m, (x0 + 0.03, x1 - 0.03), (0.42, 0.43), (BUNK_Z + 0.03, SIDE - 0.02), "charcoal")
    for k in range(6):
        sx = x0 + 0.2 + k * 0.3
        if k == 3:
            sbox(m, (0.07, 0.02, 0.4), move(sx, 0.47, 2.3) @ rot("X", 14) @ rot("Y", 12), "metal_light")
            continue
        gbox(m, (sx - 0.035, sx + 0.035), (0.43, 0.45), (BUNK_Z + 0.04, SIDE - 0.03), "metal_light")
    heave = move((x0 + x1) / 2, 0.45, 2.52) @ rot("Y", 3) @ rot("X", 56)
    sbox(m, (1.8, 0.12, 0.55), heave @ move(0, 0.06, -0.275), "accent_dark")
    for along, turn, length in ((-0.45, 24, 0.42), (0.05, 17, 0.36), (0.5, 30, 0.3)):              # slashes
        sbox(m, (0.035, 0.006, length), heave @ move(along, -0.003, -0.27) @ rot("Y", turn), "hull_white")
    # the blanket dragged off across the floor, the pillow split on the base
    spill = move(x0 + 1.15, FLOOR + 0.012, 1.78) @ rot("Y", 24)
    sbox(m, (1.0, 0.02, 0.52), spill, "panel_grey")
    sbox(m, (0.16, 0.024, 0.52), spill @ move(0.36, 0, 0), "hull_white")
    sbox(m, (0.34, 0.08, 0.4), move(x0 + 0.3, 0.49, 2.33) @ rot("Y", -20) @ rot("Z", 8), "hull_white")
    sbox(m, (0.12, 0.03, 0.1), move(x0 + 0.62, 0.465, 2.22) @ rot("Y", 30), "hull_white")
    # locker doors: one hanging open, one gone; the shelf down at one end
    gbox(m, (x0 + 0.04, x1 - 0.04), (bin_y[0] + 0.04, bin_y[1] - 0.04), (2.274, 2.28), "charcoal")
    flap = move(x0 + 0.04, bin_y[0] + 0.04, 2.27) @ rot("X", -68)
    sbox(m, (0.89, 0.4, 0.012), flap @ move(0.445, -0.2, 0), "panel_grey")
    drop = move(x0 + 0.5, shelf_y, 2.61) @ rot("Z", -19)
    sbox(m, (1.3, 0.025, 0.18), drop @ move(0.65, 0, 0), "panel_grey")


def crew_quarters(m, rng):
    ribs(m, RIB_X, ROOM, SIDE, gussets=False)
    zpanels(m, ROOM, 1, [(6.45, 7.22), (8.78, 10.8), (10.84, 12.22), (12.38, 12.97)], rng, {(1, 1): "white"})
    zpanels(m, SIDE, -1, [(6.5, 7.9), (7.94, 9.22), (9.38, 10.9), (10.94, 12.22), (12.38, 12.97)], rng,
            {(3, 0): "askew"}, rows=((0.6, 1.68),))
    xpanels(m, X1, -1, [(ROOM + 0.03, 1.95), (1.95, SIDE - 0.03)], rng)

    # lockers across the end by the main bay; the one by the partition stands open and all but empty
    x_face = X0 + 0.4
    top = 1.95
    gbox(m, (X0, x_face), (FLOOR, top), (1.72, SIDE), "panel_grey")
    for z0 in (1.72, 2.22):
        gbox(m, (x_face, x_face + 0.015), (0.12, top - 0.03), (z0 + 0.015, z0 + 0.465), "hull_white")
        gbox(m, (x_face + 0.015, x_face + 0.04), (1.0, 1.12), (z0 + 0.38, z0 + 0.42), "dark_grey")   # handle
        gbox(m, (x_face + 0.015, x_face + 0.02), (1.58, 1.74), (z0 + 0.1, z0 + 0.38), "charcoal")      # vent
        gbox(m, (x_face + 0.015, x_face + 0.021), (1.4, 1.45), (z0 + 0.14, z0 + 0.34), "warning")    # name plate
    gbox(m, (X0, x_face), (FLOOR, 0.12), (ROOM, 1.72), "panel_grey")
    gbox(m, (X0, x_face), (top - 0.04, top), (ROOM, 1.72), "panel_grey")
    gbox(m, (X0, X0 + 0.02), (0.12, top - 0.04), (ROOM, 1.72), "charcoal")
    gbox(m, (X0, x_face), (0.12, top - 0.04), (ROOM, ROOM + 0.025), "panel_grey")
    gbox(m, (X0 + 0.02, x_face - 0.02), (1.3, 1.325), (ROOM + 0.025, 1.72), "dark_grey")             # shelf
    seg(m, (X0 + 0.2, 1.22, ROOM + 0.025), (X0 + 0.2, 1.22, 1.72), 0.012, "metal_light", 5)           # rail
    for z in (1.4, 1.52):                                                                            # bare hangers
        seg(m, (X0 + 0.2, 1.21, z), (X0 + 0.2, 1.05, z), 0.006, "metal_light", 4)
        seg(m, (X0 + 0.08, 1.02, z), (X0 + 0.32, 1.02, z), 0.006, "metal_light", 4)
    sbox(m, (0.26, 0.12, 0.1), move(X0 + 0.2, 0.18, 1.5) @ rot("Y", 25), "dark_grey")                # one boot
    door = move(x_face, FLOOR + 0.07, ROOM + 0.03) @ rot("Y", -9)
    sbox(m, (0.47, top - 0.15, 0.015), door @ move(0.235, (top - 0.15) / 2, 0), "hull_white")
    sbox(m, (0.2, 0.05, 0.006), door @ move(0.24, 1.33, 0.011), "warning")
    sbox(m, (0.3, 0.2, 0.5), move(X0 + 0.2, top + 0.1, 2.3) @ rot("Y", 8), "accent_dark")            # kit bag on top

    # berths, with a partition at the head and foot of each
    for x0, state in zip(BUNK_X, ("made", "made", "torn")):
        bunk(m, x0, state, rng)
    for x in (BUNK_X[0] - 0.06, BUNK_X[1] - 0.08, BUNK_X[2] - 0.08, BUNK_X[2] + BUNK_LENGTH):
        gbox(m, (x, x + 0.06), (FLOOR, 2.2), (BUNK_Z, SIDE), "panel_grey")

    # personal effects
    shelf = 1.185
    a, b = BUNK_X[0], BUNK_X[1]
    sbox(m, (0.16, 0.2, 0.03), move(a + 0.8, shelf + 0.1, 2.63) @ rot("X", -12), "dark_grey")        # photo frame
    sbox(m, (0.12, 0.16, 0.004), move(a + 0.8, shelf + 0.1, 2.612) @ rot("X", -12), "glass_dark")
    seg(m, (a + 1.2, shelf, 2.6), (a + 1.2, shelf + 0.1, 2.6), 0.04, "hull_white", 6)                # mug
    for k, mat in enumerate(("rust", "accent_dark", "warning")):                                     # books
        gbox(m, (a + 1.45 + k * 0.05, a + 1.49 + k * 0.05), (shelf, shelf + 0.2 - k * 0.02), (2.54, SIDE - 0.02), mat)
    sbox(m, (0.3, 0.05, 0.26), move(a + 1.45, 0.59, 2.4) @ rot("Y", 6), "hull_white")                # folded clothes
    sbox(m, (0.28, 0.04, 0.24), move(a + 1.46, 0.635, 2.4) @ rot("Y", -4), "accent_dark")
    sbox(m, (0.24, 0.014, 0.17), move(b + 1.25, 0.572, 2.36) @ rot("Y", -18), "glass_dark")          # a slate
    sbox(m, (0.26, 0.018, 0.19), move(b + 1.25, 0.566, 2.36) @ rot("Y", -18), "dark_grey")
    seg(m, (b + 0.75, shelf, 2.6), (b + 0.75, shelf + 0.16, 2.6), 0.035, "metal_light", 6)           # flask
    gbox(m, (b + 1.0, b + 1.3), (shelf, shelf + 0.05), (2.55, SIDE - 0.03), "rust")                  # a book, flat
    sbox(m, (0.03, 0.5, 0.34), move(BUNK_X[1] - 0.095, 1.45, 2.38), "warning")                       # jacket on a hook
    sbox(m, (0.032, 0.06, 0.34), move(BUNK_X[1] - 0.096, 1.5, 2.38), "hull_white")
    for x in (a + 0.25, a + 0.42):                                                                   # boots, paired
        gbox(m, (x, x + 0.11), (FLOOR, 0.2), (BUNK_Z - 0.3, BUNK_Z - 0.03), "dark_grey")
    # the third berth's things, thrown down
    c = BUNK_X[2]
    sbox(m, (0.2, 0.04, 0.14), move(c + 1.5, 0.46, 2.3) @ rot("Y", 35), "rust")
    sbox(m, (0.16, 0.2, 0.03), move(c + 0.95, FLOOR + 0.02, 1.5) @ rot("X", 90) @ rot("Z", 40), "dark_grey")
    seg(m, (c + 1.6, FLOOR + 0.04, 1.95), (c + 1.7, FLOOR + 0.04, 1.98), 0.04, "hull_white", 6)       # mug on its side

    # fold-down table at the far end, with a stool pushed under it
    tz = (2.0, SIDE - 0.02)
    gbox(m, (12.5, X1 - 0.02), (0.74, 0.78), tz, "panel_grey")
    for z in (2.08, 2.6):
        solid_bracket = [(X1 - 0.02, 0.74, z), (X1 - 0.02, 0.4, z), (12.56, 0.74, z)]
        verts = [P(*p) for p in solid_bracket] + [P(x, y, zz + 0.03) for x, y, zz in solid_bracket]
        m.add(verts, [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], "dark_grey")
    seg(m, (12.72, FLOOR, 2.42), (12.72, 0.44, 2.42), 0.03, "metal_light", 6)
    seg(m, (12.72, 0.44, 2.42), (12.72, 0.5, 2.42), 0.15, "accent_dark", 8)
    seg(m, (12.72, FLOOR, 2.42), (12.72, FLOOR + 0.03, 2.42), 0.14, "dark_grey", 8)
    seg(m, (12.86, 0.78, 2.56), (12.86, 0.88, 2.56), 0.04, "hull_white", 6)                           # mug
    sbox(m, (0.09, 0.012, 0.06), move(12.62, 0.786, 2.5) @ rot("Y", 20), "hull_white")               # cards, mid-hand
    sbox(m, (0.09, 0.012, 0.06), move(12.7, 0.786, 2.56) @ rot("Y", -35), "hull_white")
    sbox(m, (0.09, 0.02, 0.06), move(12.82, 0.79, 2.3) @ rot("Y", 8), "accent_dark")

    # overhead
    seg(m, (X0, 2.8, ROOM + 0.12), (X1, 2.8, ROOM + 0.12), 0.03, "charcoal", 6)
    cable(m, [(9.36, 2.9, 1.7), (10.2, 2.66, 1.74), (10.9, 2.52, 1.76), (11.6, 2.66, 1.74), (12.24, 2.9, 1.7)],
          0.012, "charcoal")
    seams(m, X0 + 0.4, X1, ROOM, BUNK_Z)


# ---------------------------------------------------------------- engineering

def valve(m, x, y, z):
    """Handwheel on a short stem, facing the room."""
    seg(m, (x, y, z), (x, y, z + 0.1), 0.02, "metal_light", 5)
    seg(m, (x, y, z + 0.1), (x, y, z + 0.125), 0.075, "warning", 8)


def engineering(m, rng):
    ribs(m, RIB_X, -SIDE, -ROOM, gussets=False)
    zpanels(m, -ROOM, -1, [(6.03, 7.3), (7.34, 8.6), (8.64, 10.22), (11.78, 12.22), (12.38, 12.72)], rng,
            {(1, 0): "missing"})
    zpanels(m, -SIDE, 1, [(8.05, 9.22), (9.38, 10.8), (10.84, 12.22), (12.38, 12.72)], rng, {(0, 0): "askew"},
            rows=((1.95, 2.22),))
    xpanels(m, X0, 1, [(-SIDE + 0.03, -1.95), (-1.95, -ROOM - 0.03)], rng)

    # pipe runs: the two that come through from the generator, and a lagged main above them
    wall = -SIDE + 0.14
    seg(m, (X0, 2.58, wall), (12.75, 2.58, wall), 0.05, "metal_light", 6)
    seg(m, (X0, 2.4, wall - 0.02), (9.0, 2.4, wall - 0.02), 0.032, "warning", 6)
    seg(m, (X0, 2.8, wall + 0.02), (X1, 2.8, wall + 0.02), 0.09, "hull_white", 8)
    for x in (7.5, 10.2, 11.5):
        seg(m, (x - 0.04, 2.8, wall + 0.02), (x + 0.04, 2.8, wall + 0.02), 0.1, "dark_grey", 8)
    clamps(m, (10.5,), 2.58, wall, 0.05)
    for y, r in ((2.58, 0.075), (2.4, 0.055), (2.8, 0.115)):                                         # flanges
        seg(m, (X0 + PANEL, y, wall), (X0 + PANEL + 0.04, y, wall), r, "dark_grey", 6)
    seg(m, (X0, 2.66, -ROOM - 0.1), (X1, 2.66, -ROOM - 0.1), 0.035, "metal_light", 6)
    seg(m, (X0, 2.54, -ROOM - 0.08), (X1, 2.54, -ROOM - 0.08), 0.02, "charcoal", 5)
    clamps(m, (8.0, 12.0), 2.66, -ROOM - 0.1, 0.035)

    # gas rack: four bays, one empty with its strap undone
    rz = -2.45
    gbox(m, (6.12, 7.98), (FLOOR, 0.14), (-SIDE, -2.22), "dark_grey")
    gbox(m, (6.12, 7.98), (0.14, 1.5), (-SIDE, -SIDE + 0.03), "charcoal")
    for x in (6.12, 7.92):
        gbox(m, (x, x + 0.06), (0.14, 1.5), (-SIDE, -2.24), "dark_grey")
    gbox(m, (6.12, 7.98), (1.02, 1.08), (-2.27, -2.24), "dark_grey")
    for k, mat in enumerate(("warning", "hull_white", None, "metal_light")):
        x = 6.4 + k * 0.45
        gbox(m, (x - 0.2, x + 0.2), (0.14, 0.17), (-SIDE + 0.03, -2.25), "charcoal")
        if mat is None:
            cable(m, [(x - 0.19, 1.05, -2.27), (x - 0.2, 0.8, -2.24), (x - 0.17, 0.6, -2.22)], 0.014, "warning", 4)
            continue
        seg(m, (x, 0.17, rz), (x, 1.32, rz), 0.16, mat, 8)
        m.tube(P(x, 1.32, rz), P(x, 1.44, rz), 0.16, mat, segs=8, r2=0.06)
        seg(m, (x, 1.44, rz), (x, 1.54, rz), 0.045, "dark_grey", 6)
        gbox(m, (x - 0.17, x + 0.17), (1.02, 1.08), (-2.3, -2.27), "warning")                        # strap
    # manifold between the rack and the bench: a header, three valves, drops to the low pipe
    seg(m, (X0, 0.25, wall), (9.3, 0.25, wall), 0.05, "metal_light", 6)
    seg(m, (8.15, 1.25, wall), (9.3, 1.25, wall), 0.045, "metal_light", 6)
    seg(m, (8.15, 1.25, wall), (8.15, 2.58, wall), 0.035, "metal_light", 6)
    seg(m, (9.0, 2.4, wall - 0.02), (9.0, 1.25, wall), 0.032, "warning", 6)
    for x in (8.4, 8.7, 9.1):
        seg(m, (x, 1.25, wall), (x, 0.25, wall), 0.03, "metal_light", 6)
        valve(m, x, 0.85, wall)
    gbox(m, (8.5, 8.9), (1.5, 1.8), (-SIDE, -SIDE + 0.06), "dark_grey")                              # gauge board
    for x in (8.6, 8.8):
        seg(m, (x, 1.65, -SIDE + 0.06), (x, 1.65, -SIDE + 0.08), 0.07, "glass_dark", 8)
    patch(m, "floor", FLOOR, blob(rng, 8.7, -2.35, 0.45, 0.28), "rust")
    patch(m, "floor", FLOOR, blob(rng, 8.6, -2.42, 0.25, 0.16, 6), "stain", off=0.01)
    patch(m, "wall_z", -SIDE, [(8.66, 0.8), (8.76, 0.8), (8.75, 0.08), (8.68, 0.08)], "rust", off=0.004)

    # workbench facing the door: cabinets either end, a clear top, a board of tools mostly gone
    bx = (9.5, 12.2)
    gbox(m, bx, (BENCH - 0.05, BENCH), (-SIDE, ENG_Z), "dark_grey")
    for x0, x1 in ((bx[0] + 0.04, bx[0] + 0.8), (bx[1] - 0.8, bx[1] - 0.04)):
        gbox(m, (x0, x1), (FLOOR, BENCH - 0.05), (-SIDE, ENG_Z - 0.05), "panel_grey")
        for y in (0.12, 0.38):
            gbox(m, (x0 + 0.03, x1 - 0.03), (y, y + 0.22), (ENG_Z - 0.05, ENG_Z - 0.035), "hull_white")
    gbox(m, (bx[0] + 0.8, bx[1] - 0.8), (0.3, 0.33), (-SIDE, ENG_Z - 0.1), "dark_grey")              # stretcher shelf
    gbox(m, (bx[0] + 0.07, bx[0] + 0.77), (0.62, 0.83), (ENG_Z - 0.035, ENG_Z + 0.08), "hull_white")  # a drawer left out
    gbox(m, (bx[0] + 0.09, bx[0] + 0.75), (0.83, 0.834), (ENG_Z - 0.03, ENG_Z + 0.07), "charcoal")
    gbox(m, (bx[0], bx[0] + 0.22), (BENCH, BENCH + 0.1), (-2.38, -2.2), "accent_dark")               # vice
    gbox(m, (bx[0] + 0.03, bx[0] + 0.19), (BENCH + 0.1, BENCH + 0.2), (-2.36, -2.3), "accent_dark")
    gbox(m, (bx[0] + 0.03, bx[0] + 0.19), (BENCH + 0.1, BENCH + 0.2), (-2.27, -2.21), "accent_dark")
    seg(m, (bx[0] + 0.11, BENCH + 0.07, -2.2), (bx[0] + 0.11, BENCH + 0.07, -2.08), 0.012, "metal_light", 5)
    board = -SIDE + 0.02
    gbox(m, (9.6, 12.1), (1.1, 1.9), (-SIDE, board), "accent_dark")
    for x, w, h in ((9.8, 0.06, 0.4), (10.0, 0.05, 0.3), (10.45, 0.2, 0.2), (10.9, 0.05, 0.5), (11.3, 0.26, 0.12),
                    (11.75, 0.06, 0.34)):                                                            # where tools hung
        gbox(m, (x, x + w), (1.72 - h, 1.72), (board, board + 0.004), "charcoal")
    gbox(m, (10.9, 10.95), (1.22, 1.72), (board + 0.004, board + 0.02), "metal_light")               # one still there
    gbox(m, (10.86, 10.99), (1.64, 1.72), (board + 0.004, board + 0.022), "metal_light")
    seg(m, (12.08, BENCH, -2.58), (12.08, BENCH + 0.45, -2.58), 0.015, "charcoal", 5)                # lamp
    seg(m, (12.08, BENCH + 0.45, -2.58), (11.9, BENCH + 0.62, -2.42), 0.015, "charcoal", 5)
    m.tube(P(11.9, BENCH + 0.62, -2.42), P(11.84, BENCH + 0.54, -2.36), 0.05, "dark_grey", segs=6, r2=0.1)
    sbox(m, (0.2, 0.03, 0.12), move(11.1, FLOOR + 0.345, -2.4) @ rot("Y", 15), "metal_light")        # under the bench
    seg(m, (10.5, 0.33, -2.45), (10.5, 0.6, -2.45), 0.09, "warning", 8)

    # dead switchboard across the far end
    sx = X1 - 0.25
    gbox(m, (sx, X1), (0.25, 2.15), (-2.6, -1.4), "dark_grey")
    gbox(m, (sx, X1), (FLOOR, 0.25), (-2.55, -1.45), "charcoal")
    gbox(m, (sx - 0.006, sx), (1.2, 2.08), (-2.54, -1.46), "accent_dark")
    for k in range(3):                                                                               # dead meters
        z = -2.36 + k * 0.36
        seg(m, (sx - 0.006, 1.86, z), (sx - 0.03, 1.86, z), 0.11, "metal_light", 8)
        seg(m, (sx - 0.03, 1.86, z), (sx - 0.034, 1.86, z), 0.09, "glass_dark", 8)
    gbox(m, (sx - 0.014, sx - 0.006), (1.6, 1.66), (-2.44, -1.56), "glass_dark")                     # dark pilot lamps
    for k in range(6):                                                                               # breakers, all dropped
        z = -2.42 + k * 0.168
        gbox(m, (sx - 0.02, sx - 0.006), (1.3, 1.52), (z - 0.05, z + 0.05), "panel_grey")
        gbox(m, (sx - 0.05, sx - 0.02), (1.32, 1.37), (z - 0.02, z + 0.02), "charcoal")
    gbox(m, (sx - 0.012, sx - 0.006), (2.0, 2.06), (-2.3, -1.7), "warning")
    sbox(m, (0.03, 0.26, 0.05), move(sx - 0.05, 1.05, -1.62) @ rot("Z", -30), "warning")             # main handle, off
    gbox(m, (sx - 0.03, sx), (1.0, 1.14), (-1.68, -1.56), "charcoal")
    # the lower cover is off and leaning beside it; wiring out of the opening
    gbox(m, (sx - 0.004, sx), (0.32, 1.12), (-2.54, -1.78), "glass_dark")
    for k, mat in enumerate(("warning", "metal_light", "metal_light")):
        y = 0.45 + k * 0.22
        gbox(m, (sx - 0.02, sx - 0.004), (y, y + 0.05), (-2.5, -1.82), mat)                          # bus bars
    cable(m, [(sx - 0.01, 0.9, -2.3), (sx - 0.12, 0.7, -2.26), (sx - 0.16, 0.45, -2.3), (sx - 0.14, 0.28, -2.36)],
          0.013, "charcoal")
    cable(m, [(sx - 0.01, 0.72, -2.0), (sx - 0.1, 0.5, -1.96), (sx - 0.14, 0.36, -1.98)], 0.011, "warning")
    seg(m, (sx - 0.14, 0.36, -1.98), (sx - 0.145, 0.32, -1.98), 0.006, "metal_light", 4)
    cover = move(12.4, FLOOR + 0.43, -SIDE + 0.22) @ rot("X", -14) @ rot("Z", 5)
    sbox(m, (0.76, 0.8, 0.02), cover, "panel_grey")
    patch(m, "wall_x", sx - 0.006, blob(rng, -2.1, 1.28, 0.3, 0.12, 6), "glass_dark", sign=-1.0, off=0.001)

    cable(m, [(6.66, 2.9, -1.75), (7.4, 2.64, -1.8), (8.0, 2.5, -1.82), (8.6, 2.62, -1.8), (9.24, 2.9, -1.75)],
          0.013, "charcoal")
    seams(m, X0, X1, ENG_Z, -ROOM)


# ---------------------------------------------------------------- survey lab

def bench(m, side, x, cabinets):
    """Lab bench along a side wall (side is +1 for the airlock side)."""
    z_wall, z_face = side * SIDE, side * 2.1
    gbox(m, x, (BENCH - 0.05, BENCH), (z_wall, z_face), "hull_white")
    gbox(m, x, (BENCH, BENCH + 0.12), (z_wall, z_wall - side * 0.03), "panel_grey")                  # upstand
    for x0, x1 in cabinets:
        gbox(m, (x0, x1), (FLOOR, BENCH - 0.05), (z_wall, z_face + side * 0.05), "panel_grey")
        mid = (x0 + x1) / 2
        for a, b in ((x0 + 0.03, mid - 0.015), (mid + 0.015, x1 - 0.03)):
            gbox(m, (a, b), (0.12, 0.78), (z_face + side * 0.05, z_face + side * 0.035), "hull_white")
    for xl in (x[0] + 0.03, x[1] - 0.09):
        gbox(m, (xl, xl + 0.06), (FLOOR, BENCH - 0.05), (z_face + side * 0.03, z_face + side * 0.09), "dark_grey")


def specimen_table(m, rng):
    """The table in the middle of the lab: a heavy pedestal, a rimmed steel top, four restraint straps torn
    through and two floor tethers snapped. Nothing is on it."""
    x0, x1 = TABLE_X
    cx = (x0 + x1) / 2
    gbox(m, (x0 + 0.05, x1 - 0.05), (FLOOR, FLOOR + 0.08), (-0.8, 0.8), "charcoal")
    gbox(m, (cx - 0.25, cx + 0.25), (FLOOR + 0.08, 0.8), (-0.6, 0.6), "dark_grey")
    gbox(m, (cx - 0.3, cx + 0.3), (0.3, 0.36), (-0.65, 0.65), "charcoal")
    gbox(m, (x0, x1), (0.8, BENCH), (-TABLE_Z, TABLE_Z), "metal_light")
    for z in (-TABLE_Z, TABLE_Z - 0.03):
        gbox(m, (x0, x1), (BENCH, BENCH + 0.03), (z, z + 0.03), "dark_grey")
    for x in (x0, x1 - 0.03):
        gbox(m, (x, x + 0.03), (BENCH, BENCH + 0.03), (-TABLE_Z + 0.03, TABLE_Z - 0.03), "dark_grey")
    gbox(m, (cx - 0.05, cx + 0.05), (BENCH, BENCH + 0.003), (-0.85, 0.85), "panel_grey")             # drain channel
    top = BENCH + 0.034
    for z in (-0.7, -0.25, 0.25, 0.7):                                                               # strap anchors
        for x in (x0 - 0.03, x1):
            gbox(m, (x, x + 0.03), (0.8, 0.9), (z - 0.06, z + 0.06), "dark_grey")
    # 1: torn in the middle, one half thrown back over the top, the other hanging
    strap(m, move(x0, top, -0.7) @ rot("Y", 6), 0.36)
    strap(m, move(x0 + 0.35, top, -0.74) @ rot("Y", 6) @ rot("Z", 22), 0.1)
    strap(m, move(x1 + 0.034, 0.9, -0.7) @ rot("Z", -93), 0.5)
    # 2: both halves hanging, the buckle end on the floor
    strap(m, move(x0 - 0.034, 0.9, -0.25) @ rot("Z", -87), 0.42)
    strap(m, move(x1 + 0.034, 0.9, -0.25) @ rot("Z", -91), 0.72)
    strap(m, move(x1 + 0.03, FLOOR + 0.012, -0.25) @ rot("Y", -24), 0.42)
    sbox(m, (0.09, 0.025, 0.1), move(x1 + 0.44, FLOOR + 0.02, -0.07) @ rot("Y", -24), "metal_light")
    # 3: still across, torn most of the way through and lifted
    strap(m, move(x0, top, 0.25) @ rot("Y", -3), 0.52)
    strap(m, move(x0 + 0.52, top, 0.277) @ rot("Y", -3) @ rot("Z", 28), 0.16)
    strap(m, move(x1 + 0.034, 0.9, 0.25) @ rot("Z", -90), 0.2)
    # 4: pulled out of its anchor, lying loose across the top
    strap(m, move(x0 + 0.1, top, 0.9) @ rot("Y", 32), 0.74)
    sbox(m, (0.09, 0.025, 0.1), move(x0 + 0.12, top + 0.008, 0.89) @ rot("Y", 32), "metal_light")
    strap(m, move(x0 - 0.034, 0.9, 0.7) @ rot("Z", -88), 0.14)
    # gouges in the top, between the straps
    for a, b, w in (((x0 + 0.2, -0.52), (x0 + 0.55, -0.4), 0.014), ((x0 + 0.22, -0.47), (x0 + 0.6, -0.36), 0.012),
                    ((x0 + 0.25, -0.43), (x0 + 0.52, -0.33), 0.012), ((x1 - 0.3, 0.42), (x1 - 0.1, 0.62), 0.014),
                    ((x1 - 0.34, 0.46), (x1 - 0.16, 0.66), 0.012)):
        patch(m, "floor", BENCH, stroke(a, b, w), "charcoal")
    # floor tethers: an eye plate each end, the lines snapped
    for z, run in ((-1.25, [(cx + 0.1, -1.1), (cx + 0.5, -0.95), (cx + 0.78, -1.15)]),
                   (1.25, [(cx - 0.1, 1.12), (cx - 0.42, 1.3), (cx - 0.5, 1.6)])):
        gbox(m, (cx - 0.1, cx + 0.1), (FLOOR, FLOOR + 0.02), (z - 0.1, z + 0.1), "dark_grey")
        seg(m, (cx - 0.05, FLOOR + 0.05, z), (cx + 0.05, FLOOR + 0.05, z), 0.02, "metal_light", 5)
        cable(m, [(cx, FLOOR + 0.03, z)] + [(px, FLOOR + 0.018, pz) for px, pz in run], 0.016, "metal_light", 4)
    # examination lamp over the table, knocked off level
    seg(m, (cx, CEILING, 0.0), (cx, 2.5, 0.0), 0.03, "dark_grey", 6)
    seg(m, (cx, 2.5, 0.0), (cx + 0.18, 2.38, 0.2), 0.025, "dark_grey", 6)
    m.tube(P(cx + 0.18, 2.42, 0.2), P(cx + 0.21, 2.3, 0.23), 0.2, "dark_grey", segs=8, r2=0.36)
    m.tube(P(cx + 0.21, 2.3, 0.23), P(cx + 0.212, 2.292, 0.232), 0.3, "glass_dark", segs=8)


def lab(m, rng):
    ribs(m, LAB_RIB_X, -SIDE, SIDE)
    spans = [(13.23, 14.34), (14.46, 15.45), (15.47, 16.44), (16.56, 17.67)]
    zpanels(m, SIDE, -1, spans, rng, {(0, 1): "missing", (3, 1): "white"}, rows=((1.05, 1.4), (1.5, 2.25)))
    # the far side took the strike: the upper panels pushed in over the bench, scorched at the seams
    zpanels(m, -SIDE, 1, spans, rng, {(1, 1): "bulged", (2, 1): "bulged", (3, 1): "askew"},
            rows=((1.05, 1.4), (1.5, 2.25)))
    patch(m, "wall_z", -SIDE, blob(rng, 15.46, 2.42, 0.6, 0.15), "charcoal", off=0.004)
    xpanels(m, LAB_X1, -1, [(-SIDE + 0.03, -1.55), (1.55, SIDE - 0.03)], rng)
    gbox(m, (LAB_X1 - PANEL, LAB_X1), UPPER, (-1.55, 1.55), "panel_grey")
    # the wall the door is in: white panels, scored on this side
    xpanels(m, LAB_X0, 1, [(-SIDE + 0.03, -1.75), (-1.75, -LAB_DOOR - 0.05), (LAB_DOOR + 0.05, 1.75),
                           (1.75, SIDE - 0.03)], rng, mat="hull_white")
    face = LAB_X0 + PANEL
    for z0, y0, reach, drop, n in ((0.86, 1.62, 0.34, 0.75, 4), (1.3, 1.1, 0.28, 0.62, 4), (0.95, 0.72, 0.2, 0.5, 3),
                                   (-0.9, 1.5, -0.3, 0.7, 4), (-1.25, 0.95, -0.22, 0.55, 3)):
        for k in range(n):
            a = (z0 + k * 0.05 * (1 if reach > 0 else -1), y0 - rng.uniform(0.0, 0.06))
            b = (a[0] + reach * rng.uniform(0.8, 1.1), a[1] - drop * rng.uniform(0.75, 1.0))
            patch(m, "wall_x", face, stroke(a, b, rng.uniform(0.012, 0.02)), "charcoal")
    for a, b in (((13.3, 0.25), (13.85, 0.4)), ((13.32, 0.32), (13.8, 0.47)), ((13.3, 0.39), (13.7, 0.52)),
                 ((13.35, -0.5), (13.8, -0.38)), ((13.33, -0.43), (13.74, -0.3))):                   # and the floor
        patch(m, "floor", FLOOR, stroke(a, b, 0.016), "charcoal")

    # airlock-side bench: instruments, a rack of cores, cases; and cases on the shelf over it
    bench(m, 1, (13.7, 17.1), [(13.7, 14.6), (16.2, 17.1)])
    gbox(m, (13.85, 14.25), (BENCH, BENCH + 0.06), (2.25, 2.6), "dark_grey")                         # scope
    seg(m, (13.95, BENCH + 0.06, 2.52), (13.95, BENCH + 0.42, 2.52), 0.035, "panel_grey", 6)
    gbox(m, (13.93, 14.2), (BENCH + 0.36, BENCH + 0.44), (2.47, 2.57), "panel_grey")
    seg(m, (14.14, BENCH + 0.36, 2.52), (14.14, BENCH + 0.2, 2.52), 0.03, "charcoal", 6)
    gbox(m, (16.5, 17.0), (BENCH, BENCH + 0.05), (2.36, 2.6), "dark_grey")                           # core rack
    gbox(m, (16.5, 17.0), (BENCH + 0.2, BENCH + 0.22), (2.36, 2.6), "dark_grey")
    for k, mat in enumerate(("regolith", "ice", "rust", None, "regolith")):
        if mat:
            core_tube(m, (16.56 + k * 0.095, BENCH + 0.05, 2.48), (16.56 + k * 0.095, BENCH + 0.4, 2.48), mat, 0.035)
    case(m, 15.75, BENCH, 2.42, turn=-6)
    gbox(m, (14.6, 17.0), (1.5, 1.53), (2.38, SIDE), "panel_grey")                                   # shelf
    for x in (14.7, 16.9):
        gbox(m, (x - 0.02, x + 0.02), (1.38, 1.5), (2.42, SIDE), "dark_grey")
    case(m, 15.0, 1.53, 2.52, (0.5, 0.24, 0.3))
    case(m, 15.62, 1.53, 2.53, (0.5, 0.24, 0.3), 3, "panel_grey")

    # far-side bench: the big case open and empty, a rack knocked over, the shelf down at one end
    bench(m, -1, (13.7, 17.1), [(13.7, 14.6), (16.2, 17.1)])
    cz, cy, hd = -2.33, BENCH, 0.21
    cx0, cx1 = 14.15, 15.05
    gbox(m, (cx0, cx1), (cy, cy + 0.03), (cz - hd, cz + hd), "hull_white")
    for z in (cz - hd, cz + hd - 0.03):
        gbox(m, (cx0, cx1), (cy + 0.03, cy + 0.3), (z, z + 0.03), "hull_white")
    for x in (cx0, cx1 - 0.03):
        gbox(m, (x, x + 0.03), (cy + 0.03, cy + 0.3), (cz - hd + 0.03, cz + hd - 0.03), "hull_white")
    gbox(m, (cx0 + 0.03, cx1 - 0.03), (cy + 0.03, cy + 0.12), (cz - hd + 0.03, cz + hd - 0.03), "charcoal")    # foam
    patch(m, "floor", cy + 0.12, [(cx0 + 0.16, cz - 0.1), (cx0 + 0.3, cz - 0.15), (cx1 - 0.22, cz - 0.13),
                                  (cx1 - 0.12, cz), (cx1 - 0.22, cz + 0.13), (cx0 + 0.3, cz + 0.15),
                                  (cx0 + 0.16, cz + 0.1)], "glass_dark", off=0.001)                  # the cut-out
    lid = move(cx0, cy + 0.3, cz - hd) @ rot("X", -6)                                               # thrown back
    sbox(m, (0.9, 2 * hd, 0.06), lid @ move(0.45, hd, -0.03), "hull_white")
    sbox(m, (0.84, 2 * hd - 0.06, 0.012), lid @ move(0.45, hd, 0.004), "charcoal")
    for x in (cx0 + 0.22, cx1 - 0.22):
        sbox(m, (0.06, 0.1, 0.012), move(x, cy + 0.27, cz + hd + 0.03) @ rot("X", 50), "warning")    # latches, sprung
    for k in range(2):                                                                               # its restraint clips
        sbox(m, (0.05, 0.02, 0.16), move(cx0 + 0.3 + k * 0.32, cy + 0.135, cz + 0.1) @ rot("Y", 20 + 50 * k),
             "metal_light")
    tipped = move(16.3, BENCH + 0.025, -2.4) @ rot("Y", 12)
    sbox(m, (0.5, 0.05, 0.24), tipped, "dark_grey")
    sbox(m, (0.5, 0.24, 0.02), tipped @ move(0, 0.1, -0.1), "dark_grey")
    core_tube(m, (15.75, BENCH + 0.045, -2.3), (16.1, BENCH + 0.045, -2.22), "regolith", 0.035)
    core_tube(m, (15.55, BENCH + 0.045, -2.5), (15.88, BENCH + 0.045, -2.58), "ice", 0.035)
    core_tube(m, (16.5, FLOOR + 0.045, -1.95), (16.82, FLOOR + 0.045, -2.02), "rust", 0.035)          # one on the floor
    drop = move(14.5, 1.6, -SIDE + 0.17) @ rot("Z", -11)
    sbox(m, (2.3, 0.03, 0.3), drop @ move(1.15, 0, 0), "panel_grey")
    sbox(m, (0.04, 0.14, 0.26), move(14.56, 1.52, -SIDE + 0.15), "dark_grey")
    case(m, 16.55, 1.16, -2.5, (0.5, 0.24, 0.3), 14, "panel_grey")                                   # slid to the low end

    # rack across the far wall: cases and long cores, one space empty
    rx = (17.25, LAB_X1 - PANEL)
    for z in (-1.5, -0.5, 0.5, 1.5):
        gbox(m, (rx[0], rx[0] + 0.05), (FLOOR, 2.05), (z - 0.025, z + 0.025), "dark_grey")
    for y in (0.2, 0.75, 1.3, 1.85):
        gbox(m, rx, (y, y + 0.03), (-1.5, 1.5), "panel_grey")
    xm = (rx[0] + rx[1]) / 2 + 0.02
    for y, z, mat in ((0.23, -1.0, "hull_white"), (0.23, 0.0, "panel_grey"), (0.23, 1.0, "hull_white"),
                      (0.78, -1.0, "hull_white"), (0.78, 1.0, "panel_grey"), (1.33, 0.0, "hull_white")):
        case(m, xm, y, z, (0.34, 0.26, 0.6), 0, mat)                                                 # (0.78, 0) is gone
    for k, mat in enumerate(("regolith", "ice")):
        core_tube(m, (xm - 0.07 + k * 0.14, 1.385, 0.6), (xm - 0.07 + k * 0.14, 1.385, 1.45), mat, 0.05)
    for k, mat in enumerate(("rust", "regolith")):
        core_tube(m, (xm - 0.07 + k * 0.14, 1.385, -1.45), (xm - 0.07 + k * 0.14, 1.385, -0.6), mat, 0.05)
    for k, mat in enumerate(("ice", "regolith", "rust")):
        core_tube(m, (xm, 1.88, -1.2 + k * 0.4), (xm, 2.16, -1.2 + k * 0.4), mat, 0.05)

    specimen_table(m, rng)

    # a stool on its side in the corner by the door
    lie = move(13.5, FLOOR + 0.16, 1.5) @ rot("Y", -35) @ rot("Z", -90)
    for p, q, r, mat in (((0, 0, 0), (0, 0.44, 0), 0.03, "metal_light"), ((0, 0.44, 0), (0, 0.5, 0), 0.16, "accent_dark"),
                         ((0, 0, 0), (0, 0.03, 0), 0.15, "dark_grey")):
        a, b = lie @ Vector(p), lie @ Vector(q)
        seg(m, tuple(a), tuple(b), r, mat, 8)

    # overhead
    seg(m, (LAB_X0, 2.8, SIDE - 0.14), (LAB_X1, 2.8, SIDE - 0.14), 0.04, "metal_light", 6)
    seg(m, (LAB_X0, 2.66, SIDE - 0.12), (LAB_X1, 2.66, SIDE - 0.12), 0.02, "charcoal", 5)
    seg(m, (LAB_X0, 2.8, -SIDE + 0.14), (15.0, 2.8, -SIDE + 0.14), 0.04, "metal_light", 6)
    seg(m, (15.0, 2.8, -SIDE + 0.14), (15.5, 2.6, -SIDE + 0.3), 0.04, "metal_light", 6)               # sheared
    seg(m, (16.2, 2.74, -SIDE + 0.2), (LAB_X1, 2.8, -SIDE + 0.14), 0.04, "metal_light", 6)
    cable(m, [(16.56, 2.9, -1.9), (16.8, 2.6, -2.0), (16.95, 2.35, -2.1), (17.0, 2.18, -2.12)], 0.014, "charcoal")
    cable(m, [(14.46, 2.9, 1.0), (15.0, 2.66, 1.04), (15.45, 2.56, 1.05), (15.9, 2.66, 1.04), (16.44, 2.9, 1.0)],
          0.013, "charcoal")
    seams(m, LAB_X0, LAB_X1, -2.1, 2.1)
    for z in (-0.9, 0.9):
        gbox(m, (LAB_X0, rx[0]), (FLOOR, FLOOR + 0.004), (z - 0.012, z + 0.012), "charcoal")


def build():
    rng = random.Random(23)
    m = Mesh()
    corridor(m, rng)
    crew_quarters(m, rng)
    engineering(m, rng)
    lab(m, rng)
    return m.obj("AftDressing")


if __name__ == "__main__":
    run(__file__, build, META)
