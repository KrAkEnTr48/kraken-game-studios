"""Build original, rigid-part low-poly GLBs in an isolated Blender process."""
import argparse
import json
import math
from math import cos, sin, tau, radians
import os
from pathlib import Path
import re
import shutil
import struct
import sys
import tempfile

import bpy
import bmesh
from mathutils import Vector, Euler


def material(name, rgb, metal=0.12, rough=0.48):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    node = m.node_tree.nodes.get("Principled BSDF")
    color = tuple((int(rgb[k:k+2],16)/255)**2.2 for k in (0,2,4)) + (1,)
    node.inputs["Base Color"].default_value = m.diffuse_color = color
    node.inputs["Metallic"].default_value = metal
    node.inputs["Roughness"].default_value = rough
    return m


class Part:
    """Batch disconnected solids by moving part and material. Units in metres."""
    def __init__(self, name, pivot=(0,0,0)):
        self.name, self.pivot = name, Vector(pivot)
        self.verts, self.faces, self.colors = [], [], []

    def loft(self, rings, color, close=False):
        n, start = len(rings[0]), len(self.verts)
        for ring in rings:
            self.verts.extend(Vector(p)-self.pivot for p in ring)
        for j in range(len(rings) if close else len(rings)-1):
            a, b = start+j*n, start+((j+1)%len(rings))*n
            for i in range(n):
                k = (i+1)%n
                self.faces.append((a+i,a+k,b+k,b+i))
        if not close:
            last = start+n*(len(rings)-1)
            self.faces.extend([tuple(reversed(range(start,start+n))), tuple(range(last,last+n))])
        self.colors.extend([color]*(len(self.faces)-len(self.colors)))

    def box(self, center, dims, col, bevel=0, rot=(0,0,0), taper=1):
        x,y,z = [d/2 for d in dims]
        mat = Euler(rot).to_matrix()
        def ring(h, scale):
            u,v = x*scale,y*scale
            c = min(u*.75,v*.75,bevel)
            xy = [(u-c,v),(-u+c,v),(-u,v-c),(-u,-v+c),(-u+c,-v),
                  (u-c,-v),(u,-v+c),(u,v-c)] if c else [(u,v),(-u,v),(-u,-v),(u,-v)]
            return [Vector(center)+mat@Vector((i,j,h)) for i,j in xy]
        self.loft([ring(-z,1),ring(z,taper)],col)

    def rod(self, a, b, r, col, sides=8, r2=None):
        q = (Vector(b)-Vector(a)).to_track_quat("Z","Y")
        def ring(p, radius):
            return [Vector(p)+q@Vector((radius*cos(tau*i/sides),radius*sin(tau*i/sides),0))
                    for i in range(sides)]
        self.loft([ring(a,r),ring(b,r if r2 is None else r2)],col)

    def torus(self, pos, radius, tube, col, rot=(0,0,0), n=20):
        mat = Euler(rot).to_matrix()
        def point(u,v):
            r = radius+tube*cos(v)
            return Vector(pos)+mat@Vector((r*cos(u),r*sin(u),tube*sin(v)))
        self.loft([[point(tau*i/n, tau*j/6) for j in range(6)] for i in range(n)],col,True)

    def build(self, root, mats, scale):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata([p*scale for p in self.verts],[],self.faces)
        for key in mats:
            mesh.materials.append(mats[key])
        for face,key in zip(mesh.polygons,self.colors):
            face.material_index = list(mats).index(key)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if any(f.calc_area()<=1e-12 for f in bm.faces) or any(not e.is_manifold for e in bm.edges):
            raise ValueError("Degenerate geometry in "+self.name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent, obj.location = root, self.pivot*scale
        return obj


def boat():
    p = Part("PatrolHull")
    # Cross sections from stern to stem. Origin at the waterline.
    stations = [(-3.2,1.07,0),(-2.5,1.22,0),(.92,1.22,0),
                (2.12,1.01,.12),(3.06,.54,.32),(3.68,.065,.52)]
    def layer(z0,z1,a,b,color):
        p.loft([[(-w*a,y,z0+lift),(w*a,y,z0+lift),(w*b,y,z1+lift),(-w*b,y,z1+lift)]
                for y,w,lift in stations],color)
    layer(-.49,-.12,.18,.78,"rubber")
    layer(-.12,.05,.78,.86,"alloy")
    layer(.05,.48,.86,1,"orange")
    layer(.48,.56,1,1,"ivory")
    layer(.56,.69,1.045,1.045,"rubber")
    layer(.69,.77,1,.98,"deck")
    p.box((0,-.77,.81),(1.84,2.78,.14),"alloy",.18)
    p.box((0,-.47,1.12),(1.76,2.24,.63),"ivory",.19,taper=.95)
    p.box((0,-.47,1.47),(1.72,2.18,.13),"rubber",.2)
    p.box((0,-.47,1.85),(1.67,2.11,.70),"glass",.16,taper=.81)
    p.box((0,-.47,2.22),(1.78,2.21,.15),"ivory",.20)
    p.box((0,-.47,2.31),(1.55,1.96,.08),"orange",.14)
    p.rod((0,.61,1.51),(0,.385,2.21),.035,"rubber")
    for s in (-1,1):
        for end in (-1,1):
            p.rod((s*.798,-.47+end,1.51),(s*.65,-.47+end*.81,2.20),.055,"ivory")
        p.rod((s*.84,-.35,1.5),(s*.68,-.35,2.19),.035,"rubber")
        p.box((s*.55,.644,1.2),(.32,.06,.12),"glass",.032)
        p.box((s*.55,.686,1.2),(.25,.03,.075),"light")
        p.box((s*.77,.31,2.31),(.122,.31,.11),"red" if s<0 else "light",.035)
        p.torus((s*.897,-1.12,1.19),.23,.062,"orange",(0,tau/4,0))
        for z in (.96,1.42):
            p.box((s*.897,-1.12,z),(.132,.105,.125),"ivory",.015)
        # Bow railing follows the rising sheer.
        last = None
        for x,y,z in [(1.075,.87,.77),(.88,2.09,.89),(.47,3,1.08),(0,3.5,1.245)]:
            tip = (s*x,y,z+.36)
            if x or s==1:
                p.rod((s*x,y,z-.03),tip,.023,"alloy")
            if last:
                p.rod(last,tip,.027,"ivory")
            last = tip
        for y in (-2.58,-1.84,-1.10,-.36,.38):
            p.rod((s*1.075,y,.26),(s*1.27,y,.708),.078,"rubber")
        for y in (-2.61,-1.78):
            p.rod((s*1.02,y,.74),(s*1.02,y,1.105),.027,"alloy")
        p.rod((s*1.02,-2.61,1.105),(s*1.02,-1.78,1.105),.03,"ivory")
        p.box((s*.54,-3.21,.41),(.4,.59,1.04),"rubber",.10)
        p.box((s*.54,-3.21,.94),(.405,.59,.13),"orange",.1)
        p.box((s*.54,-3.21,1.02),(.35,.49,.06),"alloy",.09)
    p.box((0,1.34,.819),(.94,.84,.14),"rubber",.14,rot=(.10,0,0))
    p.box((0,1.34,.895),(.80,.73,.055),"alloy",.12,rot=(.10,0,0))
    for y in (1.14,1.28,1.42,1.56):
        p.box((0,y,.92+(y-1.34)*.1),(.58,.035,.032),"rubber")
    p.rod((0,2.5,.9),(0,2.5,1.18),.11,"alloy")
    p.rod((-.22,2.5,1.18),(.22,2.5,1.18),.056,"rubber")
    p.rod((.56,-1.20,2.33),(.56,-1.43,3.29),.031,"rubber",r2=.012)
    p.rod((.56,-1.43,3.26),(.56,-1.45,3.34),.026,"red")
    p.rod((0,-.34,2.34),(0,-.34,2.59),.24,"rubber",12,.18)
    p.rod((0,-.34,2.59),(0,-.34,2.71),.17,"light",12)
    radar = Part("Radar",(0,-.34,2.77))
    radar.box((0,-.34,2.77),(1.05,.25,.155),"ivory",.062)
    radar.box((0,-.207,2.77),(.70,.03,.069),"glass")
    return p, [(radar,1)], "RadarSweep"


def crate():
    p = Part("SupplyCase")
    p.box((0,0,.067),(1.2,.83,.134),"rubber",.075)
    p.box((0,0,.125),(1.16,.79,.075),"alloy",.055)
    for s in (-1,1):
        p.box((0,s*.365,.37),(1.14,.08,.50),"deck",.037)
        p.box((s*.538,0,.37),(.08,.69,.50),"deck",.03)
        p.box((s*.58,0,.38),(.04,.47,.20),"rubber",.015)
        p.rod((s*.608,-.16,.42),(s*.608,.16,.42),.029,"alloy")
        p.box((0,s*.41,.39),(.63,.033,.345),"orange",.02)
        p.box((0,s*.431,.39),(.33,.018,.17),"rubber")
        p.box((0,s*.445,.39),(.19,.011,.05),"light")
        for t in (-1,1):
            p.box((s*.5,t*.333,.319),(.18,.179,.606),"alloy",.048)
            p.box((s*.383,t*.40,.38),(.089,.07,.475),"rubber",.019)
        p.box((s*.377,-.433,.55),(.125,.074,.115),"ivory",.02)
        p.rod((s*.248,.392,.624),(s*.469,.392,.624),.046,"alloy")
    for i in range(-2,3):
        p.box((i*.185,0,.325),(.156,.48,.37),"rubber",.04)
        p.box((i*.185,0,.523),(.136,.456,.059),"light",.032)
        p.box((i*.185,0,.556),(.112,.24,.02),"alloy",.02)
    lid = Part("Hinge",(0,.393,.624))
    lid.box((0,0,.677),(1.19,.83,.105),"rubber",.066)
    lid.box((0,0,.744),(1.165,.811,.088),"orange",.06)
    for s in (-1,1):
        lid.box((s*.4,0,.759),(.143,.821,.13),"alloy",.03)
        lid.box((s*.4,0,.83),(.06,.74,.021),"rubber")
    for angle in (0,tau/4):
        lid.box((0,0,.794 if angle else .798),(.34,.10,.018),"ivory",.008,(0,0,angle))
    return p, [(lid,0)], "OpenLid"


def drone():
    p = Part("RepairDrone")
    p.box((0,0,.016),(.59,.84,.236),"ivory",.14,taper=.85)
    p.box((0,0,.114),(.508,.689,.11),"orange",.09,taper=.85)
    p.box((0,.37,.012),(.413,.135,.186),"rubber",.05)
    p.rod((0,.42,.022),(0,.46,.022),.086,"alloy",12)
    p.rod((0,.46,.022),(0,.48,.022),.061,"light",12)
    for i in range(5):
        p.box((0,-.235+.049*i,.17),(.286,.023,.017),"rubber")
    rotors = []
    for s in (-1,1):
        p.rod((s*.20,-.305,-.274),(s*.20,.28,-.274),.024,"rubber")
        for t in (-1,1):
            p.rod((s*.14,t*.168,-.05),(s*.20,t*.168,-.274),.018,"alloy")
            x,y = s*.492,t*.443
            p.rod((s*.12,t*.14,-.077),(x,y,.029),.059,"rubber")
            p.torus((x,y,.129),.268,.028,"deck")
            for angle in (0,tau/3,2*tau/3):
                tip=(x+.268*cos(angle),y+.268*sin(angle))
                p.rod((x,y,.034),(*tip,.052),.012,"deck")
                p.rod((*tip,.052),(*tip,.115),.012,"deck")
            p.rod((x,y,-.022),(x,y,.12),.071,"alloy")
            p.rod((x,y,.119),(x,y,.169),.048,"light" if t>0 else "red")
            blade = Part("Rotor%02d"%(1+len(rotors)),(x,y,.129))
            for i in range(3):
                a=tau*i/3
                for d,length,col in [(.115,.164,"ivory"),(.212,.03,"orange")]:
                    blade.box((x+d*cos(a),y+d*sin(a),.129),(length,.049,.012),
                              col,.009,(s*t*.18,0,a))
            rotors.append((blade,s*t))
    return p, rotors, "Hover"


def animate(obj, sign, clip):
    if clip == "OpenLid":
        keys = [(1,0),(5,-3),(12,-52),(20,-108),(24,-102),(31,-102)]
        axis = 0
    else:
        turns = 5 if clip == "Hover" else 1
        keys = [(i+1,sign*i*12*turns) for i in range(31)]
        axis = 2
    for frame, angle in keys:
        obj.rotation_euler[axis] = radians(angle)
        obj.keyframe_insert("rotation_euler",frame=frame)
    obj.animation_data.action.name = clip+"_"+obj.name
    if axis==2:
        for curve in obj.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"


def extents():
    bpy.context.scene.frame_set(1)
    meshes = [o for o in bpy.context.scene.objects if o.type=="MESH"]
    points = [o.matrix_world @ Vector(p) for o in meshes for p in o.bound_box]
    bounds = [max(a)-min(a) for a in zip(*points)]
    tris = sum(len(o.data.loop_triangles) for o in meshes)
    return len(meshes), tris, bounds


def generate(a, target):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.frame_start,scene.frame_end,scene.render.fps = 1,31,30
    mats = dict(ivory=material("Porcelain","E7F3EE"),
                orange=material("Accent",a.accent),
                glass=material("PolarGlass","155773",.38,.17),
                deck=material("Enamel","2C5060"),
                alloy=material("Alloy","8299A4",.54,.33),
                rubber=material("Graphite","172635",.02,.65),
                light=material("Cyan","59FFDB"),red=material("Port","FF454A"))
    root = bpy.data.objects.new(a.kind.title(),None)
    bpy.context.collection.objects.link(root)
    body,movers,clip = {"boat":boat,"crate":crate,"drone":drone}[a.kind]()
    body.build(root,mats,a.scale)
    for part,sign in movers:
        animate(part.build(root,mats,a.scale),sign,clip)
    count,tris,dimensions=extents()
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(target.with_suffix(".blend")),check_existing=False,copy=True)
    bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",
          export_animation_mode="ACTIVE_ACTIONS",export_nla_strips_merged_animation_name=clip,
          export_force_sampling=True,export_animations=True,export_yup=True)
    with target.open("rb") as f:
        magic,version,length,size,tag = struct.unpack("<4sIII4s",f.read(20))
        data=json.loads(f.read(size))
    if (magic,version,length,tag)!=(b"glTF",2,target.stat().st_size,b"JSON"):
        raise ValueError("Bad GLB data")
    names=[item["name"] for item in data.get("animations",[])]
    if names!=[clip]:
        raise ValueError(f"Expected {clip}, found {names}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(target))
    n,t,dims=extents()
    if (n,t)!=(count,tris) or any(abs(x-y)>1e-4*a.scale for x,y in zip(dimensions,dims)):
        raise ValueError(f"Round-trip geometry mismatch {count,tris,dimensions} vs {n,t,dims}")
    for mover,_ in movers:
        obj=bpy.data.objects[mover.name]
        if (obj.location-mover.pivot*a.scale).length>1e-5*a.scale:
            raise ValueError("Incorrect pivot "+obj.name)
        bpy.context.scene.frame_set(1)
        first=obj.matrix_world.to_quaternion()
        bpy.context.scene.frame_set(15)
        if abs(first.dot(obj.matrix_world.to_quaternion()))>.999:
            raise ValueError("Stationary animated part "+obj.name)
    return dict(asset=a.kind,clip=clip,meshes=n,triangles=t,xyz_metres=[round(v,5) for v in dims],
                materials=len(data["materials"]),reimport=True)


def main():
    if not (bpy.app.background and bpy.app.factory_startup and not bpy.data.filepath):
        raise RuntimeError("Use a dedicated background Blender process with --factory-startup, no file open")
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kind",choices=["boat","crate","drone"])
    cli.add_argument("target",type=Path)
    cli.add_argument("--scale",type=float,default=1.0)
    cli.add_argument("--accent",default="FF8629")
    cli.add_argument("--blend",action="store_true")
    a=cli.parse_args(sys.argv[sys.argv.index("--")+1:])
    if not .01<=a.scale<=100 or not re.fullmatch("[a-fA-F0-9]{6}",a.accent):
        cli.error("Use a scale of 0.01 to 100 and six hex digits for the accent")
    dest=a.target.absolute()
    if dest.suffix!=".glb":
        cli.error("Use a .glb target")
    outputs=[dest,dest.with_suffix(".blend")] if a.blend else [dest]
    for path in outputs:
        if os.path.lexists(path):
            cli.error("Refusing to overwrite "+str(path))
    dest.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        candidate=Path(tmp)/"model.glb"
        result=generate(a,candidate)
        for path in outputs:
            with candidate.with_suffix(path.suffix).open("rb") as src, path.open("xb") as dst:
                shutil.copyfileobj(src,dst)
    print("STUDIO_MODEL",json.dumps(dict(result,files=list(map(str,outputs)))))


if __name__=="__main__":
    main()
