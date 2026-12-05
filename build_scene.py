import bpy, json, os, math
from mathutils import Vector

FPS = 24
FRAMES = "/tmp/frames"
os.makedirs(FRAMES, exist_ok=True)

doc = json.load(open("shots.json"))
man = json.load(open("manifest.json"))
shots = doc["shots"]

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def mat(n, c):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    m.diffuse_color = (c[0], c[1], c[2], 1)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1)
    p.inputs["Roughness"].default_value = .9
    return m

C = {
    "road":  mat("road",  (.13, .13, .15)),
    "walk":  mat("walk",  (.60, .57, .53)),
    "grass": mat("grass", (.26, .44, .19)),
    "wallA": mat("wallA", (.84, .70, .54)),
    "wallB": mat("wallB", (.70, .78, .86)),
    "roof":  mat("roof",  (.40, .26, .24)),
    "wood":  mat("wood",  (.42, .28, .18)),
    "stone": mat("stone", (.55, .53, .50)),
    "skin":  mat("skin",  (.87, .70, .56)),
    "shirt": mat("shirt", (.16, .40, .72)),
    "pant":  mat("pant",  (.22, .25, .33)),
    "dark":  mat("dark",  (.05, .05, .06)),
    "clockf": mat("clockf", (.90, .88, .82)),
    "handm": mat("handm", (.10, .10, .12)),
}

def box(sz, loc, m, bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = sz
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev > 0:
        b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2
    o.data.materials.append(m)
    return o

# ---------- street ----------
box((9, 90, .2), (0, 0, -.1), C["road"], 0)
box((3.4, 90, .30), (-5.7, 0, -.05), C["walk"], 0)
box((3.4, 90, .30), (5.7, 0, -.05), C["walk"], 0)
box((26, 90, .22), (-20, 0, -.09), C["grass"], 0)
box((26, 90, .22), (20, 0, -.09), C["grass"], 0)

doors = []
for i, y in enumerate((13, 1)):
    for j, x in enumerate((-13, 13)):
        wm = C["wallA"] if (i + j) % 2 == 0 else C["wallB"]
        box((6, 5, 3.4), (x, y, 1.7), wm, .03)
        box((6.6, 5.6, .35), (x, y, 3.55), C["roof"], .02)
        box((5.2, 4.4, .40), (x, y, 3.95), C["roof"], .02)
        # window
        box((.9, .12, .9), (x + 1.5, y - 2.56, 2.1), C["wallB"], .02)
        # hinged door
        hx = x - 1.5; wy = y - 2.56
        e = bpy.data.objects.new("hinge", None)
        S.collection.objects.link(e)
        e.location = (hx, wy, 0)
        bpy.context.view_layer.update()
        d = box((1.0, .10, 2.0), (hx + .5, wy, 1.0), C["wood"], .02)
        d.parent = e
        d.matrix_parent_inverse = e.matrix_world.inverted()
        doors.append(e)

# ---------- clock tower ----------
box((3.4, 3.4, .6), (0, 30, .3), C["stone"], .04)
box((2.6, 2.6, 9.0), (0, 30, 5.1), C["stone"], .04)
box((3.0, 3.0, .5), (0, 30, 9.85), C["stone"], .03)
# clock face on the street side
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1.05, depth=.20,
                                    location=(0, 28.4, 8.4),
                                    rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(C["clockf"])
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
box((.10, .12, .78), (0, 28.25, 8.62), C["handm"], 0)   # hour hand
box((.09, .12, 1.00), (.30, 28.25, 8.40), C["handm"], 0)  # minute hand
# roof of tower
box((3.6, 3.6, .45), (0, 30, 10.3), C["roof"], .02)

# ---------- characters ----------
def character(x, y, shirt):
    box((.86, .42, .78), (x, y, 1.00), shirt, .02)
    box((.52, .52, .52), (x, y, 1.66), C["skin"], .02)
    box((.09, .06, .11), (x - .12, y - .26, 1.70), C["dark"], 0)
    box((.09, .06, .11), (x + .12, y - .26, 1.70), C["dark"], 0)
    box((.16, .04, .05), (x, y - .26, 1.56), C["dark"], 0)
    box((.22, .24, .80), (x - .48, y, 1.02), C["skin"], .02)
    box((.22, .24, .80), (x + .48, y, 1.02), C["skin"], .02)
    box((.28, .30, .82), (x - .22, y, .41), C["pant"], .02)
    box((.28, .30, .82), (x + .22, y, .41), C["pant"], .02)
    box((.30, .46, .16), (x - .22, y - .04, .08), C["dark"], .02)
    box((.30, .46, .16), (x + .22, y - .04, .08), C["dark"], .02)

HERO = (0.0, 12.0, 0.0)
character(HERO[0], HERO[1], C["shirt"])
character(1.6, 12.6, C["wallB"])

# ---------- light ----------
bpy.ops.object.light_add(type="SUN", location=(0, 0, 40))
L = bpy.context.object
L.data.energy = 3.2
L.rotation_euler = (math.radians(50), 0, math.radians(40))

w = bpy.data.worlds.new("W"); S.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (.46, .66, .88, 1)
bg.inputs[1].default_value = 1.0

# ---------- render ----------
cam_data = bpy.data.cameras.new("CAM")
cam = bpy.data.objects.new("CAM", cam_data)
S.collection.objects.link(cam)
S.camera = cam

S.render.engine = "BLENDER_WORKBENCH"
S.display.shading.light = "STUDIO"
S.display.shading.color_type = "MATERIAL"
S.display.shading.show_shadows = True
S.display.shading.show_cavity = True
S.display.shading.background_type = "WORLD"
S.render.resolution_x = 720
S.render.resolution_y = 1280
S.render.image_settings.file_format = "PNG"
S.render.image_settings.color_mode = "RGB"
S.view_settings.view_transform = "Standard"

def aim(loc, target):
    d = Vector(target) - Vector(loc)
    cam.location = Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def cam_for(t, shot):
    ty = shot["type"]
    hx, hy, hz = HERO
    side = shot.get("side", "centre")
    lat = -1.0 if side == "left" else (1.0 if side == "right" else 0.0)
    look = shot.get("aim", "hero")

    if ty == "establish":
        return ((hx - 9 + lat * 2, hy - 15 + 2 * t, 5.5), (hx, hy + 6, 3.4), 30)
    if ty == "town_breath":
        return ((hx - 12 + 3 * t, hy - 10, 7.0), (hx, hy + 8, 3.0), 35)
    if ty == "ground_insert":
        if look == "tower":
            return ((hx - 1.2, hy - 1.0, .18), (hx, hy + 16.0, .10), 28)
        return ((hx + 1.5, hy - 2.0, .18), (hx + .2, hy - .2, .12), 28)
    if ty == "face_hold":
        return ((hx + lat * 1.1, hy - 2.3, 1.62), (hx, hy, 1.60), 50)
    if ty == "tight_face":
        return ((hx + lat * .3, hy - 1.15, 1.70), (hx, hy, 1.64), 85)
    if ty == "loom":
        return ((hx + lat * .7, hy + 1.0, .42), (hx, hy + 16.0, 8.4), 24)
    if ty == "two_shot":
        return ((hx + lat * 1.4, hy - 3.6, 1.50), (hx + .7, hy, 1.35), 35)
    if ty == "ortho_top":
        return ((hx, hy - 1.0, 7.0), (hx, hy, 0), 35)
    if ty == "orbit":
        a = math.radians(-70 + 140 * t)
        r = 3.4
        return ((hx + r * math.sin(a), hy - r * math.cos(a), 1.55),
                (hx, hy + 2.5, 1.6), 35)
    if ty == "dutch":
        return ((hx + lat * 1.0, hy - 4.2, 1.50), (hx - 6, hy + 1.5, 1.6), 35)
    if ty == "beam_rig":
        return ((hx + lat * 2.2, hy - 5.0 + 2 * t, 2.6), (hx, hy + 4, 1.8), 24)
    travel = -1.0 + 2.0 * t
    return ((hx + .9 + lat * .7, hy - 3.4 + travel * .4, 1.45),
            (hx, hy + travel * .5, 1.38), 35)

total = 0
open_start = None
for shot in shots:
    n = int(shot["n"])
    nframes = max(1, int(round(float(shot["dur"]) * FPS)))
    cam_data.lens = float(shot.get("lens", 35))
    for f in range(nframes):
        t = f / max(1, nframes - 1)
        loc, tgt, ln = cam_for(t, shot)
        cam_data.lens = ln
        aim(loc, tgt)
        if shot["type"] == "dutch":
            cam.rotation_euler.rotate_axis("Z", math.radians(15))
        # doors swing open from shot 8 onward
        if n >= 8:
            if open_start is None:
                open_start = total
            prog = min(1.0, max(0.0, (total - open_start) / 18.0))
            for d in doors:
                d.rotation_euler[2] = math.radians(-95) * prog
        S.render.filepath = os.path.join(FRAMES, "%04d.png" % total)
        bpy.ops.render.render(write_still=True)
        total += 1
    print("shot", n, shot["type"], nframes, "frames")

print("TOTAL_FRAMES", total)
print("SECONDS", total / FPS)
