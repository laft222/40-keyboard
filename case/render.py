"""Render the actual enclosure mesh in two views with Blender in background mode."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

mesh_path, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.wm.stl_import(filepath=str(mesh_path))
tray = bpy.context.object
material = bpy.data.materials.new("Neutral model material")
material.diffuse_color = (0.31, 0.39, 0.44, 1)
tray.data.materials.append(material)

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = 1260
scene.render.resolution_y = 730
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "Standard"
shading = scene.display.shading
shading.light = "STUDIO"
shading.studio_light = "paint.sl"
shading.color_type = "MATERIAL"
shading.show_cavity = True
shading.cavity_type = "BOTH"
shading.show_shadows = True
shading.show_specular_highlight = True
shading.background_type = "WORLD"
scene.world.color = (0.90, 0.93, 0.95)

bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.ortho_scale = 287
camera.data.clip_end = 1500
scene.camera = camera
target = Vector((114.3, 29.1, 10.5))
output.mkdir(parents=True, exist_ok=True)
for name, direction, scale in (
    ("rear", (-125, -280, 250), 287),
    ("front", (108, 330, 190), 284),
    ("rear-straight", (0, -400, 56), 265),
):
    camera.location = target + Vector(direction)
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    scene.render.filepath = str(output / f"{name}.png")
    bpy.ops.render.render(write_still=True)
