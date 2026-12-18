"""Shared helpers for the No Air asset scripts: palette, mesh building, export, preview render.

Every asset script under tools/blender/<category>/<asset>.py defines META and build(), then calls
run(__file__, build, META). Conventions: metres, +Y is the asset's front, +Z up, origin at the centre
of the base, flat shading, flat-colour materials.

    blender --background --python tools/blender/<category>/<asset>.py
    blender --background --python tools/blender/build_all.py
"""
import json
import math
import os

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

BLENDER_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(BLENDER_DIR))
MANIFEST = os.path.join(BLENDER_DIR, "manifest.json")
CATEGORIES = ["ship_interior", "equipment", "surface", "story"]

# ---------------------------------------------------------------- palette

# key: (sRGB hex, emission strength)
PALETTE = {
    "hull_white": ("#C4C1B6", 0.0),   # worn off-white panels, suit fabric
    "panel_grey": ("#8A8D8E", 0.0),   # mid grey secondary panels
    "dark_grey": ("#4C5054", 0.0),    # frames, structure
    "charcoal": ("#22252A", 0.0),     # dark accent: rubber, recesses
    "accent_dark": ("#303C49", 0.0),  # dark blue-grey: upholstery, bezels
    "metal_light": ("#A4A9AD", 0.0),  # bare metal
    "warning": ("#D2622A", 0.0),      # the one warning colour (orange)
    "glass_dark": ("#11171D", 0.0),   # screens, visors, portholes
    "regolith": ("#737378", 0.0),     # the ground: matches the terrain material in scenes/main.tscn
    "rust": ("#6B4532", 0.0),         # leaked coolant, corrosion streaks
    "stain": ("#33201D", 0.0),        # dried dark marks: smears, pooled residue
    "ice": ("#B9D3DE", 0.0),          # dirty comet ice
    "crew_teal": ("#2F7C7A", 0.0),    # the surveyor's suit markings
    "crew_ochre": ("#C79A2B", 0.0),   # the engineer's suit markings
    "visor_gold": ("#8C6A2A", 0.0),   # a sun visor pulled down over a helmet
    "suit_tan": ("#A89C84", 0.0),     # soiled or older suit fabric, overgarments
    "emit_red": ("#E3291D", 1.6),
    "emit_green": ("#3BD468", 1.0),
    "emit_amber": ("#FFAA3C", 1.2),
    "emit_ice": ("#CFEFFF", 1.8),     # sunlit ice venting: the bright faces of the comet
}


def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _hex_to_linear(h):
    h = h.lstrip("#")
    return tuple(_srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4)) + (1.0,)


def material(key):
    name = "mat_" + key
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    hex_colour, emission = PALETTE[key]
    colour = _hex_to_linear(hex_colour)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True  # as in Godot, so inside-out faces show up in the preview
    mat.diffuse_color = colour
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = colour
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Metallic"].default_value = 0.0
    if emission > 0.0:
        bsdf.inputs["Emission Color"].default_value = colour
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


# ---------------------------------------------------------------- transforms

def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def R(axis, degrees):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def octagon(width, height, chamfer):
    """Chamfered rectangle profile centred on the origin, counter-clockwise."""
    w, h, c = width / 2, height / 2, chamfer
    return [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]


# ---------------------------------------------------------------- mesh builder

_ORIGINS = {}


class Mesh:
    """Collects flat-shaded primitives, each with a palette key, then becomes one object."""

    def __init__(self):
        self.verts = []
        self.faces = []
        self.mats = []

    def add(self, verts, faces, mats, xf=None):
        base = len(self.verts)
        for v in verts:
            v = Vector(v)
            self.verts.append(xf @ v if xf else v)
        for i, f in enumerate(faces):
            self.faces.append([base + j for j in f])
            self.mats.append(mats if isinstance(mats, str) else mats[i])

    def box(self, size, center, mat, rot=None, xf=None):
        """Axis-aligned box; rot is XYZ Euler degrees about its centre; xf is applied last."""
        sx, sy, sz = (s / 2 for s in size)
        verts = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        m = T(*center)
        if rot:
            m = m @ R("Z", rot[2]) @ R("Y", rot[1]) @ R("X", rot[0])
        self.add(verts, faces, mat, xf @ m if xf else m)

    def tube(self, p1, p2, r, mat, segs=8, r2=None, xf=None):
        """Capped cylinder or cone frustum from p1 to p2."""
        p1, p2 = Vector(p1), Vector(p2)
        r2 = r if r2 is None else r2
        d = (p2 - p1).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.99 else Vector((1, 0, 0))
        u = d.cross(up).normalized()
        v = d.cross(u)
        verts = []
        for p, rad in ((p1, r), (p2, r2)):
            for k in range(segs):
                a = 2 * math.pi * (k + 0.5) / segs
                verts.append(p + rad * (math.cos(a) * u + math.sin(a) * v))
        faces = [(k, (k + 1) % segs, segs + (k + 1) % segs, segs + k) for k in range(segs)]
        faces.append(tuple(range(segs)))
        faces.append(tuple(range(segs, 2 * segs)))
        self.add(verts, faces, mat, xf)

    def cyl(self, r, depth, center, mat, axis="Z", segs=8, r2=None, xf=None):
        """Cylinder centred on `center` along a main axis."""
        h = Vector({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis]) * (depth / 2)
        c = Vector(center)
        self.tube(c - h, c + h, r, mat, segs, r2, xf)

    def prism(self, profile, depth, mat, plane="XZ", taper=1.0, xf=None):
        """Extrude a 2D profile. plane XZ extrudes along Y, XY along Z, YZ along X; centred on the
        extrusion axis. taper scales the far cap about the profile origin."""
        n = len(profile)
        place = {
            "XZ": lambda a, b, e: (a, e, b),
            "XY": lambda a, b, e: (a, b, e),
            "YZ": lambda a, b, e: (e, a, b),
        }[plane]
        verts = [place(a, b, -depth / 2) for a, b in profile]
        verts += [place(a * taper, b * taper, depth / 2) for a, b in profile]
        faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        faces.append(tuple(range(n)))
        faces.append(tuple(range(n, 2 * n)))
        self.add(verts, faces, mat, xf)

    def lathe(self, profile, mat, segs=12, xf=None):
        """Revolve (radius, z) points about Z. Radius 0 makes a pole; open ends are capped; a profile that
        returns to its first point makes a ring. mat is one
        key or one per profile segment. A flat facet faces +Y."""
        step = 2 * math.pi / segs
        phase = math.pi / 2 - step / 2
        closed = tuple(profile[0]) == tuple(profile[-1])
        rows, verts = [], []
        for r, z in profile:
            if r < 1e-6:
                rows.append([len(verts)])
                verts.append((0, 0, z))
            else:
                rows.append(list(range(len(verts), len(verts) + segs)))
                verts += [(r * math.cos(phase + k * step), r * math.sin(phase + k * step), z) for k in range(segs)]
        faces, mats = [], []
        for i in range(len(rows) - 1):
            a, b = rows[i], rows[i + 1]
            m = mat if isinstance(mat, str) else mat[i]
            for k in range(segs):
                k2 = (k + 1) % segs
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(a) == 1:
                    faces.append((a[0], b[k2], b[k]))
                elif len(b) == 1:
                    faces.append((a[k], a[k2], b[0]))
                else:
                    faces.append((a[k], a[k2], b[k2], b[k]))
                mats.append(m)
        for row, m in ((rows[0], mat if isinstance(mat, str) else mat[0]),
                       (rows[-1], mat if isinstance(mat, str) else mat[-1])):
            if len(row) > 1 and not closed:
                faces.append(tuple(row))
                mats.append(m)
        self.add(verts, faces, mats, xf)

    def obj(self, name, parent=None, origin=(0.0, 0.0, 0.0)):
        """Create the object. origin is the pivot in asset space; rotation and scale stay identity."""
        origin = Vector(origin)
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v - origin) for v in self.verts], [], self.faces)
        keys = list(dict.fromkeys(self.mats))
        for k in keys:
            me.materials.append(material(k))
        for poly, k in zip(me.polygons, self.mats):
            poly.material_index = keys.index(k)
            poly.use_smooth = False
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.validate()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        if parent:
            ob.parent = parent
            ob.location = origin - _ORIGINS[parent.name]
        else:
            ob.location = origin
        _ORIGINS[ob.name] = origin
        return ob


# ---------------------------------------------------------------- pipeline

def _family(root):
    return [root] + list(root.children_recursive)


def _world_points(objects):
    bpy.context.view_layer.update()
    return [ob.matrix_world @ v.co for ob in objects for v in ob.data.vertices]


def stats(root):
    objs = _family(root)
    tris = 0
    for ob in objs:
        ob.data.calc_loop_triangles()
        tris += len(ob.data.loop_triangles)
    pts = _world_points(objs)
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return {
        "triangles": tris,
        "dimensions": [round(hi[i] - lo[i], 2) for i in range(3)],
        "min_z": round(lo.z, 3),
        "parts": [ob.name for ob in objs[1:]],
    }


def _reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _ORIGINS.clear()
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def _export_glb(root, path):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in _family(root):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_texcoords=False, export_normals=True, export_materials="EXPORT",
        export_animations=False, export_cameras=False, export_extras=False,
    )


CAMERA_AZIMUTH = 38.0    # degrees from +Y (the asset's front) towards +X
CAMERA_ELEVATION = 24.0
FRAME_FILL = 0.84         # share of the frame the asset and its scale reference fill


def _sun(name, energy, direction, shadow):
    data = bpy.data.lights.new(name, "SUN")
    data.energy = energy
    data.angle = math.radians(4)
    data.use_shadow = shadow
    ob = bpy.data.objects.new(name, data)
    ob.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()  # light travels along -Z
    bpy.context.scene.collection.objects.link(ob)


def render_preview(root, path, scale=None, lift=0.0, wall=False):
    """The one render setup used for every asset. scale: 'human' (1.8 m block), 'cube' (10 cm cube)
    or None. lift/wall are for wall-mounted assets: raise the asset and put a wall panel behind it."""
    scene = bpy.context.scene
    root.location.z += lift
    objs = _family(root)
    pts = _world_points(objs)
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])

    extras = []
    grey = bpy.data.materials.new("preview_scale")
    grey.use_nodes = True
    grey.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.2, 0.2, 0.21, 1)
    grey.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0

    def extra(name, size, center):
        m = Mesh()
        m.box(size, center, "panel_grey")
        ob = m.obj(name)
        ob.data.materials.clear()
        ob.data.materials.append(grey)
        extras.append(ob)

    if scale == "human":
        extra("ScaleHuman", (0.5, 0.3, 1.8), (lo.x - 0.6, (lo.y + hi.y) / 2, 0.9))
    elif scale == "cube":
        extra("ScaleCube", (0.1, 0.1, 0.1), (lo.x - 0.12, hi.y - 0.05, 0.05))
    if wall:
        w, h = (hi.x - lo.x) * 2.2, (hi.z - lo.z) + 2 * lo.z
        extra("PreviewWall", (w, 0.03, h), ((lo.x + hi.x) / 2, lo.y - 0.015, h / 2))

    floor = Mesh()
    floor.box((120, 120, 0.02), (0, 0, -0.01), "charcoal")
    floor_ob = floor.obj("PreviewFloor")
    floor_mat = bpy.data.materials.new("preview_floor")
    floor_mat.use_nodes = True
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.028, 0.028, 0.03, 1)
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
    floor_ob.data.materials.clear()
    floor_ob.data.materials.append(floor_mat)

    world = bpy.data.worlds.new("PreviewWorld")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.05, 0.055, 1)
    bg.inputs["Strength"].default_value = 1.0
    scene.world = world

    az, el = math.radians(CAMERA_AZIMUTH), math.radians(CAMERA_ELEVATION)
    to_cam = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    # key from the camera's right and above, fill from the left
    _sun("KeyLight", 3.2, (math.sin(az + 0.9) * 0.8, math.cos(az + 0.9) * 0.8, 0.85), True)
    _sun("FillLight", 1.1, (math.sin(az - 1.1), math.cos(az - 1.1), 0.35), False)

    cam_data = bpy.data.cameras.new("PreviewCamera")
    cam_data.lens = 50
    cam = bpy.data.objects.new("PreviewCamera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.rotation_euler = to_cam.to_track_quat("Z", "Y").to_euler()

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 960
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"

    # frame everything: centre the projected bounds and fill FRAME_FILL of the tighter axis
    frame_pts = _world_points(objs + extras)
    centre = sum(frame_pts, Vector()) / len(frame_pts)
    radius = max((p - centre).length for p in frame_pts)
    cam.location = centre + to_cam * radius * 4
    for _ in range(12):
        bpy.context.view_layer.update()
        ndc = [world_to_camera_view(scene, cam, p) for p in frame_pts]
        xs, ys, depth = [p.x for p in ndc], [p.y for p in ndc], sum(p.z for p in ndc) / len(ndc)
        right, up = cam.matrix_world.col[0].xyz, cam.matrix_world.col[1].xyz
        width = cam_data.sensor_width / cam_data.lens * depth
        height = width * scene.render.resolution_y / scene.render.resolution_x
        cam.location += right * ((min(xs) + max(xs)) / 2 - 0.5) * width
        cam.location += up * ((min(ys) + max(ys)) / 2 - 0.5) * height
        fill = max(max(xs) - min(xs), max(ys) - min(ys))
        cam.location += to_cam * depth * (fill / FRAME_FILL - 1)
    far = (cam.location - centre).length
    cam_data.clip_start, cam_data.clip_end = max(0.005, far / 200), far * 20 + 500

    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def _load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST) as f:
            return json.load(f)
    return {}


def write_readme(manifest=None):
    manifest = _load_manifest() if manifest is None else manifest
    lines = [
        "# Asset previews",
        "",
        "Generated by `tools/blender/` (see `tools/blender/common.py`); do not edit by hand.",
        "Rebuild everything with `blender --background --python tools/blender/build_all.py`.",
        "",
        "Dimensions are width (X) x depth (Y) x height (Z) in metres. The grey block in a preview is a",
        "1.8 m human-height reference; the small grey cube is 10 cm.",
        "",
    ]
    for cat in CATEGORIES:
        entries = sorted((v for v in manifest.values() if v["category"] == cat), key=lambda v: v["order"])
        if not entries:
            continue
        lines += ["## " + cat, ""]
        for e in entries:
            w, d, h = e["dimensions"]
            lines += [
                "### " + e["name"],
                "",
                "![{0}]({1}/{0}.png)".format(e["name"], cat),
                "",
                "- Model: `assets/models/{0}/{1}.glb` (source `assets/source/{0}/{1}.blend`, script `tools/blender/{0}/{1}.py`)".format(cat, e["name"]),
                "- Dimensions: {:.2f} x {:.2f} x {:.2f} m".format(w, d, h),
                "- Triangles: {}".format(e["triangles"]),
                "- Based on: " + e["based_on"],
            ]
            if e["parts"]:
                lines.append("- Separate child objects: " + ", ".join("`{}`".format(p) for p in e["parts"]))
            if e.get("notes"):
                lines.append("- Notes: " + e["notes"])
            lines.append("- References:")
            lines += ["  - <{}>".format(u) for u in e["references"]]
            lines.append("")
    path = os.path.join(REPO, "assets", "previews", "README.md")
    # keep "## <section>" blocks this pipeline does not own (other scripts add their own)
    if os.path.exists(path):
        with open(path) as f:
            blocks = f.read().split("\n## ")[1:]
        for block in blocks:
            if block.split("\n", 1)[0].strip() not in CATEGORIES:
                lines += ("## " + block.rstrip("\n")).split("\n") + [""]
    with open(path, "w") as f:
        f.write("\n".join(lines))


def run(script_path, build, meta):
    """Build one asset: .blend, .glb, preview PNG, manifest entry, README."""
    name = os.path.splitext(os.path.basename(script_path))[0]
    category = os.path.basename(os.path.dirname(os.path.abspath(script_path)))
    paths = {}
    for kind, ext in (("source", "blend"), ("models", "glb"), ("previews", "png")):
        folder = os.path.join(REPO, "assets", kind, category)
        os.makedirs(folder, exist_ok=True)
        paths[kind] = os.path.join(folder, name + "." + ext)

    _reset_scene()
    root = build()
    info = stats(root)
    bpy.ops.wm.save_as_mainfile(filepath=paths["source"], compress=True)
    _export_glb(root, paths["models"])
    render_preview(root, paths["previews"], meta.get("scale"), meta.get("lift", 0.0), meta.get("wall", False))

    manifest = _load_manifest()
    manifest[category + "/" + name] = {
        "category": category,
        "name": name,
        "order": meta.get("order", 99),
        "dimensions": info["dimensions"],
        "triangles": info["triangles"],
        "parts": info["parts"],
        "based_on": meta["based_on"],
        "references": meta["references"],
        "notes": meta.get("notes", ""),
    }
    with open(MANIFEST, "w") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    write_readme(manifest)
    print("ASSET {}/{}: {} tris, {} m, min_z {}".format(category, name, info["triangles"], info["dimensions"], info["min_z"]))
    return info
