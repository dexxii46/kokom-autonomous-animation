import bpy, math, sys, argparse
from pathlib import Path
from mathutils import Vector

def args_after_dash():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(); p.add_argument("--background-image", required=True); p.add_argument("--blend-output", required=True); p.add_argument("--render-dir", required=True)
    p.add_argument("--samples", type=int, default=16, help="EEVEE render samples; lower = faster on CPU-only cloud machines")
    p.add_argument("--frame-end", type=int, default=150, help="Last frame to render (150 = 5 s at 30 fps)")
    return p.parse_args(argv)

def mat(name, color):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf: bsdf.inputs["Base Color"].default_value = (*color, 1); bsdf.inputs["Roughness"].default_value = .8
    return m

def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(material); bpy.ops.object.shade_smooth(); return o

def rod(name, a, b, radius, material):
    a, b = Vector(a), Vector(b); d = b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=d.length, location=(a+b)/2)
    o = bpy.context.object; o.name = name; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.data.materials.append(material)
    bevel = o.modifiers.new("SoftEdges", "BEVEL"); bevel.width = radius*.3; bevel.segments = 2
    o.modifiers.new("WeightedNormals", "WEIGHTED_NORMAL"); return o

def main():
    a = args_after_dash(); bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE_NEXT"; s.render.resolution_x = 1080; s.render.resolution_y = 1920; s.render.resolution_percentage = 100; s.render.fps = 30; s.frame_start = 1; s.frame_end = a.frame_end
    s.eevee.taa_render_samples = a.samples
    s.render.image_settings.file_format = "PNG"; s.render.filepath = str(Path(a.render_dir) / "frame_")
    dark = mat("StickmanDark", (.025,.025,.035)); white = mat("HeadWhite", (.95,.95,.92)); black = mat("FaceBlack", (.005,.005,.005)); blue = mat("TorsoBlue", (.08,.25,.8)); floor = mat("Ground", (.16,.17,.19))
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,0)); bpy.context.object.data.materials.append(floor)
    img_path = Path(a.background_image)
    if img_path.exists():
        img = bpy.data.images.load(str(img_path), check_existing=True); m = bpy.data.materials.new("GeneratedBackground"); m.use_nodes = True
        nodes=m.node_tree.nodes; links=m.node_tree.links; bsdf=nodes.get("Principled BSDF"); tex=nodes.new("ShaderNodeTexImage"); tex.image=img; links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bpy.ops.mesh.primitive_plane_add(size=2, location=(0,2.8,2.4)); bg=bpy.context.object; bg.name="GeneratedBackgroundPlane"; bg.rotation_euler[0]=math.radians(90); bg.scale=(4,4,4); bg.data.materials.append(m)
    head=sphere("Character_Head",(0,0,2.55),(.48,.48,.48),white); sphere("Character_Torso",(0,0,1.55),(.34,.23,.58),blue)
    sphere("Eye_L",(-.16,-.425,2.62),(.045,.035,.075),black); sphere("Eye_R",(.16,-.425,2.62),(.045,.035,.075),black)
    rod("Mouth",(-.08,-.45,2.43),(.08,-.45,2.43),.018,black)
    rod("Arm_L",(-.28,0,1.85),(-.62,0,1.25),.055,dark); arm=rod("Arm_R",(.28,0,1.85),(.62,0,1.25),.055,dark)
    rod("Leg_L",(-.14,0,1.08),(-.22,0,.12),.065,dark); rod("Leg_R",(.14,0,1.08),(.22,0,.12),.065,dark)
    # Minimal gesture keyframes for the POC; Phase 2 will replace this with a proper rig.
    for f,x,z in [(1,.45,1.55),(40,.65,1.75),(80,.45,1.55),(120,.65,1.75),(150,.45,1.55)]:
        arm.location.x=x; arm.location.z=z; arm.keyframe_insert(data_path="location", frame=f)
    for f,z in [(1,2.55),(40,2.59),(80,2.55),(120,2.59),(150,2.55)]:
        head.location.z=z; head.keyframe_insert(data_path="location", frame=f)
    bpy.ops.object.camera_add(location=(0,-10,3.1)); cam=bpy.context.object; target=Vector((0,0,1.65)); cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=48; s.camera=cam
    bpy.ops.object.light_add(type="AREA", location=(-3,-4,7)); bpy.context.object.data.energy=850; bpy.context.object.data.shape="DISK"; bpy.context.object.data.size=5
    bpy.ops.object.light_add(type="AREA", location=(4,1,5)); bpy.context.object.data.energy=400; bpy.context.object.data.size=4
    s.view_settings.view_transform="Standard"; s.view_settings.look="Medium High Contrast"
    Path(a.blend_output).parent.mkdir(parents=True,exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=a.blend_output); bpy.ops.render.render(animation=True)

if __name__ == "__main__": main()
