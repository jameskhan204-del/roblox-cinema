import bpy, json, os, math, sys
from mathutils import Vector

FPS = 24
FRAMES = "/tmp/frames"
os.makedirs(FRAMES, exist_ok=True)

shots_doc = json.load(open("shots.json"))
manifest = json.load(open("manifest.json"))
shots = shots_doc["shots"]
runtime = float(shots_doc["runtime"])

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (rgb[0], rgb[1], rgb[2], 1)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1)
    p.inputs["Roughness"].default_value = 0.9
    return m

C = {
    "road":  mat("road",  (.13, .13, .15)),
    "walk":  mat("walk",  (.55, .53, .50)),
    "grass": mat("grass", (.28, .46, .20)),
    "wallA": mat("wallA", (.82, .68, .52)),
    "wallB": mat("wallB", (.68, .76, .84)),
    "roof":  mat("roof",  (.38, .24, .22)),
    "wood":  mat("wood",  (.45, .31, .20)),
    "skin":  mat("skin",  (.86, .69, .55)),
    "shirt": mat("shirt", (.16, .40, .72)),
    "pant":  mat("pant",  (.22, .25, .33)),
    "dark":  mat("dark",  (.04, .04, .05)),
    "red":   mat("red",   (.78, .14, .14)),
    "sky":   mat("sky",   (.52, .70, .86)),
}

def box(sz, loc, m, bev=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = sz
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev > 0:
        b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2
    o.data.materials.append(m)
    return o

box((9, 80, .2), (0, 0, -.1), C["road"], 0)
box((3.4, 80, .28), (-5.7, 0, -.06), C["walk"], 0)
box((3.4, 80, .28), (5.7, 0, -.06), C["walk"], 0)
box((26, 80, .22), (-20, 0, -.09), C["grass"], 0)
box((26, 80, .22), (20, 0, -.09), C["grass"], 0)

for i, y in enumerate((9, -2)):
    for j, x in enumerate((-13, 13)):
        wm = C["wallA"] if (i + j) % 2 == 0 else C["wallB"]
        box((6, 5, 3.4), (x, y, 1.7), wm, .03)
        box((1.0, .12, 2.0), (x - 1.4, y - 2.56, 1.0), C["wood"], .02)
        box((.9, .12, .9), (x + 1.3, y - 2.56, 2.2), C["wallB"], .02)
        box((6.6, 5.6, .35), (x, y, 3.55), C["roof"], .02)
        box((5.4, 4.6, .35), (x, y, 3.95), C["roof"], .02)

bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -.21))
bpy.context.object.data.materials.append(C["sky"])
bpy.context.object.name = "ground_plane"

def build_character(name, x, y, shirt):
    parts = []
    parts.append(box((.86, .42, .78), (x, y, 1.00), shirt, .02))
    parts.append(box((.52, .52, .52), (x, y, 1.66), C["skin"], .02))
    parts.append(box((.09, .06, .11), (x - .12, y - .26, 1.70), C["dark"], 0))
    parts.append(box((.09, .06, .11), (x + .12, y - .26, 1.70), C["dark"], 0))
    parts.append(box((.16, .04, .05), (x, y - .26, 1.56), C["dark"], 0))
    parts.append(box((.22, .24, .80), (x - .48, y, 1.02), C["skin"], .02))
    parts.append(box((.22, .24, .80), (x + .48, y, 1.02), C["skin"], .02))
    parts.append(box((.28, .30, .82), (x - .22, y, .41), C["pant"], .02))
    parts.append(box((.28, .30, .82), (x + .22, y, .41), C["pant"], .02))
    parts.append(box((.30, .46, .16), (x - .22, y - .04, .08), C["dark"], .02))
    parts.append(box((.30, .46, .16), (x + .22, y - .04, .08), C["dark"], .02))
    return parts

hero = build_character("kid_a", 0.0, 4.0, C["shirt"])

prop = manifest.get("props", ["shoe"])[0]
box((.30, .46, .05), (1.1, 1.6, .025), C["dark"], .01)
box((.26, .38, .12), (1.1, 1.62, .10), C["red"], .02)

bpy.ops.object.light_add(type="SUN", location=(0, 0, 30))
L = bpy.context.object
L.data.energy = 3.0
L.rotation_euler = (math.radians(52), 0, math.radians(38))

w = bpy.data.worlds.new("W"); S.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (.52, .70, .86, 1)
bg.inputs[1].default_value = .35

cam_data = bpy.data.cameras.new("CAM")
cam = bpy.data.objects.new("CAM", cam_data)
S.collection.objects.link(cam)
S.camera = cam

S.render.engine = "BLENDER_WORKBENCH"
S.display.shading.light = "STUDIO"
S.display.shading.color_type = "MATERIAL"
S.display.shading.show_shadows = True
S.display.shading.show_cavity = True
S.render.resolution_x = 720
S.render.resolution_y = 1280
S.render.image_settings.file_format = "PNG"
S.render.image_settings.color_mode = "RGB"
S.view_settings.view_transform = "Standard"

def look_at(loc, target):
    d = Vector(target) - Vector(loc)
    cam.location = Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def shot_camera(t, shot, hero_pos):
    ty = shot["type"]
    hx, hy, hz = hero_pos
    side = shot.get("side", "centre")
    lateral = -1.0 if side == "left" else (1.0 if side == "right" else 0.0)

    if ty in ("establish", "town_breath"):
        d = 24.0 - 6.0 * t
        return ((hx - 8.0 + lateral * 3, hy - d, 9.0 - 2.0 * t),
                (hx, hy + 2, 1.6), 30)
    if ty == "ground_insert":
        return ((hx + 1.1 + lateral * .4, hy - 1.5, .18),
                (hx + 1.1, hy - 0.3, .12), 28)
    if ty == "face_hold":
        return ((hx + lateral * 1.0, hy - 2.3, 1.62),
                (hx, hy, 1.60), 50)
    if ty == "tight_face":
        return ((hx + lateral * .3, hy - 1.15, 1.68),
                (hx, hy, 1.64), 85)
    if ty == "loom":
        return ((hx + lateral * .6, hy - 2.6, .40),
                (hx, hy, 1.90), 24)
    if ty == "two_shot":
        return ((hx + lateral * 1.2, hy - 3.4, 1.50),
                (hx, hy, 1.30), 35)
    if ty == "ortho_top":
        return ((hx + 1.1, hy - 0.4, 6.0),
                (hx + 1.1, hy - 0.2, 0), 35)
    if ty == "orbit":
        a = math.radians(-60 + 120 * t)
        r = 3.2
        return ((hx + r * math.sin(a), hy - r * math.cos(a), 1.55),
                (hx, hy, 1.35), 35)
    if ty == "dutch":
        return ((hx + lateral * .8, hy - 3.0, 1.55),
                (hx, hy, 1.40), 35)
    if ty == "beam_rig":
        return ((hx + lateral * 2.0, hy - 5.0 + 2.0 * t, 2.4),
                (hx, hy, 1.60), 24)
    travel = -1.2 + 2.4 * t
    return ((hx + .8 + lateral * .6, hy - 3.2 + travel * .3, 1.45),
            (hx, hy + travel * .4, 1.35), 35)

total = 0
for shot in shots:
    n = int(shot["n"])
    dur = float(shot["dur"])
    nframes = max(1, int(round(dur * FPS)))
    lens = float(shot.get("lens", 35))
    cam_data.lens = lens
    for f in range(nframes):
        t = f / max(1, nframes - 1)
        loc, tgt, ln = shot_camera(t, shot, (0.0, 4.0, 0.0))
        cam_data.lens = ln
        look_at(loc, tgt)
        if shot["type"] == "dutch":
            cam.rotation_euler.rotate_axis("Z", math.radians(15))
        S.render.filepath = os.path.join(FRAMES, "%04d.png" % total)
        bpy.ops.render.render(write_still=True)
        total += 1
    print("shot", n, shot["type"], nframes, "frames")

print("TOTAL_FRAMES", total)
print("RUNTIME_TARGET", runtime, "ACTUAL", total / FPS)
