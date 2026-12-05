import bpy, json, os, math
from mathutils import Vector

FPS = 24
FRAMES = "/tmp/frames"
os.makedirs(FRAMES, exist_ok=True)

doc = json.load(open("shots.json"))
shots = doc["shots"]

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

# ---------------- materials ----------------
def mat(n, c, rough=.9):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    m.diffuse_color = (c[0], c[1], c[2], 1)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1)
    p.inputs["Roughness"].default_value = rough
    return m

M = {
    "road":   mat("road",   (.16, .16, .18)),
    "line":   mat("line",   (.80, .78, .72)),
    "walk":   mat("walk",   (.62, .60, .56)),
    "grass":  mat("grass",  (.30, .48, .22)),
    "wallA":  mat("wallA",  (.86, .72, .56)),
    "wallB":  mat("wallB",  (.72, .80, .88)),
    "wallC":  mat("wallC",  (.88, .84, .76)),
    "roof":   mat("roof",   (.44, .28, .26)),
    "wood":   mat("wood",   (.44, .28, .18)),
    "stone":  mat("stone",  (.62, .60, .57)),
    "skin":   mat("skin",   (.88, .72, .58)),
    "shirt":  mat("shirt",  (.16, .42, .74)),
    "shirt2": mat("shirt2", (.74, .30, .30)),
    "pant":   mat("pant",   (.22, .25, .33)),
    "dark":   mat("dark",   (.06, .06, .07)),
    "white":  mat("white",  (.94, .93, .90)),
    "accent": mat("accent", (.85, .35, .12)),
    "leaf":   mat("leaf",   (.22, .42, .20)),
    "trunk":  mat("trunk",  (.32, .22, .14)),
}

def box(sz, loc, m, bev=.02, name=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = sz
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev > 0:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bev; b.segments = 2
    o.data.materials.append(m)
    if name:
        o.name = name
    return o

def cyl(r, d, loc, m, rot=(math.radians(90), 0, 0), v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d,
                                        location=loc, rotation=rot)
    o = bpy.context.object
    o.data.materials.append(m)
    return o

def empty(loc, name="e"):
    e = bpy.data.objects.new(name, None)
    S.collection.objects.link(e)
    e.location = loc
    return e

# ---------------- street ----------------
ROAD_W = 8.0
FAR = 60.0
box((ROAD_W, FAR * 2, .2), (0, 0, -.1), M["road"], 0)
for x in (-5.9, 5.9):
    box((3.6, FAR * 2, .30), (x, 0, -.05), M["walk"], 0)
    box((.25, FAR * 2, .36), (x - 1.7 if x > 0 else x + 1.7, 0, -.02), M["stone"], 0)
for x in (-24, 24):
    box((30, FAR * 2, .22), (x, 0, -.09), M["grass"], 0)
for y in range(-int(FAR), int(FAR), 8):
    box((.22, 3.6, .21), (0, y, -.04), M["line"], 0)

# ---------------- houses ----------------
doors = []
FACADE_X = 9.0
row_y = range(-52, 48, 9)
wall_cycle = [M["wallA"], M["wallB"], M["wallC"]]
for side in (-1, 1):
    for i, y in enumerate(row_y):
        wm = wall_cycle[(i + (0 if side < 0 else 1)) % 3]
        h = 3.6 if i % 2 == 0 else 4.4
        cx = side * (FACADE_X + 3.0)
        box((6.0, 7.4, h), (cx, y, h / 2), wm, .03)
        box((6.6, 8.0, .38), (cx, y, h + .19), M["roof"], .02)
        box((5.2, 6.6, .44), (cx, y, h + .60), M["roof"], .02)
        fx = side * (FACADE_X + 0.02)
        # door, hinged toward the street
        dz = 1.0
        e = empty((fx, y - .85, 0), "hinge")
        bpy.context.view_layer.update()
        d = box((.12, 1.0, 2.0), (fx, y - .35, 1.0), M["wood"], .02)
        d.parent = e
        d.matrix_parent_inverse = e.matrix_world.inverted()
        doors.append(e)
        # window
        box((.10, 1.1, 1.0), (fx, y + 2.1, 2.2), M["white"], .02)
        box((.12, .95, .88), (fx, y + 2.1, 2.2), M["wallB"], .01)
        # shop sign on some fronts
        if i % 3 == 1:
            box((.14, 2.0, .52), (fx, y - .2, 2.95), M["accent"], .02)

# ---------------- clock tower ----------------
TOW = (0.0, 40.0)
box((5.2, 5.2, .7), (TOW[0], TOW[1], .35), M["stone"], .04)
box((3.6, 3.6, 13.0), (TOW[0], TOW[1], 7.2), M["stone"], .04)
box((4.4, 4.4, .55), (TOW[0], TOW[1], 13.9), M["stone"], .03)
# clock face toward the street
face_y = TOW[1] - 1.90
cyl(1.35, .22, (TOW[0], face_y, 11.4), M["white"])
box((.12, .14, 1.05), (TOW[0], face_y - .14, 11.75), M["dark"], 0)   # hour
box((.11, .14, 1.30), (TOW[0] + .42, face_y - .14, 11.10), M["dark"], 0)  # minute
box((4.8, 4.8, .45), (TOW[0], TOW[1], 14.5), M["roof"], .02)
box((3.4, 3.4, .55), (TOW[0], TOW[1], 14.95), M["roof"], .02)

# ---------------- props ----------------
def bench(x, y):
    box((.55, 1.9, .12), (x, y, .48), M["wood"], .02)
    box((.55, 1.9, .55), (x - .22, y, .78), M["wood"], .02)
    for dy in (-.75, .75):
        box((.5, .12, .48), (x, y + dy, .24), M["dark"], .01)

def tree(x, y):
    box((.34, .34, 2.6), (x, y, 1.3), M["trunk"], .02)
    box((2.0, 2.0, 1.7), (x, y, 3.2), M["leaf"], .05)
    box((1.4, 1.4, 1.2), (x, y, 3.9), M["leaf"], .05)

def lamp(x, y):
    box((.14, .14, 4.2), (x, y, 2.1), M["dark"], .01)
    box((.55, .55, .22), (x, y, 4.3), M["white"], .02)

bench(-7.2, 4.0); bench(-7.2, 22.0); bench(7.2, 12.0)
for ty in (-30, -14, 2, 18, 34):
    tree(-15.0, ty); tree(15.0, ty + 4)
for ly in (-20, 0, 20, 38):
    lamp(-7.0, ly); lamp(7.0, ly + 10)

# red prop on the pavement
box((.34, .52, .05), (7.0, 8.2, .027), M["dark"], .01)
box((.28, .42, .10), (7.0, 8.2, .10), M["accent"], .02)

# ---------------- characters ----------------
def character(x, y, shirt, face_dir=-1.0, name="kid"):
    parts = {}
    torso = box((.86, .44, .80), (x, y, 1.02), shirt, .03, name + "_torso")
    box((.52, .52, .52), (x, y, 1.68), M["skin"], .03)
    box((.10, .07, .12), (x - .13, y + face_dir * .27, 1.72), M["dark"], 0)
    box((.10, .07, .12), (x + .13, y + face_dir * .27, 1.72), M["dark"], 0)
    box((.17, .05, .05), (x, y + face_dir * .27, 1.56), M["dark"], 0)

    arms = []
    for s in (-1, 1):
        piv = empty((x + s * .50, y, 1.38), name + "_shoulder")
        bpy.context.view_layer.update()
        a = box((.24, .26, .80), (x + s * .50, y, .98), M["skin"], .03)
        a.parent = piv
        a.matrix_parent_inverse = piv.matrix_world.inverted()
        arms.append(piv)

    legs = []
    for s in (-1, 1):
        piv = empty((x + s * .21, y, .84), name + "_hip")
        bpy.context.view_layer.update()
        l = box((.30, .32, .84), (x + s * .21, y, .42), M["pant"], .03)
        l.parent = piv
        l.matrix_parent_inverse = piv.matrix_world.inverted()
        legs.append(piv)
        box((.32, .48, .16), (x + s * .21, y - .05, .08), M["dark"], .02)

    return {"arms": arms, "legs": legs}

HERO = (1.0, 10.0)
kid = character(HERO[0], HERO[1], M["shirt"], -1.0, "kid")
mate = character(-1.8, 11.4, M["shirt2"], 1.0, "mate")

# ---------------- light ----------------
bpy.ops.object.light_add(type="SUN", location=(0, 0, 50))
L = bpy.context.object
L.data.energy = 3.4
L.data.angle = math.radians(5)
L.rotation_euler = (math.radians(52), 0, math.radians(38))

bpy.ops.object.light_add(type="SUN", location=(0, 0, 50))
F = bpy.context.object
F.data.energy = 1.1
F.rotation_euler = (math.radians(115), 0, math.radians(-140))

# ---------------- camera ----------------
cd = bpy.data.cameras.new("CAM")
cd.sensor_fit = "HORIZONTAL"      # lens numbers now mean what they say
cd.sensor_width = 36.0
cam = bpy.data.objects.new("CAM", cd)
S.collection.objects.link(cam)
S.camera = cam

# ---------------- world ----------------
w = bpy.data.worlds.new("W")
S.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (.46, .68, .90, 1)
bg.inputs[1].default_value = 0.55
w.color = (.46, .68, .90)

# ---------------- render ----------------
# CYCLES on CPU: needs no GPU, no EGL, no display. Workbench does.
S.render.engine = "CYCLES"
S.cycles.device = "CPU"
S.cycles.samples = 12
S.cycles.use_denoising = True
S.cycles.max_bounces = 3
S.cycles.diffuse_bounces = 2
S.cycles.glossy_bounces = 1
S.cycles.transmission_bounces = 1
S.render.film_transparent = False
S.render.resolution_x = 720
S.render.resolution_y = 1280
S.render.image_settings.file_format = "PNG"
S.render.image_settings.color_mode = "RGB"
S.view_settings.view_transform = "Standard"

def aim(pos, target, roll=0.0):
    p = Vector(pos); t = Vector(target)
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    if roll:
        cam.rotation_euler.rotate_axis("Z", math.radians(roll))

def polar(target, dist, height, deg_from_front):
    """position at distance/height, angled around the target."""
    a = math.radians(deg_from_front)
    return (target[0] + dist * math.sin(a),
            target[1] - dist * math.cos(a),
            height)

def rig(t, ty, n):
    """camera for shot type. t = 0..1 across the shot."""
    hx, hy = HERO
    torso = Vector((hx, hy, 1.25))
    head = Vector((hx, hy, 1.66))
    shoe = Vector((7.0, 8.2, .12))
    tower_look = Vector((0.0, TOW[1] - 3.0, 10.5))
    swing = math.sin(t * math.pi) * 6.0
    side = 1 if n % 2 == 0 else -1

    if ty == "establish":
        aim((hx - 3.5, hy - 26, 7.2), (0, 16, 4.2), 0)
        return 30
    if ty == "town_breath":
        aim((hx - 8.0, hy - 14, 9.0), (0, 22, 4.0), 0)
        return 26
    if ty == "ground_insert":
        if n >= 10:
            aim((hx + .55, hy - .85, .55), (hx + .2, hy + .6, 1.15), 0)
            return 50
        aim((shoe.x - 1.15, shoe.y - 1.0, .30), (shoe.x, shoe.y, .12), 0)
        return 45
    if ty == "face_hold":
        aim(polar((head.x, head.y, 1.60), 2.1, 1.58, side * 16),
            (head.x, head.y, 1.58), 0)
        return 70
    if ty == "tight_face":
        aim(polar((head.x, head.y, 1.66), 1.15, 1.64, side * 10),
            (head.x, head.y, 1.64), 0)
        return 85
    if ty == "loom":
        aim((hx + side * 1.6, hy - 3.0, .55), (tower_look.x, tower_look.y, 12.5), 0)
        return 20
    if ty == "two_shot":
        mid = ((hx - 1.8) / 2.0, (hy + 11.4) / 2.0, 1.35)
        aim((mid[0] + 4.2, mid[1] - 3.6, 1.55), mid, 0)
        return 40
    if ty == "ortho_top":
        cam.location = (hx, hy - .6, 9.0)
        cam.rotation_euler = (0, 0, 0)
        return 40
    if ty == "orbit":
        aim(polar(torso, 4.0, 1.55, -70 + 140 * t), (torso.x, torso.y, 1.40), 0)
        return 40
    if ty == "dutch":
        aim((hx + 3.4, hy - 4.0, 1.60), (hx - 4.0, hy + 8.0, 2.2), 14)
        return 40
    if ty == "beam_rig":
        aim((hx - 2.4, hy - 6.0 + 2.0 * t, 2.8), (hx, hy + 6, 1.8), 0)
        return 28
    # follow
    aim((hx + side * 1.05, hy - 3.5 - swing * .03, 1.42),
        (hx, hy + .2, 1.30), 0)
    return 52

def animate(t, n, kind="walk"):
    """rigid FK: walk cycle or idle."""
    phase = math.sin(t * math.pi * 2.0)
    amp = 26.0 if kind == "walk" else 3.0
    for i, hip in enumerate(kid["legs"]):
        hip.rotation_euler = (math.radians(amp * phase * (1 if i == 0 else -1)), 0, 0)
    for i, sh in enumerate(kid["arms"]):
        sh.rotation_euler = (math.radians(-amp * .8 * phase * (1 if i == 0 else -1)), 0, 0)
    for i, hip in enumerate(mate["legs"]):
        hip.rotation_euler = (math.radians(amp * .5 * phase * (1 if i == 0 else -1)), 0, 0)

total = 0
door_start = None
for shot in shots:
    n = int(shot["n"])
    nframes = max(1, int(round(float(shot["dur"]) * FPS)))
    for f in range(nframes):
        t = f / max(1, nframes - 1)
        cd.lens = rig(t, shot["type"], n)
        animate(t, n, "walk" if shot["type"] in
                ("follow", "two_shot", "orbit", "dutch") else "idle")
        if n >= 8:
            if door_start is None:
                door_start = total
            prog = min(1.0, max(0.0, (total - door_start) / 20.0))
            for d in doors:
                d.rotation_euler = (0, 0, math.radians(-100) * prog)
        S.render.filepath = os.path.join(FRAMES, "%04d.png" % total)
        bpy.ops.render.render(write_still=True)
        total += 1
    print("shot", n, shot["type"], nframes, "frames")

print("TOTAL_FRAMES", total)
print("SECONDS", round(total / FPS, 2))
