"""Ship exterior: the crashed hull's outer shell, built around the 24 x 3.5 x 6 m greybox interior."""
import math
import os
import random
import sys

from mathutils import Matrix, Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, T, arc, run  # noqa: E402

META = {
    "order": 3,
    "scale": "human",
    "based_on": "Lifting-body shuttles and dropships (Dream Chaser, HL-20): a blunt nose under a hooded "
                "cockpit window, a high wing, a dorsal fin and a block of engine bells, here after a belly "
                "landing: nose dug in, one wing torn off, panels missing, and the comet strike that brought it "
                "down burnt into the aft flank",
    "references": [
        "https://en.wikipedia.org/wiki/Dream_Chaser",
        "https://en.wikipedia.org/wiki/HL-20_Personnel_Launch_System",
        "https://en.wikipedia.org/wiki/Lifting_body",
    ],
    "notes": "A visual shell only: it wraps the interior box in `scenes/ship/ship.tscn` (x -6..18, y -0.2..3.3, "
             "z -3..3 there) and leaves the cockpit window and the airlock doorway open. The nose is at +Y, "
             "so the scene turns it to face -X. The geometry is written in the ship scene's coordinates. "
             "`ExteriorLight` is the emissive lamp over the airlock door; `BrokenWing` lies on the ground "
             "on the side away from the door. The strike wound is on the upper flank of that side at "
             "x 14..17; it is surface damage only and does not open into the survey lab behind it.",
}

# The interior box this shell wraps, in the ship scene's coordinates (x along the ship, nose at -x;
# y up; the airlock door is on the +z side).
NOSE_X = -6.0
TAIL_X = 18.0
HALF_WIDTH = 3.0
FLOOR_Y = -0.2
ROOF_Y = 3.3
SKIN = 0.05                      # how far the plating stands off the box
SIDE = HALF_WIDTH + SKIN
FRONT = NOSE_X - SKIN
AFT = TAIL_X + SKIN
PANEL_GAP = 0.03
PANEL_COLUMNS = [NOSE_X + 2.0 * k for k in range(13)]
PANEL_ROWS = [(1.1, 2.2), (2.2, ROOF_Y)]
SKIRT_TOP = 1.1
DOOR_COLUMN = 4                  # index into PANEL_COLUMNS of the column the airlock door is in
DOOR_X = (2.28, 3.72)
# (side, column, row) of the damaged plates: side is +1 for the door side, -1 for the other. The damage is
# kept to the nose, which took the impact, and around the comet strike, so the rest of the hull reads clean.
MISSING_PANELS = {(-1, 1, 0), (-1, 3, 1), (1, 0, 1), (1, 2, 0)}
SCORCHED_PANELS = {(-1, 9, 1), (-1, 11, 0)}
BUCKLED_PANELS = {(1, 1, 1), (-1, 2, 1), (-1, 8, 0)}
RADIATOR_PANELS = {(1, 7, 1), (1, 8, 1)}
STRIKE_PANELS = {(-1, 10, 1), (-1, 11, 1)}    # replaced by the strike wound
STRIKE_X = (14.0, 18.0)
ENGINE_X = TAIL_X - 6.0          # the engine block was written for a hull that ended at x 6
HULL_BEVEL = 0.06                # rounding on the long edges of the hull lofts, so they catch a highlight


def P(x, y, z):
    """A point in the ship scene's coordinates, as asset coordinates (nose at +Y, +Z up)."""
    return (-z, -x, y)


def gbox(m, x, y, z, mat):
    """Box between two corners given as (low, high) pairs in the ship scene's coordinates."""
    size = (z[1] - z[0], x[1] - x[0], y[1] - y[0])
    center = (-(z[0] + z[1]) / 2, -(x[0] + x[1]) / 2, (y[0] + y[1]) / 2)
    m.box(size, center, mat, bevel_segs=1)


def solid(m, sections, mat, xf=None, bevel=0.0):
    """Closed loft through sections of equal point count, each a list of ship-scene points. Faceted unless
    given a bevel: the intact hull pieces round their edges by `bevel` metres; wreckage and ice stay
    broken and sharp."""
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
    if bevel > 0.0:
        m.add(verts, faces, mat, bevel=bevel)
    else:
        m.add(verts, faces, mat, smooth=False)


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
            # a dark backing behind the whole bay, so the gaps between plates read as clean seams
            gbox(m, (PANEL_COLUMNS[col], PANEL_COLUMNS[col + 1]), (y0, y1),
                 sorted((side * (HALF_WIDTH - 0.04), side * (HALF_WIDTH - 0.02))), "dark_grey")
            if not intact and (side, col, row) in MISSING_PANELS:
                gbox(m, x, y, sorted((side * (HALF_WIDTH - 0.02), side * (HALF_WIDTH + 0.012))), "charcoal")
                for k in range(4):                                   # the ribs the plate was fixed to
                    rx = x[0] + 0.25 + k * 0.48
                    gbox(m, (rx, rx + 0.07), y, sorted((side * HALF_WIDTH, side * (SIDE - 0.01))), "dark_grey")
                continue
            if not intact and (side, col, row) in STRIKE_PANELS:
                continue
            if not intact and (side, col, row) in SCORCHED_PANELS:
                mat = "charcoal"
            else:
                mat = "hull_white"
            if (side, col, row) in RADIATOR_PANELS:
                gbox(m, x, y, z, "dark_grey")
                for k in range(7):                                   # fins
                    fx = x[0] + 0.16 + k * 0.27
                    gbox(m, (fx, fx + 0.06), (y[0] + 0.1, y[1] - 0.1),
                         sorted((side * SIDE, side * (SIDE + 0.06))), "metal_light")
                continue
            if not intact and (side, col, row) in BUCKLED_PANELS:
                buckled_plate(m, side, x, y, mat, rng)
                continue
            gbox(m, x, y, z, mat)
    # stripe along the waist, where the plating meets the skirt
    for x in ((FRONT, DOOR_X[0] - 0.28), (DOOR_X[1] + 0.28, AFT)) if side > 0 else ((FRONT, AFT),):
        gbox(m, x, (SKIRT_TOP - 0.02, SKIRT_TOP + 0.1), sorted((side * HALF_WIDTH, side * (SIDE + 0.02))), "dark_grey")


def buckled_plate(m, side, x, y, mat, rng):
    """A plate the crash has sprung: pushed out into a shallow pyramid, off-centre."""
    back, face = side * (HALF_WIDTH - 0.02), side * SIDE
    apex = (x[0] + (x[1] - x[0]) * rng.uniform(0.3, 0.7), y[0] + (y[1] - y[0]) * rng.uniform(0.3, 0.7),
            side * (SIDE + rng.uniform(0.12, 0.2)))
    corners = [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]
    verts = [P(px, py, face) for px, py in corners] + [P(px, py, back) for px, py in corners] + [P(*apex)]
    faces = [(k, (k + 1) % 4, 8) for k in range(4)]
    faces += [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)] + [(4, 5, 6, 7)]
    m.add(verts, faces, mat, smooth=False)


def shard(m, points, mat, thickness=0.04):
    """A flat piece of torn plating on the far side from the door. points are (x, y, out), with out the
    distance each corner has been bent away from the hull."""
    n = len(points)
    verts = [P(x, y, -(SIDE + out)) for x, y, out in points]
    verts += [P(x, y, -(SIDE + out + thickness)) for x, y, out in points]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    faces += [tuple(range(n)), tuple(range(n, 2 * n))]
    m.add(verts, faces, mat, smooth=False)


def strike_wound(m):
    """Where the comet hit: the plating of two upper bays burnt off the far flank, the edges peeled back,
    the frames bent and the fairing above scorched. The pressure hull behind is blackened but whole."""
    x0, x1 = STRIKE_X[0] + PANEL_GAP, STRIKE_X[1] - PANEL_GAP
    y0, y1 = PANEL_ROWS[1][0] + PANEL_GAP, PANEL_ROWS[1][1] - PANEL_GAP
    gbox(m, (x0, x1), (y0, y1), (-(HALF_WIDTH + 0.012), -(HALF_WIDTH - 0.02)), "charcoal")
    # the seat of the impact, glazed
    core = [(15.0, 2.5), (15.7, 2.34), (16.5, 2.5), (16.8, 2.85), (16.4, 3.16), (15.6, 3.2), (15.05, 2.95)]
    shard(m, [(x, y, -0.035) for x, y in core], "glass_dark", 0.012)
    # frames: whole at the edges, snapped and bent out either side of the hit
    for x in (14.25, 14.75, 17.2, 17.65):
        gbox(m, (x, x + 0.07), (y0, y1), (-(SIDE - 0.01), -HALF_WIDTH), "dark_grey")
    for x, top, lean in ((15.3, 2.75, 0.22), (16.3, 2.6, 0.3)):
        solid(m, [[(x, y0, -HALF_WIDTH), (x + 0.07, y0, -HALF_WIDTH), (x + 0.07, y0, -SIDE), (x, y0, -SIDE)],
                  [(x + 0.1, top, -HALF_WIDTH - lean), (x + 0.17, top, -HALF_WIDTH - lean),
                   (x + 0.17, top, -SIDE - lean), (x + 0.1, top, -SIDE - lean)]], "dark_grey")
    for x, bottom, lean in ((15.75, 2.95, 0.16),):
        solid(m, [[(x, y1, -HALF_WIDTH), (x + 0.07, y1, -HALF_WIDTH), (x + 0.07, y1, -SIDE), (x, y1, -SIDE)],
                  [(x - 0.08, bottom, -HALF_WIDTH - lean), (x - 0.01, bottom, -HALF_WIDTH - lean),
                   (x - 0.01, bottom, -SIDE - lean), (x - 0.08, bottom, -SIDE - lean)]], "dark_grey")
    # what is left of the plating, peeled back from the hole
    shard(m, [(x0, y0, 0.0), (x0, y1, 0.0), (14.95, 2.95, 0.42)], "hull_white")
    shard(m, [(x0, y0, 0.0), (15.3, y0, 0.0), (14.9, 2.55, 0.3)], "charcoal")
    shard(m, [(x1, y1, 0.0), (x1, y0, 0.0), (17.05, 2.6, 0.5)], "charcoal")
    shard(m, [(16.2, y0, 0.0), (17.4, y0, 0.0), (16.9, 2.48, 0.26)], "hull_white")
    shard(m, [(15.2, y1, 0.0), (16.9, y1, 0.0), (16.3, 3.02, 0.34)], "charcoal")
    # the fairing above: a burnt slab up the slope and a lip curled off its edge
    edge_z, edge_y, rise_z, rise_y = -SIDE, ROOF_Y - 0.02, 1.35, 0.67

    def slope(t, off):
        return (edge_z + rise_z * t - 0.445 * off, edge_y + rise_y * t + 0.896 * off)

    solid(m, [at_x(14.5, [slope(0.0, 0.0), slope(0.45, 0.0), slope(0.45, 0.035), slope(0.0, 0.035)]),
              at_x(15.6, [slope(0.0, 0.0), slope(0.85, 0.0), slope(0.85, 0.035), slope(0.0, 0.035)]),
              at_x(16.6, [slope(0.0, 0.0), slope(0.7, 0.0), slope(0.7, 0.035), slope(0.0, 0.035)]),
              at_x(17.5, [slope(0.0, 0.0), slope(0.3, 0.0), slope(0.3, 0.035), slope(0.0, 0.035)])], "charcoal")
    solid(m, [at_x(15.4, [slope(0.05, 0.035), slope(0.4, 0.035), slope(0.4, 0.05), slope(0.05, 0.05)]),
              at_x(16.3, [slope(0.05, 0.035), slope(0.5, 0.035), slope(0.5, 0.05), slope(0.05, 0.05)])], "glass_dark")
    solid(m, [at_x(15.1, [slope(0.0, 0.035), slope(0.12, 0.035), slope(0.12, 0.08), slope(0.0, 0.08)]),
              at_x(15.9, [slope(-0.1, 0.3), slope(0.1, 0.22), slope(0.1, 0.27), slope(-0.1, 0.35)]),
              at_x(16.6, [slope(0.0, 0.035), slope(0.12, 0.035), slope(0.12, 0.08), slope(0.0, 0.08)])], "hull_white")
    # comet ice still wedged in the wound, and what fell out of it onto the skirt and the ground
    for (x, y, z), size, mat in (((15.55, 2.72, -SIDE - 0.08), 0.24, "ice"), ((16.35, 2.95, -SIDE - 0.06), 0.16, "ice"),
                                 ((15.2, 0.5, -3.75), 0.3, "charcoal"), ((16.1, 0.0, -4.15), 0.42, "ice"),
                                 ((16.9, -0.05, -3.9), 0.3, "charcoal"), ((15.0, -0.1, -4.4), 0.22, "ice")):
        solid(m, [[(x - size, y - size * 0.5, z + size * 0.4), (x + size * 0.8, y - size * 0.6, z + size * 0.5),
                   (x + size * 0.6, y - size * 0.4, z - size * 0.7), (x - size * 0.7, y - size * 0.5, z - size * 0.5)],
                  [(x - size * 0.4, y + size * 0.5, z + size * 0.2), (x + size * 0.3, y + size * 0.7, z + size * 0.1),
                   (x + size * 0.2, y + size * 0.4, z - size * 0.3), (x - size * 0.3, y + size * 0.3, z - size * 0.2)]],
              mat)
    # soot dragged aft and down from the hit
    shard(m, [(14.6, 1.15, 0.0), (17.6, 1.15, 0.0), (17.2, 2.2, 0.0), (15.2, 2.2, 0.0)], "charcoal", 0.012)


def skirt(m, side, x0, x1):
    """Lower hull: flares out below the waist and runs into the ground."""
    profile = [(side * (HALF_WIDTH + 0.02), SKIRT_TOP), (side * 3.55, 0.4), (side * 3.55, -0.25),
               (side * (HALF_WIDTH + 0.02), -0.25)]
    solid(m, [at_x(x0, profile), at_x(x1, profile)], "panel_grey", bevel=HULL_BEVEL)


def mirrored(sections):
    """The sections of a loft on the other side of the ship's centre line."""
    return [[(x, y, -z) for x, y, z in section] for section in sections]


def build(intact=False):
    """The crashed hull, or with intact=True the ship as it flew: see ship_flight.py."""
    rng = random.Random(4)
    m = Mesh()

    e = ENGINE_X

    # ---- sides
    side_plating(m, 1, rng, intact)
    side_plating(m, -1, rng, intact)
    skirt(m, 1, FRONT, DOOR_X[0] - 0.28)
    skirt(m, 1, DOOR_X[1] + 0.28, AFT)
    skirt(m, -1, FRONT, AFT)
    # a plate hanging by its top edge, under one of the gaps
    if not intact:
        hang = [(-3.9, 2.15), (-2.1, 2.15), (-2.1, 2.1), (-3.9, 2.1)]
        solid(m, [[(x, y, -SIDE) for x, y in hang],
                  [(x + 0.1, y - 1.0, -SIDE - 0.5 - 0.04 * i) for i, (x, y) in enumerate(hang)]], "hull_white")
        strike_wound(m)

    # ---- airlock doorway (door side, column 2..4 m, up to the first row of plating)
    for x in ((DOOR_X[0] - 0.28, DOOR_X[0]), (DOOR_X[1], DOOR_X[1] + 0.28)):
        gbox(m, x, (FLOOR_Y, 2.2), (HALF_WIDTH - 0.02, SIDE + 0.03), "dark_grey")
    gbox(m, (DOOR_X[0] - 0.28, DOOR_X[1] + 0.28), (2.17, 2.32), (HALF_WIDTH - 0.02, SIDE + 0.04), "warning")
    for x in ((DOOR_X[0] - 0.24, DOOR_X[0] - 0.04), (DOOR_X[1] + 0.04, DOOR_X[1] + 0.24)):   # hazard blocks
        for y in ((0.3, 0.6), (0.9, 1.2), (1.5, 1.8)):
            gbox(m, x, y, (SIDE, SIDE + 0.045), "warning")

    # ---- front wall around the cockpit window (window: y 1.3..2.3, z -1.75..1.75)
    front = (FRONT, NOSE_X + 0.02)
    gbox(m, front, (2.33, ROOF_Y), (-SIDE, SIDE), "hull_white")
    gbox(m, front, (1.2, 2.33), (1.78, SIDE), "hull_white")
    gbox(m, front, (1.2, 2.33), (-SIDE, -1.78), "hull_white")
    for z in (-1.78, 1.72):                                                     # window posts
        gbox(m, (FRONT - 0.04, FRONT), (1.2, 2.36), (z, z + 0.06), "dark_grey")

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
        at_x(NOSE_X - 0.02, [(-SIDE, -0.25), (SIDE, -0.25), (SIDE, 1.25), (-SIDE, 1.25)]),
        at_x(-8.4, nose[0]),
        at_x(-10.6, nose[1]),
    ], "hull_white", bevel=HULL_BEVEL)
    gbox(m, (-6.6, -6.02), (1.25, 1.31), (-1.9, 1.9), "dark_grey")              # sill under the window
    for z in (-2.5, 2.5):                                                       # thruster blocks
        gbox(m, (-7.3, -6.7), (0.95, 1.3), (z - 0.25, z + 0.25), "dark_grey")
        m.tube(P(-7.3, 1.12, z), P(-7.5, 1.12, z), 0.07, "charcoal", r2=0.1)

    # ---- roof fairing, from the brow over the window back over the engines
    full = [(-SIDE, ROOF_Y - 0.02), (SIDE, ROOF_Y - 0.02), (1.7, 3.95), (-1.7, 3.95)]
    solid(m, [
        at_x(-7.4, [(-2.7, 2.45), (2.7, 2.45), (1.5, 2.9), (-1.5, 2.9)]),
        at_x(FRONT, full),
        at_x(AFT, full),
        at_x(e + 7.4, [(-2.5, 3.0), (2.5, 3.0), (1.4, 3.4), (-1.4, 3.4)]),
    ], "hull_white", bevel=HULL_BEVEL)
    fin = [(e + 2.5, 3.9), (e + 5.8, 3.9), (e + 6.3, 5.3), (e + 5.3, 5.3)]
    solid(m, [at_z(-0.08, fin), at_z(0.08, fin)], "panel_grey", bevel=0.03)     # dorsal fin
    gbox(m, (6.6, 13.6), (3.93, 4.12), (-0.28, 0.28), "panel_grey")             # service spine over the aft rooms
    for x in (7.6, 10.1, 12.6):
        gbox(m, (x, x + 0.5), (4.12, 4.2), (-0.2, 0.2), "dark_grey")
    for z in (-3.4, 3.4):                                                       # aft thruster blocks, on the skirt
        gbox(m, (16.7, 17.3), (0.45, 0.8), (z - 0.22, z + 0.22), "dark_grey")
        m.tube(P(17.3, 0.62, z), P(17.5, 0.62, z), 0.07, "charcoal", r2=0.1)
    gbox(m, (-1.2, 0.2), (3.93, 4.1), (-0.6, 0.6), "panel_grey")                # roof hatch
    gbox(m, (1.0, 1.6), (3.93, 4.2), (0.7, 1.2), "dark_grey")                   # vent
    # aerial, bent in the crash
    m.tube(P(-3.0, 3.9, 0.9), P(-3.0 if intact else -3.5, 5.2, 0.9), 0.03, "metal_light")
    m.cyl(0.35, 0.12, P(-4.2, 4.0, -0.7), "dark_grey")                  # sensor dome base
    m.lathe(arc(0.25, 0.02, 0, 90, 5, height=0.16), "glass_dark", xf=T(*P(-4.2, 4.0, -0.7)))

    # ---- engine block
    gbox(m, (TAIL_X - 0.02, AFT), (FLOOR_Y, ROOF_Y), (-SIDE, SIDE), "panel_grey")
    gbox(m, (TAIL_X, e + 7.4), (0.1, 3.0), (-2.5, 2.5), "dark_grey")
    askew = (e + 8.7, 1.55, -1.25) if intact else (e + 8.55, 1.15, -1.65)       # the second bell is knocked askew
    for z, end in ((1.25, (e + 8.7, 1.55, 1.25)), (-1.25, askew)):
        m.tube(P(e + 7.4, 1.55, z), P(*end), 0.7, "charcoal", r2=0.95)
        m.tube(P(e + 7.0, 1.55, z), P(e + 7.4, 1.55, z), 0.5, "metal_light", r2=0.7)
    m.tube(P(e + 7.4, 2.6, 0.0), P(e + 8.1, 2.6, 0.0), 0.3, "charcoal", r2=0.42)
    for z in (-2.2, 2.2):                                                       # heat-stained strakes
        gbox(m, (e + 6.2, e + 7.6), (0.4, 2.6), (z - 0.06, z + 0.06), "charcoal")

    # ---- wings: high on the hull, so the door side one roofs over the airlock
    root = [(0.8, 2.45), (5.6, 2.45), (5.6, 2.75), (0.8, 2.75)]
    wing = [at_z(HALF_WIDTH + 0.02, root),
            at_z(5.6, [(2.2, 2.42), (5.7, 2.42), (5.7, 2.66), (2.2, 2.66)]),
            at_z(7.2, [(3.6, 2.05), (5.5, 2.05), (5.5, 2.18), (3.6, 2.18)])]
    solid(m, wing, "hull_white", bevel=HULL_BEVEL)
    if intact:
        # what the window, the doorway and the open belly would otherwise show through to
        gbox(m, (NOSE_X, TAIL_X), (FLOOR_Y - 0.04, ROOF_Y), (-HALF_WIDTH, HALF_WIDTH), "glass_dark")
        root_ob = m.obj("ShipFlight")
        torn = Mesh()
        solid(torn, mirrored(wing), "hull_white", bevel=HULL_BEVEL)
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
