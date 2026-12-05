import bpy, math, sys, argparse
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))

def args_after_dash():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(); p.add_argument("--background-image"); p.add_argument("--blend-output", required=True); p.add_argument("--render-dir", required=True)
    p.add_argument("--samples", type=int, default=16, help="EEVEE render samples; lower = faster on CPU-only cloud machines")
    p.add_argument("--frame-end", type=int, default=150, help="Last frame to render (150 = 5 s at 30 fps)")
    p.add_argument("--set", choices=["image", "bedroom"], default="image", help="image = Gemini background plate; bedroom = procedural 3D room (free)")
    p.add_argument("--shot", choices=sorted(SHOTS), default="wide", help="Camera preset; all shots reuse the same background plate")
    return p.parse_args(argv)

# Camera presets. The same 9:16 background plate is reused for every shot.
# (location, look-at target, lens mm, depth-of-field f-stop or None)
SHOTS = {
    "wide":   ((0.0, -10.0, 1.7), (0.0, 0.0, 1.6), 45, None),
    "medium": ((0.0, -7.0, 1.9), (0.0, 0.0, 1.8), 50, 2.8),
    "close":  ((0.25, -4.5, 2.5), (0.0, 0.0, 2.35), 55, 2.0),
    "angle":  ((2.6, -9.0, 2.0), (0.0, 0.0, 1.6), 48, 4.0),
}
BG_Y = 6.0          # distance of the background plate behind the character
BG_HEIGHT = 22.0    # plate height in metres; covers every preset with margin
BG_CENTER_Z = 3.0   # plate centre height; tune per background so the feet land on the painted floor

def background_plate(img):
    """Unlit (emission) plate sized to the image's own aspect ratio, so the Gemini colours stay true."""
    m = bpy.data.materials.new("GeneratedBackground"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.extension = "EXTEND"
    emit = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"]); nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    w, h = img.size; aspect = w / h if h else 9 / 16
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, BG_Y, BG_CENTER_Z))
    bg = bpy.context.object; bg.name = "GeneratedBackgroundPlane"; bg.rotation_euler[0] = math.radians(90)
    bg.scale = (BG_HEIGHT * aspect, BG_HEIGHT, 1); bg.data.materials.append(m)
    bg.visible_shadow = False
    return bg

def contact_shadow():
    """Soft dark disc under the feet so the character sits on the painted floor instead of floating."""
    m = bpy.data.materials.new("ContactShadow"); m.use_nodes = True; m.surface_render_method = "BLENDED"; nt = m.node_tree; nt.nodes.clear()
    coord = nt.nodes.new("ShaderNodeTexCoord"); grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "SPHERICAL"
    ramp = nt.nodes.new("ShaderNodeValToRGB"); # mix factor: 1 = fully transparent (edge), 0.45 = 55% dark (centre)
    ramp.color_ramp.elements[0].color = (1, 1, 1, 1); ramp.color_ramp.elements[1].position = .7
    ramp.color_ramp.elements[1].color = (.45, .45, .45, 1)
    transp = nt.nodes.new("ShaderNodeBsdfTransparent"); black = nt.nodes.new("ShaderNodeEmission"); black.inputs["Color"].default_value = (0, 0, 0, 1)
    mix = nt.nodes.new("ShaderNodeMixShader"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(coord.outputs["Object"], grad.inputs["Vector"]); nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"]); nt.links.new(black.outputs["Emission"], mix.inputs[1]); nt.links.new(transp.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1, fill_type="NGON", location=(0, 0, .005))
    o = bpy.context.object; o.name = "ContactShadow"; o.scale = (.75, .4, 1); o.data.materials.append(m); o.visible_shadow = False
    return o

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
    dark = mat("StickmanDark", (.025,.025,.035)); white = mat("HeadWhite", (.95,.95,.92)); black = mat("FaceBlack", (.005,.005,.005)); blue = mat("TorsoBlue", (.08,.25,.8))
    if a.set == "bedroom":
        from bedroom_set import build_bedroom
        build_bedroom(s)
    else:
        contact_shadow()
        img_path = Path(a.background_image or "")
        if not a.background_image or not img_path.exists():
            raise SystemExit(f"Background image not found: {img_path}")
        background_plate(bpy.data.images.load(str(img_path), check_existing=True))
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
    loc, look, lens, fstop = SHOTS[a.shot]
    bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; target=Vector(look); cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=lens; s.camera=cam
    if fstop:  # cinematic depth of field: character sharp, background softly blurred
        cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (target-cam.location).length; cam.data.dof.aperture_fstop = fstop
    key, fill = (420, 140) if a.set == "bedroom" else (850, 400)  # dimmer, night-time key light inside the room
    bpy.ops.object.light_add(type="AREA", location=(-3,-4,6.5)); bpy.context.object.data.energy=key; bpy.context.object.data.shape="DISK"; bpy.context.object.data.size=5
    bpy.ops.object.light_add(type="AREA", location=(3,-1,5)); bpy.context.object.data.energy=fill; bpy.context.object.data.size=4
    if a.set == "bedroom":  # filmic tone mapping for the lit 3D room
        s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"
    else:  # keep Gemini plate colours exactly as generated
        s.view_settings.view_transform="Standard"; s.view_settings.look="None"
    Path(a.blend_output).parent.mkdir(parents=True,exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=a.blend_output); bpy.ops.render.render(animation=True)

if __name__ == "__main__": main()
