import bpy, os, math
O="out"; os.makedirs(O,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def m(n,c,r=.85):
    x=bpy.data.materials.new(n); x.use_nodes=True
    p=x.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(c[0],c[1],c[2],1)
    p.inputs["Roughness"].default_value=r
    return x
def bx(sz,loc,mat,bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.scale=sz
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    d=o.modifiers.new("b","BEVEL"); d.width=bev; d.segments=2
    o.data.materials.append(mat); return o
road=m("road",(.19,.19,.21),.95)
wallA=m("wallA",(.86,.74,.60))
wallB=m("wallB",(.74,.80,.86))
roof=m("roof",(.42,.29,.26))
skin=m("skin",(.93,.78,.64))
shirt=m("shirt",(.20,.45,.75))
pant=m("pant",(.25,.28,.36))
dark=m("dark",(.05,.05,.06),.6)
red=m("red",(.75,.16,.16),.7)
bx((8,60,.2),(0,0,-.1),road,0)
for i,x in enumerate((-8,8)):
    for j,y in enumerate((6,-4)):
        bx((5,4,3.2),(x,y,1.6),wallA if (i+j)%2==0 else wallB)
        bx((5.6,4.6,.3),(x,y,3.35),roof)
bx((.5,.28,.62),(0,2,1.1),shirt)
bx((.36,.34,.34),(0,2,1.58),skin)
bx((.06,.05,.08),(-.08,1.82,1.62),dark,0)
bx((.06,.05,.08),(.08,1.82,1.62),dark,0)
bx((.14,.16,.6),(-.34,2,1.1),skin)
bx((.14,.16,.6),(.34,2,1.1),skin)
bx((.16,.18,.76),(-.14,2,.4),pant)
bx((.16,.18,.76),(.14,2,.4),pant)
bx((.18,.28,.1),(-.14,1.96,.05),red)
bx((.18,.28,.1),(.14,1.96,.05),red)
bx((.22,.34,.12),(.6,-.8,.06),red,.02)
bpy.ops.object.light_add(type="SUN",location=(0,0,20))
L=bpy.context.object; L.data.energy=3
L.rotation_euler=(math.radians(45),0,math.radians(35))
w=bpy.data.worlds.new("W"); S.world=w; w.use_nodes=True
g=w.node_tree.nodes["Background"]
g.inputs[0].default_value=(.53,.79,.92,1)
g.inputs[1].default_value=.9
a=bpy.data.objects.new("A",None); S.collection.objects.link(a)
c=bpy.data.objects.new("C",bpy.data.cameras.new("C"))
S.collection.objects.link(c); S.camera=c
t=c.constraints.new("TRACK_TO"); t.target=a
t.track_axis="TRACK_NEGATIVE_Z"; t.up_axis="UP_Y"
S.render.engine="CYCLES"; S.cycles.device="CPU"
S.cycles.samples=24; S.cycles.use_denoising=True
S.render.resolution_x=720; S.render.resolution_y=1280
S.render.image_settings.file_format="PNG"
S.view_settings.view_transform="Standard"
for n,cl,al,ln in (("1",(-14,-18,11),(0,0,1.2),35),
                   ("2",(0,-2.8,1.6),(0,2,1.5),35),
                   ("3",(.5,-2,.16),(.6,-.8,.1),28)):
    c.location=cl; a.location=al; c.data.lens=ln
    S.render.filepath=os.path.join(O,n+".png")
    bpy.ops.render.render(write_still=True)
    print("ok",n)
