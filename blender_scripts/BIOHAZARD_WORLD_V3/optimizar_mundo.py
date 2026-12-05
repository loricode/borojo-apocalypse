"""
BOROJO APOCALYPSE - Optimiza el tramo de mundo BIOHAZARD_WORLD_V3
=================================================================

El tramo original tiene 624 objetos y 91 456 triángulos. Casi todo son
esferas de 352 triángulos (copas, escombros, esporas, luces) y cajas
biseladas de 108 (ventanas, reflectores, marcas). Desde la cámara del juego
esa resolución no se ve, pero se paga 4 veces (4 tramos en pantalla).

Este script:
  1. Importa BIOHAZARD_WORLD_V3.glb (el mismo que usa el juego hoy).
  2. Reduce cada pieza según su tipo (tabla REGLAS).
  3. Une todo en una sola malla (una primitiva por material = ~14 draw calls).
  4. Exporta BIOHAZARD_WORLD_V3_OPT.glb aquí y en public/models/.

El .glb original no se toca: para volver atrás basta con cambiar la ruta
en src/game/World.jsx.

Uso:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup ^
      --python blender_scripts\\BIOHAZARD_WORLD_V3\\optimizar_mundo.py -- [--preview]
"""

import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(HERE, "BIOHAZARD_WORLD_V3.glb")
OUT = os.path.join(HERE, "BIOHAZARD_WORLD_V3_OPT.glb")
PUBLIC = os.path.join(PROJECT, "public", "models", "BIOHAZARD_WORLD_V3_OPT.glb")

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS

# Triángulos objetivo por pieza, según el prefijo del nombre del objeto.
# Las piezas que no aparecen aquí se dejan como están.
REGLAS = {
    # Esferas (352 tris)
    "Organic_Tree_Canopy": 60,
    "Concrete_Rubble": 24,
    "Bio_Spore": 24,
    "Building_Antenna_Light": 24,
    "Road_Lamp_LED": 24,
    # Cajas biseladas (108 tris) que se ven como cajas simples
    "Building_Window": 12,
    "Rooftop_Machinery": 12,
    "Cyan_Road_Reflector": 12,
    "White_Center_Marking": 12,
    "Abandoned_Neon_Sign": 12,
}


def log(*a):
    print("[mundo]", *a)


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def total_tris():
    return sum(tris(o) for o in bpy.data.objects if o.type == "MESH")


def regla(name):
    for prefix, target in REGLAS.items():
        if name.startswith(prefix):
            return target
    return None


def select_only(objs, active):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    before = total_tris()
    log(f"original: {len(meshes)} objetos, {before} triángulos")

    # Las mallas importadas pueden estar compartidas entre objetos
    for o in meshes:
        if o.data.users > 1:
            o.data = o.data.copy()

    reducidos = 0
    for o in meshes:
        target = regla(o.name)
        n = tris(o)
        if target is None or n <= target:
            continue
        mod = o.modifiers.new("Decimate", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = target / n
        mod.use_collapse_triangulate = True
        select_only([o], o)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        reducidos += 1

    log(f"piezas reducidas: {reducidos}")

    # Aplicar transformaciones de padres y unir todo en un objeto
    select_only(meshes, meshes[0])
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.join()
    world = bpy.context.view_layer.objects.active
    world.name = "Biohazard_World_Segment"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Quitar empties sobrantes de la importación
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)

    after = total_tris()
    log(f"optimizado: 1 objeto, {len(world.data.materials)} materiales, "
        f"{after} triángulos ({100 * after / before:.0f} %)")

    if PREVIEW:
        preview(world)

    select_only([world], world)
    bpy.ops.export_scene.gltf(
        filepath=OUT,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_animations=False,
        export_cameras=False,
        export_lights=False,
    )
    os.makedirs(os.path.dirname(PUBLIC), exist_ok=True)
    with open(OUT, "rb") as src, open(PUBLIC, "wb") as dst:
        dst.write(src.read())
    log("exportado", OUT, f"{os.path.getsize(OUT) / 1024:.0f} KB "
        f"(original {os.path.getsize(SRC) / 1024:.0f} KB)")
    log("LISTO")


def preview(world):
    """Imagen desde la cámara aproximada del juego (Blender: -Y adelante)."""
    out = os.path.join(HERE, "preview")
    os.makedirs(out, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    for m in world.data.materials:
        bsdf = m.node_tree.nodes.get("Principled BSDF") if m and m.node_tree else None
        if bsdf:
            m.diffuse_color = bsdf.inputs["Base Color"].default_value
    scene.render.resolution_x, scene.render.resolution_y = 640, 400
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    # Cámara del juego: (0, 3.4, 6.2) mirando a (0, 1.1, -7) en Y-up
    cam.location = (0, -18, 3.4)
    cam.rotation_euler = (Vector((0, 20, 1.1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out, "mundo_opt.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    log("vista previa", scene.render.filepath)


main()
