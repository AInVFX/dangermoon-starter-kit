"""Bonus. Build one brick in Blender, and take its picture. This is how the sets of DangerMoon begin.

In Blender (4.2 or newer): click the tab Scripting, open this file there, and press the play button.
Or in a terminal:

    blender --background --python blender/one_brick.py

It writes out/brick.png, with a transparent background. Step 2 uses it by itself.
Change COLOUR, STUDS_WIDE or STUDS_LONG, and press play again."""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

COLOUR = (0.62, 0.012, 0.010)      # red, green, blue, from 0 to 1
STUDS_WIDE, STUDS_LONG = 2, 4
HEIGHT = 1.2                       # one stud is 1 wide, a brick is 1.2 high
SOFT_EDGE = 0.045                  # no real brick has a perfectly sharp edge: this is what catches the light


def folder_of_the_kit():
    """Blender knows from which file this text was opened. In a terminal, Python knows it."""
    names = [bpy.path.abspath(text.filepath) for text in bpy.data.texts if text.filepath] + [__file__]
    for name in names:
        folder = Path(name).resolve().parent.parent
        if (folder / "shot.py").exists():
            return folder
    raise SystemExit("Open this file with the button Open of the text editor, in the folder blender of the kit.")


out = folder_of_the_kit() / "out" / "brick.png"
out.parent.mkdir(exist_ok=True)

# A scene of its own, so that nothing of yours gets lost. When you press play again, the scene before goes away.
scene = bpy.data.scenes.new("one brick")
for old in [s for s in bpy.data.scenes if s.name.startswith("one brick") and s != scene]:
    bpy.data.scenes.remove(old)
if bpy.context.window:
    bpy.context.window.scene = scene

# The plastic
plastic = bpy.data.materials.new("plastic")
if plastic.node_tree is None:
    plastic.use_nodes = True
shader = next(node for node in plastic.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
shader.inputs["Base Color"].default_value = (*COLOUR, 1)
shader.inputs["Roughness"].default_value = 0.22


def finish(shape, name, place):
    """Makes an object from a shape: soft edges, smooth shading, plastic."""
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.materials.append(plastic)
    thing = bpy.data.objects.new(name, mesh)
    thing.location = place
    edge = thing.modifiers.new("soft edge", "BEVEL")
    edge.width, edge.segments, edge.limit_method = SOFT_EDGE, 3, "ANGLE"
    scene.collection.objects.link(thing)


# The box
box = bmesh.new()
bmesh.ops.create_cube(box, size=1, matrix=Matrix.Diagonal((STUDS_LONG - 0.02, STUDS_WIDE - 0.02, HEIGHT, 1)))
finish(box, "box", (0, 0, HEIGHT / 2))

# The studs
for i in range(STUDS_LONG):
    for j in range(STUDS_WIDE):
        x, y = i - (STUDS_LONG - 1) / 2, j - (STUDS_WIDE - 1) / 2
        stud = bmesh.new()
        bmesh.ops.create_cone(stud, cap_ends=True, segments=48, radius1=0.3, radius2=0.3, depth=0.22)
        finish(stud, "stud", (x, y, HEIGHT + 0.10))

# The light: one low sun from the left, as on our Moon, and a little blue from everywhere
sun = bpy.data.lights.new("sun", "SUN")
sun.energy, sun.angle = 4.2, math.radians(2)
lamp = bpy.data.objects.new("sun", sun)
lamp.rotation_euler = (math.radians(40), math.radians(-32), 0)
scene.collection.objects.link(lamp)
world = bpy.data.worlds.new("world")
scene.world = world
if world.node_tree is None:
    world.use_nodes = True
background = next(node for node in world.node_tree.nodes if node.type == "BACKGROUND")
background.inputs[0].default_value = (0.45, 0.50, 0.65, 1)
background.inputs[1].default_value = 0.45

# The camera
camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
camera.data.lens = 85 * min(1, 4 / max(STUDS_LONG, 1.5 * STUDS_WIDE))      # a long brick has to fit into the picture, too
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
bpy.ops.render.render(write_still=True, scene=scene.name)
print("Written:", out)


def message(menu, context):
    menu.layout.label(text="Your brick is ready: out/brick.png. Now run step 2 and step 3 again.")


if not bpy.app.background:
    bpy.context.window_manager.popup_menu(message, title="Done")
