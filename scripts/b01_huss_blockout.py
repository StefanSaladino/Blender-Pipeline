"""B01 Huss appearance prototype. Run from Blender's Text Editor or CLI."""
from pathlib import Path
from datetime import datetime, timezone
import json
import math
import bpy
from mathutils import Vector

def repo_root():
    space = getattr(bpy.context, "space_data", None)
    text = getattr(space, "text", None)
    candidates = []
    if text and text.filepath:
        candidates.append(Path(bpy.path.abspath(text.filepath)).resolve())
    if "__file__" in globals():
        candidates.append(Path(__file__).resolve())
    candidates.append(Path.cwd())
    for candidate in candidates:
        for directory in (candidate, *candidate.parents):
            if (directory / "scripts" / "b01_huss_blockout.py").is_file():
                return directory
    raise RuntimeError("Open scripts/b01_huss_blockout.py from the cloned repository.")

def link(scene, name, data, parent=None):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def material(name, color, roughness, fabric=False):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    if fabric:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 125
        noise.inputs["Detail"].default_value = 2
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.17
        bump.inputs["Distance"].default_value = 0.018
        m.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        m.node_tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def mesh_obj(scene, name, vertices, faces, mat, parent=None, bevel=0, smooth=False):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = link(scene, name, mesh, parent)
    mesh.materials.append(mat)
    if smooth:
        for face in mesh.polygons:
            face.use_smooth = True
    if bevel:
        mod = obj.modifiers.new("Rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod = obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj

def block(scene, name, loc, size, mat, parent=None, bevel=0.04, tilt=0):
    x,y,z = (d/2 for d in size)
    verts = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
             (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    obj = mesh_obj(scene,name,verts,faces,mat,parent,bevel)
    obj.location = loc
    obj.rotation_euler.y = tilt
    return obj

def ring_form(scene, name, profile, mat, parent, power=2.0, ribs=0, n=96):
    # profile tuples: height, X radius, Y radius. Counter-clockwise rings.
    verts = []
    for z,rx,ry in profile:
        for i in range(n):
            t = 2*math.pi*i/n
            c,s = math.cos(t),math.sin(t)
            r = 1 + ribs*math.cos(32*t)
            verts.append((rx*math.copysign(abs(c)**(2/power),c)*r,
                          ry*math.copysign(abs(s)**(2/power),s)*r,z))
    faces = [tuple(reversed(range(n)))]
    for j in range(len(profile)-1):
        for i in range(n):
            k = (i+1)%n
            faces.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    faces.append(tuple((len(profile)-1)*n+i for i in range(n)))
    return mesh_obj(scene,name,verts,faces,mat,parent,smooth=True)

def tube(scene,name,points,radius,mat,parent,closed=False):
    c = bpy.data.curves.new(name+"_Curve","CURVE")
    c.dimensions="3D"
    c.resolution_u=16
    c.bevel_depth=radius
    c.bevel_resolution=4
    c.use_fill_caps=True
    s=c.splines.new("BEZIER")
    s.bezier_points.add(len(points)-1)
    for p,co in zip(s.bezier_points,points):
        p.co=co
        p.handle_left_type="AUTO"
        p.handle_right_type="AUTO"
    s.use_cyclic_u=closed
    obj=link(scene,name,c,parent)
    c.materials.append(mat)
    return obj

def star_badge(scene, mat, parent):
    # Front is -Y. Star lies in the XZ plane, with an actual thickness.
    pts=[]
    for i in range(10):
        a=math.pi/2+i*math.pi/5
        r=0.205 if i%2==0 else 0.092
        pts.append((r*math.cos(a),r*math.sin(a)))
    v=[(x,y,z+3.985) for y in (-0.681,-0.619) for x,z in pts]
    f=[tuple(range(10)),tuple(reversed(range(10,20)))]
    for i in range(10):
        k=(i+1)%10
        f.append((i,i+10,k+10,k))
    return mesh_obj(scene,"HUSS_Beanie_Star",v,f,mat,parent,0.012)

def pocket(scene, mat, parent):
    # Trapezoidal pouch with a flat rear and softly bevelled front.
    outline=[(-0.43,1.52),(0.43,1.52),(0.50,1.68),(0.30,2.02),(-0.30,2.02),(-0.50,1.68)]
    v=[(x,y,z) for y in (-0.498,-0.398) for x,z in outline]
    n=len(outline)
    f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    for i in range(n):
        k=(i+1)%n
        f.append((i,i+n,k+n,k))
    return mesh_obj(scene,"HUSS_Kangaroo_Pocket",v,f,mat,parent,0.035)

def main():
    repo=repo_root()
    refs=sorted((repo/"assets").rglob("A01_Huss.png"))
    if len(refs)!=1:
        raise RuntimeError("Expected exactly one approved A01_Huss.png; found "+str(len(refs)))
    output=repo/"renders"/"B01"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output.mkdir(parents=True,exist_ok=False)
    scene=bpy.data.scenes.new("B01_Huss_Blockout")
    for engine in ("BLENDER_EEVEE_NEXT","BLENDER_EEVEE"):
        try:
            scene.render.engine=engine
            break
        except (TypeError,ValueError):
            continue
    else:
        raise RuntimeError("No supported EEVEE engine")
    scene.render.resolution_x=540
    scene.render.resolution_y=960
    scene.render.resolution_percentage=100
    scene.render.fps=30
    scene.render.fps_base=1
    scene.render.image_settings.file_format="PNG"
    scene.world=bpy.data.worlds.new("B01_World")
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(0.15,0.15,0.18,1)
    bg.inputs["Strength"].default_value=0.45
    root=link(scene,"HUSS_ROOT",None)
    skin=material("Huss_Golden_Yellow",(0.86,0.39,0.045),0.48)
    blue=material("Huss_Cobalt_Fabric",(0.025,0.042,0.38),0.78,True)
    trim=material("Huss_Blue_Trim",(0.019,0.027,0.24),0.83,True)
    hat=material("Huss_Beanie",(0.025,0.035,0.34),0.82,True)
    pants=material("Huss_Charcoal_Pants",(0.036,0.028,0.050),0.76,True)
    shoe=material("Huss_Dark_Footwear",(0.024,0.022,0.030),0.65)
    gold=material("Huss_Star_and_Chest",(0.95,0.55,0.045),0.55)
    cord=material("Huss_Drawstrings",(0.48,0.43,0.55),0.72,True)
    ink=material("Huss_Face",(0.009,0.006,0.014),0.53)

    # Broad block torso, separated legs, substantial sleeves, compact head.
    block(scene,"HUSS_Torso",(0,0,2.16),(1.38,0.82,1.46),blue,root,0.105)
    block(scene,"HUSS_Hem",(0,0,1.48),(1.40,0.84,0.16),trim,root,0.045)
    for sign,label in ((-1,"L"),(1,"R")):
        block(scene,"HUSS_Leg_"+label,(sign*0.347,0,0.86),(0.68,0.72,1.28),pants,root,0.048)
        block(scene,"HUSS_Shoe_"+label,(sign*0.347,-0.065,0.13),(0.68,0.84,0.26),shoe,root,0.035)
        tilt=math.radians(-sign*7)
        shoulder=Vector((sign*0.90,0,2.78))
        down=Vector((-math.sin(tilt),0,-math.cos(tilt)))
        # Keep sleeve, cuff and hand on a shared axis to avoid gaps.
        for name,distance,dims,mat,b in (
            ("Sleeve",0.56,(0.58,0.66,1.18),blue,0.066),
            ("Cuff",1.14,(0.56,0.64,0.16),trim,0.035),
            ("Hand",1.33,(0.48,0.53,0.28),skin,0.052)):
            block(scene,"HUSS_"+name+"_"+label,shoulder+down*distance,dims,mat,root,b,tilt)
    block(scene,"HUSS_Neck",(0,0,2.95),(0.42,0.44,0.29),skin,root,0.065)
    ring_form(scene,"HUSS_Head",[(3.00,.43,.40),(3.035,.51,.46),(3.12,.57,.50),
        (3.27,.58,.51),(3.73,.58,.51),(3.86,.55,.49),(3.94,.48,.44)],skin,root,2.5)

    # Folded hood around neckline, lower at the front; face remains exposed.
    tube(scene,"HUSS_Hood_Collar",[(0,-.47,2.87),(.40,-.34,2.96),
        (.60,0,3.04),(.40,.34,3.13),(0,.43,3.14),(-.40,.34,3.13),
        (-.60,0,3.04),(-.40,-.34,2.96)],.125,blue,root,True)
    pocket(scene,blue,root)
    for sign,label in ((-1,"L"),(1,"R")):
        x=sign*.26
        tube(scene,"HUSS_Drawstring_"+label,[(x,-.48,2.87),(x,-.453,2.60),
             (x+sign*.025,-.455,2.30)],.025,cord,root)
        block(scene,"HUSS_Cord_End_"+label,(x+sign*.025,-.462,2.27),(.075,.062,.10),cord,root,.012)
    for i,x in enumerate((-.14,0,.14)):
        block(scene,"HUSS_Chest_Square_"+str(i+1),(x,-.418,2.38),(.083,.026,.083),gold,root,.004)

    # Face marks follow the rounded head surface, on -Y (the camera side).
    def front_y(x):
        return -.51*(1-(abs(x)/.58)**2.5)**(1/2.5)-.009
    for sign,label in ((-1,"L"),(1,"R")):
        x=sign*.115
        tube(scene,"HUSS_Eye_"+label,[(x,front_y(x),3.62),(x,front_y(x),3.54)],.028,ink,root)
    smile=[(-.185,3.38),(-.125,3.31),(0,3.275),(.125,3.31),(.185,3.38)]
    tube(scene,"HUSS_Smile",[(x,front_y(x),z) for x,z in smile],.024,ink,root)

    # Ribbed knit dome and turned-up cuff, with raised gold star.
    ring_form(scene,"HUSS_Beanie_Dome",[(3.76,.62,.56),(3.88,.65,.59),
        (4.01,.63,.58),(4.15,.57,.52),(4.27,.45,.43),(4.36,.29,.27),
        (4.40,.10,.10),(4.405,.015,.015)],hat,root,2.1,.009)
    ring_form(scene,"HUSS_Beanie_Cuff",[(3.68,.58,.53),(3.71,.65,.60),
        (3.76,.67,.62),(3.94,.66,.62),(3.99,.63,.60)],hat,root,2.1,.012)
    star_badge(scene,gold,root)

    floor_mat=material("B01_Floor",(0.16,0.16,0.18),0.84)
    block(scene,"B01_Floor",(0,0,-.065),(200,200,.12),floor_mat,bevel=0)
    camera=link(scene,"B01_Camera",bpy.data.cameras.new("B01_Camera"))
    camera.data.type="ORTHO"
    camera.data.ortho_scale=5.35
    scene.camera=camera
    for name,pos,energy,size in (("Key",(4,-6,7),1250,5),
         ("Fill",(-4,-3,4),650,5),("Rim",(1,4,6),1150,4)):
        d=bpy.data.lights.new("B01_"+name,"AREA")
        d.energy=energy
        d.shape="DISK"
        d.size=size
        light=link(scene,d.name,d)
        light.location=pos
        aim(light,(0,0,2.2))
    ref_img=bpy.data.images.load(str(refs[0]),check_existing=True)
    ref_img.pack()
    ref=link(scene,"REF_Huss_Approved",None)
    ref.empty_display_type="IMAGE"
    ref.data=ref_img
    ref.empty_display_size=4.4
    ref.location=(3.7,0,2.2)
    ref.rotation_euler=(math.pi/2,0,0)
    ref.hide_render=True
    if bpy.context.window:
        bpy.context.window.scene=scene

    views=[("front.png",(0,-10,2.20),(0,0,2.20),5.35),
           ("side.png",(10,0,2.20),(0,0,2.20),5.35),
           ("preview.png",(5,-10,3.30),(0,0,2.20),5.35),
           ("closeup.png",(2.5,-10,4.15),(0,0,3.43),2.65)]
    def set_view(view):
        filename,pos,target,scale=view
        camera.location=pos
        camera.data.ortho_scale=scale
        aim(camera,target)
        scene.render.filepath=str(output/filename)
    for view in views:
        set_view(view)
        bpy.ops.render.render(scene=scene.name,write_still=True)
    set_view(views[2])
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"workspace.blend"),copy=True)
    report={"stage":"B01 prototype","blender_version":bpy.app.version_string,
        "render_engine":scene.render.engine,"reference_loaded":True,
        "reference_matches":len(refs),"model_parts":len(root.children),
        "resolution":[540,960],"fps":30,
        "renders":{v[0]:(output/v[0]).is_file() for v in views},
        "preview_created":(output/"preview.png").is_file(),
        "project_created":(output/"workspace.blend").is_file(),
        "visual_approval":"pending"}
    (output/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("B01 output:",output)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
