"""Ship exterior: the crashed hull's outer shell, built around the 12 x 3.5 x 6 m greybox interior."""
import math
import os
import random
import sys

from mathutils import Matrix, Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, run  # noqa: E402

META = {
    "order": 3,
    "scale": "human",
    "based_on": "Lifting-body shuttles and dropships (Dream Chaser, HL-20): a blunt nose under a hooded "
                "cockpit window, a high wing, a dorsal fin and a block of engine bells, here after a belly "
                "landing: nose dug in, one wing torn off, panels missing",
    "references": [
        "https://en.wikipedia.org/wiki/Dream_Chaser",
        "https://en.wikipedia.org/wiki/HL-20_Personnel_Launch_System",
        "https://en.wikipedia.org/wiki/Lifting_body",
    ],
    "notes": "A visual shell only: it wraps the interior box in `scenes/ship/ship.tscn` (x -6..6, y -0.2..3.3, "
             "z -3..3 there) and leaves the cockpit window and the airlock doorway open. The nose is at +Y, "
             "so the scene turns it to face -X. The geometry is written in the ship scene's coordinates. "
             "`ExteriorLight` is the emissive lamp over the airlock door; `BrokenWing` lies on the ground "
             "on the side away from the door.",
}

# The interior box this shell wraps, in the ship scene's coordinates (x along the ship, nose at -x;
# y up; the airlock door is on the +z side).
HALF_LENGTH = 6.0
HALF_WIDTH = 3.0
FLOOR_Y = -0.2
ROOF_Y = 3.3
SKIN = 0.05                      # how far the plating stands off the box
SIDE = HALF_WIDTH + SKIN
END = HALF_LENGTH + SKIN
PANEL_GAP = 0.03
PANEL_COLUMNS = [-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0]
PANEL_ROWS = [(1.1, 2.2), (2.2, ROOF_Y)]
SKIRT_TOP = 1.1
DOOR_COLUMN = 4                  # index into PANEL_COLUMNS of the column the airlock door is in
DOOR_X = (2.28, 3.72)
# (side, column, row) of the plates that were torn off: side is +1 for the door side, -1 for the other
MISSING_PANELS = {(-1, 1, 0), (-1, 3, 1), (-1, 4, 0), (1, 0, 1), (1, 2, 0)}
SCORCHED_PANELS = {(-1, 5, 0), (-1, 5, 1), (1, 5, 1)}


def P(x, y, z):
    """A point in the ship scene's coordinates, as asset coordinates (nose at +Y, +Z up)."""
    return (-z, -x, y)


def gbox(m, x, y, z, mat):
    """Box between two corners given as (low, high) pairs in the ship scene's coordinates."""
    size = (z[1] - z[0], x[1] - x[0], y[1] - y[0])
    center = (-(z[0] + z[1]) / 2, -(x[0] + x[1]) / 2, (y[0] + y[1]) / 2)
    m.box(size, center, mat)


def solid(m, sections, mat, xf=None):
    """Closed loft through sections of equal point count, each a list of ship-scene points."""
    n = len(sections[0])
    verts = []
    for section in sections:
        for p in section:
            p = xf @ Vector(p) if xf else p
            verts.append(P(*p))
    faces = []
    for i in range(len(sections) - 1):
        a, b = i * n, (i + 1) * n
        faces += [(a + k, a + (k + 1) % n, b + (k + 1) % n, b + k) for k in range(n)]
    faces.append(tuple(range(n)))
    faces.append(tuple(range((len(sections) - 1) * n, len(sections) * n)))
    m.add(verts, faces, mat)


def at_x(x, profile):
    """Section across the ship at x from (z, y) points."""
    return [(x, y, z) for z, y in profile]


def at_z(z, profile):
    """Section along the ship at z from (x, y) points."""
    return [(x, y, z) for x, y in profile]


def side_plating(m, side, rng, intact=False):
    for col in range(len(PANEL_COLUMNS) - 1):
        x = (PANEL_COLUMNS[col] + PANEL_GAP, PANEL_COLUMNS[col + 1] - PANEL_GAP)
        for row, (y0, y1) in enumerate(PANEL_ROWS):
            if side > 0 and col == DOOR_COLUMN and row == 0:
                continue                                             # the airlock doorway
            y = (y0 + PANEL_GAP, y1 - PANEL_GAP)
            z = sorted((side * (HALF_WIDTH - 0.02), side * SIDE))
            if not intact and (side, col, row) in MISSING_PANELS:
                gbox(m, x, y, sorted((side * (HALF_WIDTH - 0.02), side * (HALF_WIDTH + 0.012))), "charcoal")
                for k in range(4):                                   # the ribs the plate was fixed to
                    rx = x[0] + 0.25 + k * 0.48
                    gbox(m, (rx, rx + 0.07), y, sorted((side * HALF_WIDTH, side * (SIDE - 0.01))), "dark_grey")
                continue
            if not intact and (side, col, row) in SCORCHED_PANELS:
                mat = "charcoal"
            else:
                mat = "panel_grey" if rng.random() < 0.3 else "hull_white"
            gbox(m, x, y, z, mat)
    # stripe along the waist, where the plating meets the skirt
    for x in ((-END, DOOR_X[0] - 0.28), (DOOR_X[1] + 0.28, END)) if side > 0 else ((-END, END),):
        gbox(m, x, (SKIRT_TOP - 0.02, SKIRT_TOP + 0.1), sorted((side * HALF_WIDTH, side * (SIDE + 0.02))), "dark_grey")


def skirt(m, side, x0, x1):
    """Lower hull: flares out below the waist and runs into the ground."""
    profile = [(side * (HALF_WIDTH + 0.02), SKIRT_TOP), (side * 3.55, 0.4), (side * 3.55, -0.25),
               (side * (HALF_WIDTH + 0.02), -0.25)]
    solid(m, [at_x(x0, profile), at_x(x1, profile)], "panel_grey")


def mirrored(sections):
    """The sections of a loft on the other side of the ship's centre line."""
    return [[(x, y, -z) for x, y, z in section] for section in sections]


def build(intact=False):
    """The crashed hull, or with intact=True the ship as it flew: see ship_flight.py."""
    rng = random.Random(4)
    m = Mesh()

    # ---- sides
    side_plating(m, 1, rng, intact)
    side_plating(m, -1, rng, intact)
    skirt(m, 1, -END, DOOR_X[0] - 0.28)
    skirt(m, 1, DOOR_X[1] + 0.28, END)
    skirt(m, -1, -END, END)
    # a plate hanging by its top edge, under one of the gaps
    if not intact:
        hang = [(-3.9, 2.15), (-2.1, 2.15), (-2.1, 2.1), (-3.9, 2.1)]
        solid(m, [[(x, y, -SIDE) for x, y in hang],
                  [(x + 0.1, y - 1.0, -SIDE - 0.5 - 0.04 * i) for i, (x, y) in enumerate(hang)]], "hull_white")

    # ---- airlock doorway (door side, column 2..4 m, up to the first row of plating)
    for x in ((DOOR_X[0] - 0.28, DOOR_X[0]), (DOOR_X[1], DOOR_X[1] + 0.28)):
        gbox(m, x, (FLOOR_Y, 2.2), (HALF_WIDTH - 0.02, SIDE + 0.03), "dark_grey")
    gbox(m, (DOOR_X[0] - 0.28, DOOR_X[1] + 0.28), (2.17, 2.32), (HALF_WIDTH - 0.02, SIDE + 0.04), "warning")
    for x in ((DOOR_X[0] - 0.24, DOOR_X[0] - 0.04), (DOOR_X[1] + 0.04, DOOR_X[1] + 0.24)):   # hazard blocks
        for y in ((0.3, 0.6), (0.9, 1.2), (1.5, 1.8)):
            gbox(m, x, y, (SIDE, SIDE + 0.045), "warning")

    # ---- front wall around the cockpit window (window: y 1.3..2.3, z -1.75..1.75)
    front = (-END, -HALF_LENGTH + 0.02)
    gbox(m, front, (2.33, ROOF_Y), (-SIDE, SIDE), "hull_white")
    gbox(m, front, (1.2, 2.33), (1.78, SIDE), "hull_white")
    gbox(m, front, (1.2, 2.33), (-SIDE, -1.78), "hull_white")
    for z in (-1.78, 1.72):                                                     # window posts
        gbox(m, (-END - 0.04, -END), (1.2, 2.36), (z, z + 0.06), "dark_grey")

    # ---- nose: runs down from under the window into the ground, knocked off line by the impact
    if intact:
        nose = [
            [(-2.2, -0.25), (2.2, -0.25), (2.1, 0.95), (-2.1, 0.95)],
            [(-0.9, 0.0), (0.9, 0.0), (0.8, 0.6), (-0.8, 0.6)],
        ]
    else:
        nose = [
            [(-2.1, -0.4), (2.3, -0.4), (2.2, 0.95), (-2.0, 0.85)],
            [(-0.5, -0.7), (1.3, -0.7), (1.2, 0.15), (-0.4, 0.05)],
        ]
    solid(m, [
        at_x(-HALF_LENGTH - 0.02, [(-SIDE, -0.25), (SIDE, -0.25), (SIDE, 1.25), (-SIDE, 1.25)]),
        at_x(-8.4, nose[0]),
        at_x(-10.6, nose[1]),
    ], "hull_white")
    gbox(m, (-6.6, -6.02), (1.25, 1.31), (-1.9, 1.9), "dark_grey")              # sill under the window
    for z in (-2.5, 2.5):                                                       # thruster blocks
        gbox(m, (-7.3, -6.7), (0.95, 1.3), (z - 0.25, z + 0.25), "dark_grey")
        m.tube(P(-7.3, 1.12, z), P(-7.5, 1.12, z), 0.07, "charcoal", segs=6, r2=0.1)

    # ---- roof fairing, from the brow over the window back over the engines
    full = [(-SIDE, ROOF_Y - 0.02), (SIDE, ROOF_Y - 0.02), (1.7, 3.95), (-1.7, 3.95)]
    solid(m, [
        at_x(-7.4, [(-2.7, 2.45), (2.7, 2.45), (1.5, 2.9), (-1.5, 2.9)]),
        at_x(-END, full),
        at_x(END, full),
        at_x(7.4, [(-2.5, 3.0), (2.5, 3.0), (1.4, 3.4), (-1.4, 3.4)]),
    ], "hull_white")
    solid(m, [at_z(-0.08, [(2.5, 3.9), (5.8, 3.9), (6.3, 5.3), (5.3, 5.3)]),
              at_z(0.08, [(2.5, 3.9), (5.8, 3.9), (6.3, 5.3), (5.3, 5.3)])], "panel_grey")   # dorsal fin
    gbox(m, (-1.2, 0.2), (3.93, 4.1), (-0.6, 0.6), "panel_grey")                # roof hatch
    gbox(m, (1.0, 1.6), (3.93, 4.2), (0.7, 1.2), "dark_grey")                   # vent
    # aerial, bent in the crash
    m.tube(P(-3.0, 3.9, 0.9), P(-3.0 if intact else -3.5, 5.2, 0.9), 0.03, "metal_light", segs=5)
    m.cyl(0.35, 0.12, P(-4.2, 4.0, -0.7), "dark_grey", segs=8)                  # sensor dome base
    m.cyl(0.25, 0.16, P(-4.2, 4.1, -0.7), "glass_dark", segs=8, r2=0.12)

    # ---- engine block
    gbox(m, (HALF_LENGTH - 0.02, END), (FLOOR_Y, ROOF_Y), (-SIDE, SIDE), "panel_grey")
    gbox(m, (HALF_LENGTH, 7.4), (0.1, 3.0), (-2.5, 2.5), "dark_grey")
    askew = (8.7, 1.55, -1.25) if intact else (8.55, 1.15, -1.65)               # the second bell is knocked askew
    for z, end in ((1.25, (8.7, 1.55, 1.25)), (-1.25, askew)):
        m.tube(P(7.4, 1.55, z), P(*end), 0.7, "charcoal", segs=10, r2=0.95)
        m.tube(P(7.0, 1.55, z), P(7.4, 1.55, z), 0.5, "metal_light", segs=10, r2=0.7)
    m.tube(P(7.4, 2.6, 0.0), P(8.1, 2.6, 0.0), 0.3, "charcoal", segs=8, r2=0.42)
    for z in (-2.2, 2.2):                                                       # heat-stained strakes
        gbox(m, (6.2, 7.6), (0.4, 2.6), (z - 0.06, z + 0.06), "charcoal")

    # ---- wings: high on the hull, so the door side one roofs over the airlock
    root = [(0.8, 2.45), (5.6, 2.45), (5.6, 2.75), (0.8, 2.75)]
    wing = [at_z(HALF_WIDTH + 0.02, root),
            at_z(5.6, [(2.2, 2.42), (5.7, 2.42), (5.7, 2.66), (2.2, 2.66)]),
            at_z(7.2, [(3.6, 2.05), (5.5, 2.05), (5.5, 2.18), (3.6, 2.18)])]
    solid(m, wing, "hull_white")
    if intact:
        # what the window, the doorway and the open belly would otherwise show through to
        gbox(m, (-HALF_LENGTH, HALF_LENGTH), (FLOOR_Y - 0.04, ROOF_Y), (-HALF_WIDTH, HALF_WIDTH), "glass_dark")
        root_ob = m.obj("ShipFlight")
        torn = Mesh()
        solid(torn, mirrored(wing), "hull_white")
        torn.obj("TornWing", root_ob, origin=P(3.2, 2.6, -HALF_WIDTH))
    else:
        solid(m, [at_z(-HALF_WIDTH - 0.02, root),
                  at_z(-4.3, [(1.2, 2.5), (5.3, 2.47), (5.2, 2.7), (1.5, 2.72)])], "hull_white")
        gbox(m, (1.2, 5.3), (2.5, 2.7), (-4.34, -4.3), "charcoal")                  # torn end
        for x, reach in ((1.9, 0.5), (3.2, 0.9), (4.6, 0.35)):                      # spars left sticking out
            gbox(m, (x, x + 0.1), (2.54, 2.66), (-4.3 - reach, -4.3), "dark_grey")
        root_ob = m.obj("ShipExterior")

    # ---- lamp over the airlock door, under the wing
    lamp = Mesh()
    gbox(lamp, (2.85, 3.15), (2.35, 2.44), (SIDE, 3.22), "emit_amber")
    lamp.obj("ExteriorLight", root_ob, origin=P(3.0, 2.4, 3.13))
    if intact:
        return root_ob

    # ---- the torn-off wing, lying on the ground on the far side
    lie = (Matrix.Translation((2.5, 0.36, -7.0)) @ Matrix.Rotation(math.radians(156), 4, "Y")
           @ Matrix.Rotation(math.radians(10), 4, "Z"))
    w = Mesh()
    solid(w, [at_z(0.0, [(-1.9, 0.0), (1.9, 0.0), (1.8, 0.24), (-1.7, 0.24)]),
              at_z(2.4, [(-0.9, 0.02), (1.9, 0.02), (1.9, 0.24), (-0.9, 0.24)]),
              at_z(4.2, [(0.3, 0.06), (1.8, 0.06), (1.8, 0.2), (0.3, 0.2)])], "hull_white", xf=lie)
    solid(w, [at_z(-0.04, [(-1.7, 0.04), (1.7, 0.04), (1.7, 0.2), (-1.7, 0.2)]),
              at_z(0.0, [(-1.7, 0.04), (1.7, 0.04), (1.7, 0.2), (-1.7, 0.2)])], "charcoal", xf=lie)
    for x, reach in ((-1.0, 0.6), (0.3, 0.35), (1.2, 0.8)):
        solid(w, [at_z(-reach, [(x, 0.07), (x + 0.1, 0.07), (x + 0.1, 0.17), (x, 0.17)]),
                  at_z(0.0, [(x, 0.07), (x + 0.1, 0.07), (x + 0.1, 0.17), (x, 0.17)])], "dark_grey", xf=lie)
    w.obj("BrokenWing", root_ob, origin=P(*(lie @ Vector((0, 0, 2.0)))))
    return root_ob


if __name__ == "__main__":
    run(__file__, build, META)
