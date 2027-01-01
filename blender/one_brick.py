"""Bonus. Build one brick in Blender, and take its picture. This is how the sets of DangerMoon begin.

In Blender (4.2 or newer): open the Scripting tab, open this file, press the play button.
Or in a terminal:

    blender --background --python blender/one_brick.py

It writes out/brick.png, with a transparent background. Step 2 uses it by itself.
Change COLOUR, STUDS_WIDE or STUDS_LONG, and run it again."""
import math
from pathlib import Path

import bpy
from mathutils import Vector

COLOUR = (0.62, 0.012, 0.010)      # red, green, blue, from 0 to 1
STUDS_WIDE, STUDS_LONG = 2, 4
HEIGHT = 1.2                       # one stud is 1 wide, a brick is 1.2 high
SOFT_EDGE = 0.045                  # no real brick has a perfectly sharp edge: this is what catches the light

try:
    folder = Path(__file__).resolve().parent.parent
    folder = folder if (folder / "shot.py").exists() else folder.parent
except NameError:
    folder = Path.home()
out = folder / "out" / "brick.png"
out.parent.mkdir(exist_ok=True)

# An empty scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# The plastic
plastic = bpy.data.materials.new("plastic")
plastic.use_nodes = True
shader = plastic.node_tree.nodes["Principled BSDF"]
shader.inputs["Base Color"].default_value = (*COLOUR, 1)
shader.inputs["Roughness"].default_value = 0.22


def finish(thing):
    """Soft edges, smooth shading, plastic."""
    edge = thing.modifiers.new("soft edge", "BEVEL")
    edge.width, edge.segments, edge.limit_method = SOFT_EDGE, 3, "ANGLE"
    for face in thing.data.polygons:
        face.use_smooth = True
    edge.harden_normals = False
    thing.data.materials.append(plastic)


# The box
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, HEIGHT / 2))
box = bpy.context.object
box.scale = (STUDS_LONG - 0.02, STUDS_WIDE - 0.02, HEIGHT)
bpy.ops.object.transform_apply(scale=True)
finish(box)

# The studs
for i in range(STUDS_LONG):
    for j in range(STUDS_WIDE):
        x, y = i - (STUDS_LONG - 1) / 2, j - (STUDS_WIDE - 1) / 2
        bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.22, vertices=48, location=(x, y, HEIGHT + 0.10))
        finish(bpy.context.object)

# The light: one low sun from the left, as on our Moon, and a little blue from everywhere
sun = bpy.data.lights.new("sun", "SUN")
sun.energy, sun.angle = 4.2, math.radians(2)
lamp = bpy.data.objects.new("sun", sun)
lamp.rotation_euler = (math.radians(40), math.radians(-32), 0)
scene.collection.objects.link(lamp)
world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
background = world.node_tree.nodes.get("Background") or world.node_tree.nodes.new("ShaderNodeBackground")
background.inputs[0].default_value = (0.45, 0.50, 0.65, 1)
background.inputs[1].default_value = 0.45

# The camera
camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
camera.data.lens = 85
camera.location = (-4.6, -12.0, 4.6)
camera.rotation_euler = (Vector((0, 0, HEIGHT / 2 + 0.05)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(camera)
scene.camera = camera

# The picture
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.cycles.use_denoising = False
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y = 900, 620
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
scene.render.filepath = str(out)
bpy.ops.render.render(write_still=True)
print("Written:", out)
