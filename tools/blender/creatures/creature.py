"""The thing seen at night ("the shape" in docs/STORY.md): a too-tall, narrow, long-armed figure, facing -Y.

    blender --background --python tools/blender/creatures/creature.py

Unlike the props, the creature faces -Y in Blender, so it faces +Z (Godot's model front) after the
glTF export. It reuses the mesh builder, palette, export and preview render from common.py, but does
not call common.run(): that would rewrite manifest.json and the generated README, which belong to the
prop pipeline. This script writes its own outputs and replaces only the "## creatures" section of
assets/previews/README.md.

Outputs: assets/source/creatures/creature.blend, assets/models/creatures/creature.glb and three
previews in assets/previews/creatures/ (creature.png, creature_night.png, creature_silhouette.png).
"""
import math
import os
import re
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common  # noqa: E402
from common import Mesh, R, T  # noqa: E402

NAME = "creature"
CATEGORY = "creatures"

# The creature's one colour, added to the shared palette at run time (common.py itself is not edited).
common.PALETTE["creature_hide"] = ("#202328", 0.0)    # dark matte, no emission: a black cut-out at a distance

HIDE = "creature_hide"

BASED_ON = (
    "\"the shape\" in docs/STORY.md, an invented form and not a copy of any film or game creature: an "
    "upright biped that passes for a person at a glance and is wrong on a second look. 2.7 m tall (one and "
    "a half times the player), narrow, legs 58% of its height, arms hanging past the knees and not quite "
    "the same length, a small head sunk between raised shoulders with no neck, no face, standing on points. "
    "Biology borrowed from: tripod fish (a blind animal that stands motionless on stilts), sea spiders (a "
    "trunk too small for its organs, so the limbs carry them), cave animals (no eyes or pigment, elongated "
    "appendages), stick insects (catalepsy: holding a rigid pose for hours), the equine stay apparatus "
    "(standing on locked joints at no effort) and tardigrade tuns (a sealed, featureless body)"
)
NOTES = (
    "Faces -Y in Blender, so +Z in Godot (`Vector3.MODEL_FRONT`); use `look_at(target, Vector3.UP, true)`. "
    "Static pose, no armature, one material (`mat_creature_hide`), no emission. `creature_night.png` is the "
    "view from 40 m at eye height 1.6 m with a 75 degree vertical field of view; `creature_silhouette.png` "
    "is the front outline."
)
REFERENCES = [
    "https://en.wikipedia.org/wiki/Bathypterois_grallator",
    "https://oceanexplorer.noaa.gov/multimedia/okeanos-explorations-ex2107-gallery-media-dive08-tripod-fish/",
    "https://oceanexplorer.noaa.gov/facts/sea-spiders.html",
    "https://ucmp.berkeley.edu/arthropoda/pycnogonida.html",
    "https://en.wikipedia.org/wiki/Troglomorphism",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC5182419/",
    "https://en.wikipedia.org/wiki/Phasmatodea",
    "https://desertmuseum.org/books/nhsd_walkingstick.php",
    "https://cob.silverchair.com/jeb/article/204/22/3815/32900/The-femur-tibia-control-system-in-a-proscopiid",
    "https://en.wikivet.net/Stay_Apparatus_-_Horse_Anatomy",
    "https://en.wikipedia.org/wiki/Gerenuk",
    "https://www.nationalgeographic.com/science/article/tardigrades-become-first-animals-to-survive-vacuum-of-space",
    "https://www.amnh.org/explore/news-blogs/tartigrades",
]

# ---------------------------------------------------------------- shape (metres; front is -Y)

LIMB_SEGS = 12
BODY_SEGS = 16
TILT = 4.0                     # degrees: everything above the waist leans a little to its left (+X)
WAIST = (0.0, 0.0, 1.78)

# Leg joints for the right side (+X), mirrored for the left: (x, y, z). The legs are 58% of the height.
LEG = [(0.12, 0.02, 1.60), (0.10, -0.09, 0.90), (0.12, 0.09, 0.42), (0.14, -0.01, 0.0)]   # hip, knee, hock, tip
# (start radius, end radius) per segment: each one starts thicker than the last ended.
LEG_R = [(0.105, 0.068), (0.080, 0.052), (0.062, 0.040)]
# Trunk below the waist, bottom to top: (y, z, half width, half depth).
PELVIS = [(0.02, 1.46, 0.15, 0.10), (0.02, 1.62, 0.21, 0.13), (0.00, 1.78, 0.14, 0.10)]
# Trunk above the waist (tilted): (x, y, z, half width, half depth). It ends in raised shoulders.
CHEST = [
    (0.0, 0.00, 1.72, 0.13, 0.09),     # starts inside the pelvis so the tilt opens no gap
    (0.0, -0.06, 2.20, 0.25, 0.16),
    (0.0, -0.10, 2.46, 0.31, 0.17),
    (0.0, -0.11, 2.57, 0.27, 0.13),    # shoulder line, nearly as high as the head
]
# The head: small, no neck, sunk between the shoulders and pushed forward.
HEAD = [(0.0, -0.15, 2.40, 0.10, 0.11), (0.0, -0.17, 2.56, 0.115, 0.125), (0.0, -0.16, 2.66, 0.09, 0.10),
        (0.0, -0.14, 2.70, 0.04, 0.05)]
SHOULDER = (0.34, -0.10, 2.50)         # right side, before the tilt
# Arms hang straight down from the shoulders: (dx, y, z) for elbow, wrist and tip, with dx measured from the
# shoulder. Both end below the knee (0.90); the one on the low side is longer.
ARM_LOW = [(0.03, -0.02, 1.52), (0.02, -0.10, 0.80), (0.00, -0.12, 0.42)]
ARM_HIGH = [(0.03, -0.02, 1.58), (0.02, -0.10, 0.92), (0.00, -0.12, 0.60)]
ARM_R = [(0.080, 0.055), (0.062, 0.042), (0.048, 0.016)]


def ring(x, y, z, hw, hd, n=BODY_SEGS):
    return [(x + hw * math.cos(2 * math.pi * k / n), y + hd * math.sin(2 * math.pi * k / n), z) for k in range(n)]


def loft(m, rings, mat, xf=None):
    """Skin a stack of same-sized rings and cap both ends."""
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    faces = []
    for i in range(len(rings) - 1):
        a, b = i * n, (i + 1) * n
        faces += [(a + k, a + (k + 1) % n, b + (k + 1) % n, b + k) for k in range(n)]
    faces.append(tuple(range(n)))
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    m.add(verts, faces, mat, xf)


def limb(m, points, radii):
    for p1, p2, (r1, r2) in zip(points, points[1:], radii):
        m.tube(p1, p2, r1, HIDE, segs=LIMB_SEGS, r2=r2, bevel=0.0)
    for p, (r, _) in zip(points, radii):
        m.sphere(r, p, HIDE, segs=LIMB_SEGS)                # a rounded joint, as thick as the limb below it


def build():
    tilt = T(*WAIST) @ R("Y", TILT) @ T(*(-c for c in WAIST))

    m = Mesh()
    loft(m, [ring(0, y, z, hw, hd) for y, z, hw, hd in PELVIS], HIDE)
    loft(m, [ring(x, y, z, hw, hd) for x, y, z, hw, hd in CHEST], HIDE, tilt)
    loft(m, [ring(x, y, z, hw, hd) for x, y, z, hw, hd in HEAD], HIDE, tilt)
    for side in (1, -1):
        limb(m, [Vector((side * x, y, z)) for x, y, z in LEG], LEG_R)
        shoulder = tilt @ Vector((side * SHOULDER[0], SHOULDER[1], SHOULDER[2]))
        hang = ARM_LOW if side == 1 else ARM_HIGH
        limb(m, [shoulder] + [Vector((shoulder.x + side * dx, y, z)) for dx, y, z in hang], ARM_R)
    for v in m.verts:
        v.z = max(v.z, 0.0)    # the slanted end caps of the leg tips
    return m.obj("Creature")


# ---------------------------------------------------------------- extra previews

def _clear_all_but(objs):
    for ob in list(bpy.context.scene.objects):
        if ob not in objs:
            bpy.data.objects.remove(ob, do_unlink=True)


def _flat_material(name, colour, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = colour
    bsdf.inputs["Roughness"].default_value = 1.0
    if emission:
        bsdf.inputs["Emission Color"].default_value = colour
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def _world(colour):
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = colour
    bg.inputs["Strength"].default_value = 1.0
    bpy.context.scene.world = world


def _camera(location, look_dir):
    data = bpy.data.cameras.new("Camera")
    cam = bpy.data.objects.new("Camera", data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.location = location
    cam.rotation_euler = (-Vector(look_dir)).to_track_quat("Z", "Y").to_euler()
    return cam


NIGHT_DISTANCE = 40.0
NIGHT_EYE = 1.6
NIGHT_FOV = 75.0   # vertical, Godot's default camera


def render_night(root, path, crop_path=None):
    """What the player sees: 40 m away, eye height, wide lens, black sky, one faint low side light."""
    scene = bpy.context.scene
    _clear_all_but(common._family(root))
    _world((0, 0, 0, 1))

    ground = Mesh()
    ground.box((600, 600, 0.02), (0, 0, -0.01), "panel_grey")
    ground_ob = ground.obj("NightGround")
    ground_ob.data.materials.clear()
    ground_ob.data.materials.append(_flat_material("night_ground", (0.13, 0.13, 0.135, 1)))

    # low, from the creature's left and a little in front of it
    common._sun("NightKey", 2.0, (0.8, -0.55, 0.25), True)

    cam = _camera((0, -NIGHT_DISTANCE, NIGHT_EYE), (0, 1, 0))
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(NIGHT_FOV)
    cam.data.clip_start, cam.data.clip_end = 0.1, 1000

    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

    if crop_path:   # the same pixels, cropped round the creature, for judging the read
        scene.render.use_border = scene.render.use_crop_to_border = True
        scene.render.border_min_x, scene.render.border_max_x = 0.44, 0.56
        scene.render.border_min_y, scene.render.border_max_y = 0.42, 0.57
        scene.render.filepath = crop_path
        bpy.ops.render.render(write_still=True)
        scene.render.use_border = scene.render.use_crop_to_border = False


def render_silhouette(root, path):
    """Front outline: black on light grey, orthographic, no lighting."""
    scene = bpy.context.scene
    family = common._family(root)
    _clear_all_but(family)
    _world((0.8, 0.8, 0.78, 1))
    black = _flat_material("silhouette_black", (0, 0, 0, 1))
    black.node_tree.nodes.clear()
    out = black.node_tree.nodes.new("ShaderNodeOutputMaterial")
    emit = black.node_tree.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (0, 0, 0, 1)
    black.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    bpy.context.view_layer.material_override = black

    pts = common._world_points(family)
    top = max(p.z for p in pts)
    cam = _camera((0, -20, top / 2), (0, 1, 0))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = top * 1.15
    scene.render.resolution_x, scene.render.resolution_y = 768, 1024
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.context.view_layer.material_override = None


# ---------------------------------------------------------------- README section

def update_readme(info):
    """Replace (or append) the '## creatures' section; every other line is left as it is."""
    path = os.path.join(common.REPO, "assets", "previews", "README.md")
    w, d, h = info["dimensions"]
    lines = [
        "## " + CATEGORY,
        "",
        "Built by `tools/blender/creatures/creature.py` on its own (not part of `build_all.py` or the manifest).",
        "",
        "### " + NAME,
        "",
        "![{0}]({1}/{0}.png)".format(NAME, CATEGORY),
        "",
        "![{0} at night from 40 m]({1}/{0}_night.png)".format(NAME, CATEGORY),
        "",
        "![{0} silhouette]({1}/{0}_silhouette.png)".format(NAME, CATEGORY),
        "",
        "- Model: `assets/models/{0}/{1}.glb` (source `assets/source/{0}/{1}.blend`, script `tools/blender/{0}/{1}.py`)".format(CATEGORY, NAME),
        "- Dimensions: {:.2f} x {:.2f} x {:.2f} m".format(w, d, h),
        "- Triangles: {}".format(info["triangles"]),
        "- Based on: " + BASED_ON,
        "- Notes: " + NOTES,
        "- References:",
    ]
    lines += ["  - <{}>".format(u) for u in REFERENCES]
    section = "\n".join(lines) + "\n"

    with open(path) as f:
        text = f.read()
    pattern = re.compile(r"^## " + CATEGORY + r"\n.*?(?=^## |\Z)", re.S | re.M)
    if pattern.search(text):
        text = pattern.sub(lambda _: section + "\n", text).rstrip("\n") + "\n"
    else:
        text = text.rstrip("\n") + "\n\n" + section
    with open(path, "w") as f:
        f.write(text)


# ---------------------------------------------------------------- pipeline

def main():
    paths = {}
    for kind in ("source", "models", "previews"):
        folder = os.path.join(common.REPO, "assets", kind, CATEGORY)
        os.makedirs(folder, exist_ok=True)
        paths[kind] = os.path.join(folder, NAME)

    common._reset_scene()
    root = build()
    info = common.stats(root)
    bpy.ops.wm.save_as_mainfile(filepath=paths["source"] + ".blend", compress=True)
    common._export_glb(root, paths["models"] + ".glb")

    # The shared preview camera looks at the +Y side; the creature's front is -Y, so swing it round.
    azimuth = common.CAMERA_AZIMUTH
    common.CAMERA_AZIMUTH = 180.0 - azimuth
    try:
        common.render_preview(root, paths["previews"] + ".png", "human")
    finally:
        common.CAMERA_AZIMUTH = azimuth

    render_night(root, paths["previews"] + "_night.png", os.environ.get("CREATURE_NIGHT_CROP"))
    render_silhouette(root, paths["previews"] + "_silhouette.png")
    if not os.environ.get("CREATURE_SKIP_README"):
        update_readme(info)
    print("ASSET {}/{}: {} tris, {} m, min_z {}".format(CATEGORY, NAME, info["triangles"], info["dimensions"], info["min_z"]))


if __name__ == "__main__":
    main()
