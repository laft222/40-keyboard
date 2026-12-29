"""Render the actual enclosure mesh in two views with Blender in background mode."""
from pathlib import Path
import csv
import json
import math
import re
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
mesh_path, output = map(Path, args[:2])
mode = args[2] if len(args) > 2 else "case"
assembly = mode == "assembly"
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def load_mesh(path, name, color):
    bpy.ops.wm.stl_import(filepath=str(path))
    obj = bpy.context.object
    obj.name = name
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    obj.data.materials.append(material)
    return obj


def colored_box(name, low, size, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=tuple(a+b/2 for a,b in zip(low,size)))
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    obj.data.materials.append(material)
    return obj


tray = load_mesh(mesh_path, "Enclosure", (0.31, 0.39, 0.44))
if assembly:
    folder = mesh_path.parent
    pcb = load_mesh(folder / "pcb-positioned.stl", "PCB", (0.06, 0.37, 0.31))
    plate = load_mesh(folder / "plate-positioned.stl", "FR-4 plate", (0.48, 0.61, 0.53))
    sample = load_mesh(folder / "switch-oriented.stl", "PG1353", (0.62, 0.29, 0.13))
    results = json.loads((folder / "results.json").read_text())
    switch_z = results["switch_origin_z_mm"]
    with (Path(__file__).resolve().parents[1] / "switch-centers.csv").open() as table:
        for key in csv.DictReader(table):
            switch = sample.copy()
            bpy.context.collection.objects.link(switch)
            switch.name = key["ref"]
            switch.location = (float(key["x_mm"]), float(key["y_mm"]), switch_z)
            wide = results.get("wide_switch_checks", {}).get(key["ref"])
            if wide:
                switch.rotation_euler.z = math.radians(wide["switch_heading_degrees"]-90)
    bpy.data.objects.remove(sample, do_unlink=True)
if mode in ("assembly", "lower", "finish", "shared"):
    scad = (Path(__file__).parent / "review.scad").read_text()
    def values(name):
        raw = re.search(rf"^{name} = (.*?);", scad, re.M)[1]
        return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", raw)]

    xw, xl = values("xiao_wh")
    usb_x, = values("usb_x")
    pcb_back = values("pcb_min")[1]
    fit, = values("fit")
    wall, = values("wall")
    outer_face = pcb_back-fit-wall
    usb_face = outer_face+values("usb_face_recess_raw")[0]
    overhang, = values("xiao_connector_overhang_study")
    xz, = values("xiao_z")
    xh, = values("xiao_height")
    colored_box("XIAO envelope", (usb_x-xw/2, usb_face+overhang, xz), (xw,xl,xh), (0.15,0.48,0.76))
    port_z, = values("usb_z")
    colored_box("USB-C interface envelope", (usb_x-4.5, usb_face, port_z-1.45), (9,overhang+0.8,2.9), (0.63,0.68,0.72))
    bx, by = values("battery_xy")
    bw, bl = values("battery_wh")
    bz, = values("battery_z")
    bh, = values("battery_height")
    if mode == "shared":
        sw, sl = values("shared_pack_wh")
        sh, = values("shared_pack_height")
        bx, by = bx+(bw-sw)/2, by+(bl-sl)/2
        bw, bl, bh = sw, sl, sh
    colored_box("Battery envelope", (bx,by,bz), (bw,bl,bh), (0.84,0.62,0.18))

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
shading.show_cavity = mode == "case"
shading.cavity_type = "BOTH"
shading.show_shadows = mode == "case"
shading.show_specular_highlight = True
shading.background_type = "WORLD"
scene.world.color = (0.90, 0.93, 0.95)

bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.ortho_scale = 287
camera.data.clip_end = 1500
scene.camera = camera
target = Vector((114.3, 38.1, 10.5))
output.mkdir(parents=True, exist_ok=True)
views = (
    ("rear", (-125, -280, 250), 287),
    ("front", (108, 330, 190), 284),
    ("rear-straight", (0, -400, 56), 265),
)
if assembly:
    views = (
        ("assembled", (110, 240, 305), 295),
        ("exploded", (115, -320, 260), 325),
        ("lower-bay", (0, -90, 350), 310),
    )
if mode == "finish":
    views = (("lower-bay", (0, -90, 350), 310), ("usb-detail", (0, -100, 8), 35))
if mode in ("lower", "shared"):
    views = (("lower-bay", (0, -90, 350), 310),)
for name, direction, scale in views:
    if name == "exploded":
        pcb.location.z += 23
        plate.location.z += 40
        for switch in [obj for obj in bpy.context.scene.objects if obj.name.startswith("SW")]:
            switch.location.z += 62
        target.z = 36
    if name == "lower-bay" and assembly:
        for obj in [pcb, plate] + [obj for obj in bpy.context.scene.objects if obj.name.startswith("SW")]:
            obj.hide_render = True
        target.z = 8
    if name == "usb-detail":
        for obj in bpy.context.scene.objects:
            if obj.name.endswith("envelope"):
                obj.hide_render = True
        target = Vector((114.3, -5.05, 7.8))
    camera.location = target + Vector(direction)
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    scene.render.filepath = str(output / f"{name}.png")
    bpy.ops.render.render(write_still=True)
