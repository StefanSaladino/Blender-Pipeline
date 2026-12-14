"""B02.2: character detail and cinematic lighting comparison; B02.1 preserved."""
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
            if (directory / "scripts" / "b02_02_huss_detail.py").is_file():
                return directory
    raise RuntimeError("Open scripts/b02_02_huss_detail.py from the cloned repository.")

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
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
        bsdf.inputs["Sheen Weight"].default_value = 0.12
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 125
        noise.inputs["Detail"].default_value = 2
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.12
        bump.inputs["Distance"].default_value = 0.009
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
    v=[(x,y,z+4.035) for y in (-0.693,-0.60) for x,z in pts]
    f=[tuple(range(10)),tuple(reversed(range(10,20)))]
    for i in range(10):
        k=(i+1)%10
        f.append((i,i+10,k+10,k))
    return mesh_obj(scene,"HUSS_Beanie_Star",v,f,mat,parent,0.012)

def hood_shell(scene, mat, parent):
    # A folded-back hood, not a uniform torus. Low V in front, broad
    # side folds, and a drooping cloth panel across the upper back.
    n=80
    verts=[]
    for layer in range(5):
        for i in range(n):
            t=2*math.pi*i/n
            c=math.cos(t)
            front=max(c,0)
            rear=max(-c,0)
            side=abs(math.sin(t))
            rim_z=2.88+0.25*side+0.35*rear
            # Cross-section from the sewn base to outer fabric, rolled lip,
            # inner lip and back to the neck opening. The loops close below.
            rx,ry,z=[
                (.52,.37,2.86-.33*rear),
                (.76,.69,rim_z-.15-.36*rear),
                (.70,.61,rim_z),
                (.55,.48,rim_z-.06),
                (.44,.36,2.83-.16*rear)
            ][layer]
            # Small bilateral cloth folds, strongest along the side.
            wave=(.012*math.sin(5*t)+.008*math.sin(9*t))*side
            verts.append(((rx+wave)*math.sin(t),-(ry+wave)*c,z))
    faces=[]
    for j in range(5):
        q=(j+1)%5
        for i in range(n):
            k=(i+1)%n
            faces.append((j*n+i,q*n+i,q*n+k,j*n+k))
    obj=mesh_obj(scene,"HUSS_Folded_Hood",verts,faces,mat,parent,smooth=True)
    # Correct closed shell normals regardless of the generated loop orientation.
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    return obj

def pocket(scene, mat, parent):
    # Shallow pouch sewn into the torso, with a softly inflated cloth center.
    outline=[(-.51,1.52),(.51,1.52),(.60,1.72),(.36,2.04),(-.36,2.04),(-.60,1.72)]
    n=len(outline)
    v=[(x,-.421,z) for x,z in outline]
    v += [(x*.82,-.495,1.80+(z-1.80)*.82) for x,z in outline]
    v += [(0,-.51,1.80)]
    v += [(x,-.365,z) for x,z in outline]
    f=[]
    for i in range(n):
        k=(i+1)%n
        f.extend([(i,k,n+k,n+i),(n+i,n+k,2*n),(i,2*n+1+i,2*n+1+k,k)])
    f.append(tuple(reversed(range(2*n+1,3*n+1))))
    obj=mesh_obj(scene,"HUSS_Kangaroo_Pocket",v,f,mat,parent,0.012,smooth=True)
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    return obj

def main():
    repo=repo_root()
    refs=sorted((repo/"assets").rglob("A01_Huss.png"))
    if len(refs)!=1:
        raise RuntimeError("Expected exactly one approved A01_Huss.png; found "+str(len(refs)))
    output=repo/"renders"/"B02"/"B02.2"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output.mkdir(parents=True,exist_ok=False)
    scene=bpy.data.scenes.new("B02_02_Huss_Detail")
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
    blue=material("Huss_Cobalt_Fabric",(.018,.024,.31),.88,True)
    trim=material("Huss_Blue_Trim",(.016,.022,.25),.92,True)
    hat=material("Huss_Beanie",(.020,.026,.29),.91,True)
    pants=material("Huss_Charcoal_Pants",(.023,.018,.031),.88,True)
    shoe=material("Huss_Dark_Footwear",(0.024,0.022,0.030),0.65)
    gold=material("Huss_Star_and_Chest",(0.95,0.55,0.045),0.55)
    cord=material("Huss_Drawstrings",(0.48,0.43,0.55),0.72,True)
    ink=material("Huss_Face",(0.009,0.006,0.014),0.53)

    # Broad block torso, separated legs, substantial sleeves, compact head.
    # Broad shoulders, softly tapered body, no separate belt-like hem.
    ring_form(scene,"HUSS_Torso",[(1.43,.65,.38),(1.47,.70,.41),
        (1.58,.72,.435),(1.96,.72,.44),(2.35,.74,.44),
        (2.64,.78,.43),(2.80,.76,.40),(2.89,.65,.36)],blue,root,6.2)
    ring_form(scene,"HUSS_Hem",[(1.41,.65,.38),(1.435,.70,.41),
        (1.50,.71,.416),(1.53,.715,.419)],blue,root,6.2)
    for sign,label in ((-1,"L"),(1,"R")):
        leg=ring_form(scene,"HUSS_Leg_"+label,[(.23,.335,.35),(.29,.355,.36),
            (.63,.36,.37),(1.02,.365,.38),(1.43,.365,.38),(1.50,.345,.36)],pants,root,8.0)
        leg.location.x=sign*.374
        block(scene,"HUSS_Shoe_"+label,(sign*.374,-.052,.13),(.73,.82,.26),shoe,root,.034)
        tilt=math.radians(-sign*8)
        shoulder=Vector((sign*.96,0,2.77))
        down=Vector((-math.sin(tilt),0,-math.cos(tilt)))
        # Sleeve still reads as a block, but profiles create shoulder fullness,
        # slight elbow shaping and tapered cuff instead of a uniform prism.
        sleeve=ring_form(scene,"HUSS_Sleeve_"+label,[(-.60,.282,.31),
            (-.54,.32,.35),(-.39,.34,.37),(-.24,.335,.36),
            (-.14,.35,.38),(-.035,.345,.375),(.10,.36,.38),
            (.30,.365,.39),(.47,.365,.38),(.535,.33,.345),(.565,.28,.29)],
            blue,root,7.2)
        sleeve.location=shoulder+down*.52
        sleeve.rotation_euler.y=tilt
        block(scene,"HUSS_Cuff_"+label,shoulder+down*1.105,(.56,.62,.14),trim,root,.045,tilt)
        block(scene,"HUSS_Hand_"+label,shoulder+down*1.29,(.53,.56,.30),skin,root,.075,tilt)
    # A blue inner neckline conceals the connecting neck strip.
    block(scene,"HUSS_Inner_Neckline",(0,0,2.96),(.72,.67,.29),blue,root,.085)
    ring_form(scene,"HUSS_Head",[(2.99,.36,.33),(3.015,.45,.41),(3.055,.52,.46),
        (3.12,.565,.50),(3.23,.59,.515),(3.79,.59,.515),
        (3.88,.57,.50),(3.96,.53,.47),(4.00,.47,.43)],skin,root,2.5)

    hood_shell(scene,blue,root)
    pocket(scene,blue,root)
    for sign,label in ((-1,"L"),(1,"R")):
        x=sign*.26
        tube(scene,"HUSS_Drawstring_"+label,[(x,-.52,2.94),(x,-.46,2.64),
             (x+sign*.035,-.463,2.32)],.025,cord,root)
        block(scene,"HUSS_Cord_End_"+label,(x+sign*.035,-.466,2.29),(.052,.044,.08),cord,root,.012)
    for i,x in enumerate((-.14,0,.14)):
        block(scene,"HUSS_Chest_Square_"+str(i+1),(x,-.446,2.38),(.088,.022,.086),gold,root,.004)

    # Face marks follow the rounded head surface, on -Y (the camera side).
    def front_y(x):
        return -.515*(1-(abs(x)/.59)**2.5)**(1/2.5)-.005
    for sign,label in ((-1,"L"),(1,"R")):
        x=sign*.123
        tube(scene,"HUSS_Eye_"+label,[(x,front_y(x),3.705),(x,front_y(x),3.555)],.020,ink,root)
    smile=[(-.195,3.43),(-.135,3.34),(0,3.305),(.135,3.34),(.195,3.43)]
    tube(scene,"HUSS_Smile",[(x,front_y(x),z) for x,z in smile],.018,ink,root)

    # Ribbed knit dome and turned-up cuff, with raised gold star.
    ring_form(scene,"HUSS_Beanie_Dome",[(3.82,.62,.56),(3.94,.65,.59),
        (4.07,.64,.585),(4.16,.61,.56),(4.24,.55,.51),
        (4.32,.46,.44),(4.38,.35,.33),(4.42,.23,.22),
        (4.44,.10,.10),(4.445,.015,.015)],hat,root,2.1,.002)
    ring_form(scene,"HUSS_Beanie_Cuff",[(3.74,.59,.54),(3.76,.65,.60),
        (3.80,.685,.643),(3.91,.69,.65),(4.00,.678,.64),
        (4.035,.649,.61),(4.05,.635,.598)],hat,root,2.1,.003)
    star_badge(scene,gold,root)

    floor_mat=material("B01_Floor",(0.16,0.16,0.18),0.84)
    block(scene,"B01_Floor",(0,0,-.065),(200,200,.12),floor_mat,bevel=0)
    camera=link(scene,"B01_Camera",bpy.data.cameras.new("B01_Camera"))
    camera.data.type="ORTHO"
    camera.data.ortho_scale=5.35
    scene.camera=camera
    lamps={}
    for name,pos,energy,size in (("Key",(4,-6,7),1250,5),
         ("Fill",(-4,-3,4),650,5),("Rim",(1,4,6),1150,4)):
        d=bpy.data.lights.new("B01_"+name,"AREA")
        d.energy=energy
        d.shape="DISK"
        d.size=size
        light=link(scene,d.name,d)
        lamps[name]=light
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
           ("rear.png",(0,10,2.20),(0,0,2.20),5.35),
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
    # Separate reference-inspired light study, same mesh and camera.
    # Restore every changed setting before saving the neutral workspace.
    neutral={name:(obj.location.copy(),obj.rotation_euler.copy(),
                   tuple(obj.data.color),obj.data.energy,obj.data.size)
             for name,obj in lamps.items()}
    neutral_world=(tuple(bg.inputs["Color"].default_value),
                   bg.inputs["Strength"].default_value)
    cinematic=[
        ("Key",(-4,-3,5.3),(1.0,.32,.075),1100,3.0),
        ("Fill",(4,-4,4.0),(.15,.28,1.0),1050,4.0),
        ("Rim",(1,4,5.0),(.31,.12,1.0),1550,2.5)]
    try:
        bg.inputs["Color"].default_value=(.06,.025,.13,1)
        bg.inputs["Strength"].default_value=.22
        for name,pos,color,energy,size in cinematic:
            obj=lamps[name]
            obj.location=pos
            obj.data.color=color
            obj.data.energy=energy
            obj.data.size=size
            aim(obj,(0,0,2.5))
        set_view(("cinematic.png",*views[3][1:]))
        bpy.ops.render.render(scene=scene.name,write_still=True)
    finally:
        for name,(pos,rot,color,energy,size) in neutral.items():
            obj=lamps[name]
            obj.location=pos
            obj.rotation_euler=rot
            obj.data.color=color
            obj.data.energy=energy
            obj.data.size=size
        bg.inputs["Color"].default_value=neutral_world[0]
        bg.inputs["Strength"].default_value=neutral_world[1]
        set_view(views[3])
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"workspace.blend"),copy=True)
    report={"stage":"B02.2 detail","baseline":"B02.1 a698ac4","blender_version":bpy.app.version_string,
        "render_engine":scene.render.engine,"reference_loaded":True,
        "reference_matches":len(refs),"model_parts":len(root.children),
        "resolution":[540,960],"fps":30,
        "renders":{name:(output/name).is_file() for name in [v[0] for v in views]+["cinematic.png"]},
        "preview_created":(output/"preview.png").is_file(),
        "project_created":(output/"workspace.blend").is_file(),
        "visual_approval":"pending"}
    (output/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("B02.2 output:",output)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
