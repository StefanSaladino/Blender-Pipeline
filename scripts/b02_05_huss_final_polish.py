"""B02.5: final appearance candidate; subtle reel-style polish, B02.4 preserved."""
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
            if (directory / "scripts" / "b02_05_huss_final_polish.py").is_file():
                return directory
    raise RuntimeError("Open scripts/b02_05_huss_final_polish.py from the cloned repository.")

def link(scene, name, data, parent=None):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def material(name, color, roughness, fabric=False):
    # Simple stylized surfaces: no cloth noise, no sculpted micro-detail.
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = .26 if fabric else .30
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

# A shared rounded-rectangle footprint keeps the hat fitted to the head.
HEAD_POWER=3.4
HEAD_PROFILE=[(2.99,.43,.36),(3.015,.51,.43),(3.055,.57,.49),
              (3.12,.62,.52),(3.22,.63,.53),(3.76,.63,.53),
              (3.83,.61,.515),(3.90,.56,.48),(3.95,.49,.42)]
CUFF_PROFILE=[(3.755,.66,.575),(3.775,.69,.61),(3.815,.705,.635),
              (3.96,.705,.635),(4.005,.69,.62),(4.025,.665,.60)]
DOME_PROFILE=[(3.83,.675,.61),(3.95,.685,.62),(4.025,.68,.615),
              (4.10,.66,.60),(4.18,.62,.56),(4.25,.55,.50),
              (4.32,.46,.42),(4.38,.33,.30),(4.42,.17,.155),
              (4.435,.025,.025)]

def radii(profile,z):
    for (z0,x0,y0),(z1,x1,y1) in zip(profile,profile[1:]):
        if z0<=z<=z1:
            t=(z-z0)/(z1-z0)
            return x0+(x1-x0)*t,y0+(y1-y0)*t
    raise ValueError("Height outside profile: "+str(z))

def surface_y(profile,x,z,power=HEAD_POWER):
    rx,ry=radii(profile,z)
    return -ry*max(0.0,1-(abs(x)/rx)**power)**(1/power)

def hat_surface_y(x,z):
    # Badge follows the outermost hat layer, not a fixed plane.
    candidates=[surface_y(p,x,z) for p in (CUFF_PROFILE,DOME_PROFILE)
                if p[0][0]<=z<=p[-1][0]]
    return min(candidates)

def star_badge(scene, mat, parent):
    pts=[]
    for i in range(10):
        a=math.pi/2+i*math.pi/5
        r=.165 if i%2==0 else .077
        pts.append((r*math.cos(a),4.025+r*math.sin(a)))
    # Small bevelled badge follows curved cuff/dome surface.
    v=[(x,hat_surface_y(x,z)+offset,z)
       for offset in (-.035,.012) for x,z in pts]
    f=[tuple(range(10)),tuple(reversed(range(10,20)))]
    for i in range(10):
        k=(i+1)%10
        f.append((i,i+10,k+10,k))
    return mesh_obj(scene,"HUSS_Beanie_Star",v,f,mat,parent,.008)

def validate_hat_fit():
    # Both hat layers and head have the same superellipse power.
    # Radius differences are piecewise linear; checking all breakpoints
    # captures the exact minimum over each overlapping height interval.
    margin=1.0
    for profile in (CUFF_PROFILE,DOME_PROFILE):
        low=max(HEAD_PROFILE[0][0],profile[0][0])
        high=min(HEAD_PROFILE[-1][0],profile[-1][0])
        zs={low,high}
        zs.update(z for z,_,_ in HEAD_PROFILE+profile if low<=z<=high)
        for z in sorted(zs):
            hx,hy=radii(HEAD_PROFILE,z)
            cx,cy=radii(profile,z)
            margin=min(margin,cx-hx,cy-hy)
    if margin<.02:
        raise RuntimeError("Head protrudes through hat profile")
    return round(margin,4)

def hood_shell(scene, mat, parent):
    # A folded-back hood, not a uniform torus. Low V in front, broad
    # side folds, and a drooping cloth panel across the upper back.
    n=40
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
            wave=0.0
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
    # Readable, shallow kangaroo pouch, not an inflated sculpted accessory.
    outline=[(-.49,1.56),(.49,1.56),(.55,1.75),(.34,2.03),(-.34,2.03),(-.55,1.75)]
    n=len(outline)
    v=[(x,y,z) for y in (-.495,-.405) for x,z in outline]
    f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    for i in range(n):
        k=(i+1)%n
        f.append((i,i+n,k+n,k))
    return mesh_obj(scene,"HUSS_Kangaroo_Pocket",v,f,mat,parent,.024)

def face_point(x,z,offset=.006):
    return (x,surface_y(HEAD_PROFILE,x,z)-offset,z)

def face_oval(scene,name,x,z,rx,rz,mat,parent,offset=.006):
    # Printed-looking marks hug the actual rounded face, including oblique views.
    v=[face_point(x,z,offset)]
    for i in range(40):
        a=2*math.pi*i/40
        v.append(face_point(x+rx*math.cos(a),z+rz*math.sin(a),offset))
    f=[(0,1+i,1+(i+1)%40) for i in range(40)]
    return mesh_obj(scene,name,v,f,mat,parent)

def face_stroke(scene,name,points,width,mat,parent):
    # Surface-conforming tapered strip with rounded ends.
    v=[]
    for i,(x,z) in enumerate(points):
        x0,z0=points[max(0,i-1)]
        x1,z1=points[min(len(points)-1,i+1)]
        dx,dz=x1-x0,z1-z0
        length=math.hypot(dx,dz)
        half=width*(.78+.22*math.sin(math.pi*i/(len(points)-1)))/2
        for sign in (-1,1):
            v.append(face_point(x-sign*half*dz/length,z+sign*half*dx/length))
    f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(points)-1)]
    obj=mesh_obj(scene,name,v,f,mat,parent)
    for label,(x,z) in (("Start",points[0]),("End",points[-1])):
        face_oval(scene,name+"_"+label,x,z,width*.39,width*.39,mat,parent,.007)
    return obj

def face_smile(scene,mat,parent):
    pts=[]
    for i in range(41):
        x=-.183+.366*i/40
        z=3.305+.106*(x/.183)**2
        pts.append((x,z))
    return face_stroke(scene,"HUSS_Smile",pts,.038,mat,parent)

def main():
    repo=repo_root()
    refs=sorted((repo/"assets").rglob("A01_Huss.png"))
    if len(refs)!=1:
        raise RuntimeError("Expected exactly one approved A01_Huss.png; found "+str(len(refs)))
    output=repo/"renders"/"B02"/"B02.5"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output.mkdir(parents=True,exist_ok=False)
    scene=bpy.data.scenes.new("B02_05_Huss_Final_Polish")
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
    skin=material("Huss_Warm_Peach",(.86,.54,.43),.66)
    blue=material("Huss_Cobalt",(.018,.032,.37),.69,True)
    trim=material("Huss_Blue_Trim",(.014,.023,.28),.73,True)
    hat=material("Huss_Beanie",(.020,.029,.33),.72,True)
    pants=material("Huss_Charcoal_Pants",(.035,.029,.045),.74,True)
    shoe=material("Huss_Dark_Footwear",(0.024,0.022,0.030),0.65)
    gold=material("Huss_Star_and_Chest",(0.95,0.55,0.045),0.55)
    cord=material("Huss_Drawstrings",(0.48,0.43,0.55),0.72,True)
    ink=material("Huss_Face",(0.009,0.006,0.014),0.53)
    glint=material("Huss_Eye_Glint",(.93,.91,.88),.55)
    brow=material("Huss_Eyebrows",(.027,.018,.019),.65)
    hat_clearance=validate_hat_fit()

    # Classic block character: broad flat torso, straight chunky limbs,
    # restrained bevels. Keep the hoodie, not the red athlete outfit.
    block(scene,"HUSS_Torso",(0,0,2.17),(1.57,.86,1.43),blue,root,.063)
    block(scene,"HUSS_Hem",(0,0,1.475),(1.56,.86,.13),blue,root,.025)
    for sign,label in ((-1,"L"),(1,"R")):
        block(scene,"HUSS_Leg_"+label,(sign*.391,0,.84),(.76,.76,1.32),pants,root,.049)
        block(scene,"HUSS_Shoe_"+label,(sign*.391,-.025,.115),(.76,.80,.23),shoe,root,.031)
        tilt=math.radians(-sign*2)
        shoulder=Vector((sign*1.15,0,2.79))
        down=Vector((-math.sin(tilt),0,-math.cos(tilt)))
        block(scene,"HUSS_Sleeve_"+label,shoulder+down*.585,(.72,.76,1.17),blue,root,.065,tilt)
        block(scene,"HUSS_Cuff_"+label,shoulder+down*1.16,(.70,.74,.15),trim,root,.031,tilt)
        block(scene,"HUSS_Hand_"+label,shoulder+down*1.365,(.65,.68,.30),skin,root,.060,tilt)
    block(scene,"HUSS_Inner_Neckline",(0,0,2.96),(.72,.67,.29),blue,root,.055)
    # A rounded rectangular head with large flat face; not a cylinder.
    ring_form(scene,"HUSS_Head",HEAD_PROFILE,skin,root,HEAD_POWER,0,n=96)

    hood_shell(scene,blue,root)
    pocket(scene,blue,root)
    for sign,label in ((-1,"L"),(1,"R")):
        x=sign*.26
        tube(scene,"HUSS_Drawstring_"+label,[(x,-.52,2.94),(x,-.46,2.64),
             (x+sign*.035,-.463,2.32)],.031,cord,root)
        block(scene,"HUSS_Cord_End_"+label,(x+sign*.035,-.466,2.29),(.062,.052,.08),cord,root,.012)
    for i,x in enumerate((-.14,0,.14)):
        block(scene,"HUSS_Chest_Square_"+str(i+1),(x,-.439,2.38),(.088,.022,.086),gold,root,.004)

    # Reel references: expressive dark oval eyes with a single white catchlight
    # and distinct brows. Keep our friendly smile rather than copying the
    # athlete's shouting mouth or the other character's frown.
    for sign,label in ((-1,"L"),(1,"R")):
        x=sign*.195
        face_oval(scene,"HUSS_Eye_"+label,x,3.565,.053,.083,ink,root)
        face_oval(scene,"HUSS_Eye_Glint_"+label,x-.014,3.596,.014,.020,glint,root,.012)
        # Relaxed slightly angled eyebrows, ready for future expression poses.
        pts=[]
        for i in range(17):
            t=i/16
            pts.append((sign*(.112+.166*t),3.678+.013*t+.012*math.sin(math.pi*t)))
        face_stroke(scene,"HUSS_Brow_"+label,pts,.033,brow,root)
    face_smile(scene,ink,root)

    # Same rounded-rectangle cross-section as head, larger all around.
    # Closed cuff prevents the skin corners that poked through B02.3.
    ring_form(scene,"HUSS_Beanie_Dome",DOME_PROFILE,hat,root,HEAD_POWER,0,n=96)
    ring_form(scene,"HUSS_Beanie_Cuff",CUFF_PROFILE,hat,root,HEAD_POWER,0,n=96)
    star_badge(scene,gold,root)

    floor_mat=material("B01_Floor",(0.16,0.16,0.18),0.84)
    block(scene,"B01_Floor",(0,0,-.065),(200,200,.12),floor_mat,bevel=0)
    camera=link(scene,"B01_Camera",bpy.data.cameras.new("B01_Camera"))
    camera.data.type="ORTHO"
    camera.data.ortho_scale=5.65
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
        # Material colors without the misleading glossy solid-viewport highlight.
        for area in bpy.context.window.screen.areas:
            if area.type == "VIEW_3D":
                shading=area.spaces.active.shading
                if shading.type == "SOLID":
                    shading.color_type="MATERIAL"
                    shading.show_specular_highlight=False

    views=[("front.png",(0,-10,2.20),(0,0,2.20),5.65),
           ("side.png",(10,0,2.20),(0,0,2.20),5.65),
           ("rear.png",(0,10,2.20),(0,0,2.20),5.65),
           ("preview.png",(5,-10,3.30),(0,0,2.20),5.65),
           ("closeup.png",(2.5,-10,4.15),(0,0,3.43),2.65),
           ("face_front.png",(0,-10,3.65),(0,0,3.65),1.95),
           ("hat_side.png",(10,-4,4.5),(0,0,3.73),2.2)]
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
    report={"stage":"B02.5 final appearance candidate","baseline":"B02.4 2f32a8a","hat_radial_clearance":hat_clearance,"skin_style":"warm peach","style":"simplified block geometry","blender_version":bpy.app.version_string,
        "render_engine":scene.render.engine,"reference_loaded":True,
        "reference_matches":len(refs),"model_parts":len(root.children),
        "resolution":[540,960],"fps":30,
        "renders":{name:(output/name).is_file() for name in [v[0] for v in views]+["cinematic.png"]},
        "preview_created":(output/"preview.png").is_file(),
        "project_created":(output/"workspace.blend").is_file(),
        "visual_approval":"pending"}
    (output/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("B02.5 output:",output)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
