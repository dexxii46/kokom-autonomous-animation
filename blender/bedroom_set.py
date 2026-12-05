"""Procedural 3D bedroom set (free alternative to a Gemini background plate).

Layout (metres, character stands at the origin facing the camera at -Y):
  back wall y=+3, side walls x=+-3.6, floor z=0.
  bed on the left against the back wall, bedside table + warm lamp on the right,
  window with cool moonlight on the back wall, round rug under the character.
Everything is real geometry, so any camera angle works.
"""
import bpy, math


def _mat(name, color, rough=0.8, emission=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1); b.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*color, 1)
    return m


def _box(name, loc, size, material, bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(material)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("Bevel", "BEVEL"); mod.width = bevel; mod.segments = 3
    return o


def _cyl(name, loc, radius, depth, material, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc)
    o = bpy.context.object; o.name = name; o.data.materials.append(material); bpy.ops.object.shade_smooth()
    return o


def build_bedroom(scene):
    wall = _mat("Set_Wall", (0.20, 0.24, 0.36), 0.9)
    floor = _mat("Set_FloorWood", (0.33, 0.20, 0.12), 0.55)
    skirting = _mat("Set_Skirting", (0.85, 0.84, 0.88), 0.6)
    wood = _mat("Set_BedWood", (0.45, 0.30, 0.19), 0.6)
    sheet = _mat("Set_Sheets", (0.92, 0.92, 0.95), 0.9)
    blanket = _mat("Set_Blanket", (0.55, 0.62, 0.85), 0.9)
    rug = _mat("Set_Rug", (0.50, 0.38, 0.40), 1.0)
    window_glow = _mat("Set_Moonlight", (0.10, 0.16, 0.35), 0.3, emission=(0.25, 0.40, 0.85), strength=0.9)
    frame = _mat("Set_WindowFrame", (0.88, 0.88, 0.92), 0.6)
    shade = _mat("Set_LampShade", (1.0, 0.80, 0.55), 0.7, emission=(1.0, 0.62, 0.30), strength=3.0)
    lamp_base = _mat("Set_LampBase", (0.15, 0.15, 0.18), 0.4)

    # Room shell
    _box("Set_Floor", (0, -4.5, -0.05), (7.2, 15, 0.1), floor, bevel=0)
    _box("Set_BackWall", (0, 3.05, 3.5), (7.2, 0.1, 7.0), wall, bevel=0)
    _box("Set_WallL", (-3.65, -4.5, 3.5), (0.1, 15, 7.0), wall, bevel=0)
    _box("Set_WallR", (3.65, -4.5, 3.5), (0.1, 15, 7.0), wall, bevel=0)
    _box("Set_SkirtingBack", (0, 2.98, 0.08), (7.2, 0.05, 0.16), skirting, bevel=0)

    # Bed (left), headboard against the back wall
    _box("Set_BedFrame", (-2.15, 1.55, 0.22), (1.9, 2.9, 0.34), wood)
    _box("Set_Headboard", (-2.15, 2.92, 0.75), (1.9, 0.12, 1.4), wood, bevel=0.05)
    _box("Set_Mattress", (-2.15, 1.55, 0.52), (1.8, 2.8, 0.28), sheet, bevel=0.08)
    _box("Set_Pillow", (-2.15, 2.5, 0.75), (1.3, 0.55, 0.2), sheet, bevel=0.09)
    _box("Set_Blanket", (-2.15, 1.05, 0.68), (1.86, 1.85, 0.06), blanket, bevel=0.03)

    # Bedside table + lamp (right)
    _box("Set_BedsideTable", (2.45, 2.4, 0.35), (0.8, 0.7, 0.7), wood)
    _cyl("Set_LampBase", (2.45, 2.4, 0.95), 0.06, 0.5, lamp_base)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.32, radius2=0.2, depth=0.38, location=(2.45, 2.4, 1.32))
    o = bpy.context.object; o.name = "Set_LampShade"; o.data.materials.append(shade); bpy.ops.object.shade_smooth()
    bpy.ops.object.light_add(type="POINT", location=(2.45, 2.25, 1.3))
    lamp = bpy.context.object; lamp.name = "Set_LampLight"; lamp.data.energy = 450; lamp.data.color = (1.0, 0.68, 0.38); lamp.data.shadow_soft_size = 0.25

    # Window (back wall, right of centre, kept below the caption zone)
    _box("Set_WindowFrame", (1.05, 2.99, 3.3), (1.7, 0.06, 2.1), frame, bevel=0.02)
    _box("Set_WindowGlass", (1.05, 2.95, 3.3), (1.5, 0.04, 1.9), window_glow, bevel=0)
    _box("Set_WindowBarV", (1.05, 2.92, 3.3), (0.06, 0.04, 1.9), frame, bevel=0)
    _box("Set_WindowBarH", (1.05, 2.92, 3.3), (1.5, 0.04, 0.06), frame, bevel=0)
    bpy.ops.object.light_add(type="AREA", location=(1.05, 2.6, 3.3), rotation=(math.radians(-90), 0, 0))
    moon = bpy.context.object; moon.name = "Set_MoonLight"; moon.data.energy = 300; moon.data.color = (0.55, 0.68, 1.0)
    moon.data.shape = "RECTANGLE"; moon.data.size = 1.5; moon.data.size_y = 1.9

    # Round rug under the character
    _cyl("Set_Rug", (0, 0, 0.012), 1.25, 0.02, rug, verts=64)

    # Dim blue night ambience
    world = scene.world or bpy.data.worlds.new("World"); scene.world = world; world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.03, 0.04, 0.08, 1); bg.inputs["Strength"].default_value = 1.0
