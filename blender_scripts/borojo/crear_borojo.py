"""
BOROJO APOCALYPSE - Borojó futurista BOROJO_F01
===============================================

Modela por código el borojó que da 5 proyectiles al corredor:

  * Fruto: esfera algo achatada, superficie rugosa (ruido), color café oscuro
    como el borojó real, con vetas de energía violeta que brillan a través de
    la cáscara (caras elegidas por los cruces por cero de un ruido 3D).
  * Cáliz: corona de hojas verdes y tallo en la parte superior.
  * Base tecnológica: anillo metálico con luz cian en la parte inferior.
  * Dos anillos de contención (objetos "Anillo_A" y "Anillo_B") que el juego
    hace girar: Borojo.jsx los busca por nombre.

Radio del fruto ~0.48 m (el mismo tamaño que la esfera que había en el juego).

Uso:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup ^
      --python blender_scripts\\borojo\\crear_borojo.py -- [--preview]
"""

import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT_BLEND = os.path.join(HERE, "BOROJO_F01.blend")
OUT_GLB = os.path.join(HERE, "BOROJO_F01.glb")
PUBLIC_GLB = os.path.join(PROJECT, "public", "models", "BOROJO_F01.glb")

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS

RADIUS = 0.48
SEED = Vector((3.1, 7.7, 1.3))


def log(*a):
    print("[borojo]", *a)


def material(name, color, metallic=0.0, roughness=0.5, emission=None, strength=0.0):
    mat = bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = strength
    mat.diffuse_color = (*(emission or color), 1)
    return mat


def new_object(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    return ob


# ---------------------------------------------------------------------------
# Fruto
# ---------------------------------------------------------------------------

def fruit(mats):
    """Malla del fruto: esfera UV (buenas UVs para hornear) con forma irregular."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0)
    ob = bpy.context.active_object
    ob.name = "Fruto"
    for v in ob.data.vertices:
        d = v.co.normalized()
        lobes = 0.05 * math.sin(5 * math.atan2(d.y, d.x)) * (1 - abs(d.z))
        bumps = 0.035 * noise.noise(d * 4.0 + SEED)
        r = RADIUS * (1 + lobes + bumps)
        v.co = Vector((d.x * r, d.y * r, d.z * r * 0.9))
        # hundimiento donde nace el tallo y en la base
        if d.z > 0.93:
            v.co.z -= RADIUS * 0.08 * (d.z - 0.93) / 0.07
        if d.z < -0.95:
            v.co.z += RADIUS * 0.05 * (-d.z - 0.95) / 0.05
    for p in ob.data.polygons:
        p.use_smooth = True
    log(f"fruto: {sum(len(p.vertices) - 2 for p in ob.data.polygons)} triángulos")
    bake_skin(ob, mats)
    return ob


# ---------------------------------------------------------------------------
# Texturas horneadas: piel, vetas de energía y relieve
# ---------------------------------------------------------------------------

TEX_SIZE = 1024
TEX_DIR = os.path.join(HERE, "texturas")


def procedural_skin():
    """Shader procedural (solo para hornear) en coordenadas de objeto."""
    mat = bpy.data.materials.new("Borojo_Procedural")
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]

    coord = N.new("ShaderNodeTexCoord")
    warp = N.new("ShaderNodeTexNoise")
    warp.inputs["Scale"].default_value = 2.5
    warp.inputs["Detail"].default_value = 3
    L.new(coord.outputs["Object"], warp.inputs["Vector"])
    warped = N.new("ShaderNodeVectorMath")
    warped.operation = "MULTIPLY_ADD"
    warped.inputs[1].default_value = (0.35, 0.35, 0.35)
    L.new(warp.outputs["Color"], warped.inputs[0])
    L.new(coord.outputs["Object"], warped.inputs[2])

    def edges(scale, width, strength):
        vor = N.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = scale
        L.new(warped.outputs["Vector"], vor.inputs["Vector"])
        rng = N.new("ShaderNodeMapRange")
        rng.inputs["From Min"].default_value = 0.0
        rng.inputs["From Max"].default_value = width
        rng.inputs["To Min"].default_value = strength
        rng.inputs["To Max"].default_value = 0.0
        L.new(vor.outputs["Distance"], rng.inputs["Value"])
        return rng.outputs["Result"]

    # Vetas: gruesas (escala baja) + finas (escala alta)
    veins = N.new("ShaderNodeMath")
    veins.operation = "MAXIMUM"
    L.new(edges(3.2, 0.035, 1.0), veins.inputs[0])
    L.new(edges(8.0, 0.02, 0.55), veins.inputs[1])

    # Piel: café con manchas y poros
    skin_n = N.new("ShaderNodeTexNoise")
    skin_n.inputs["Scale"].default_value = 9
    skin_n.inputs["Detail"].default_value = 8
    L.new(coord.outputs["Object"], skin_n.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.06, 0.028, 0.014, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.3, 0.16, 0.075, 1)
    L.new(skin_n.outputs["Fac"], ramp.inputs["Fac"])

    pores = N.new("ShaderNodeTexVoronoi")
    pores.inputs["Scale"].default_value = 70
    L.new(coord.outputs["Object"], pores.inputs["Vector"])
    pore_mask = N.new("ShaderNodeMapRange")
    pore_mask.inputs["From Min"].default_value = 0.0
    pore_mask.inputs["From Max"].default_value = 0.25
    pore_mask.inputs["To Min"].default_value = 1.0
    pore_mask.inputs["To Max"].default_value = 0.0
    L.new(pores.outputs["Distance"], pore_mask.inputs["Value"])

    skin = N.new("ShaderNodeMix")
    skin.data_type = "RGBA"
    skin.inputs["B"].default_value = (0.03, 0.015, 0.008, 1)
    L.new(pore_mask.outputs["Result"], skin.inputs["Factor"])
    L.new(ramp.outputs["Color"], skin.inputs["A"])

    color = N.new("ShaderNodeMix")
    color.data_type = "RGBA"
    color.inputs["B"].default_value = (0.45, 0.08, 0.75, 1)
    L.new(veins.outputs[0], color.inputs["Factor"])
    L.new(skin.outputs["Result"], color.inputs["A"])
    L.new(color.outputs["Result"], bsdf.inputs["Base Color"])

    glow = N.new("ShaderNodeMix")
    glow.data_type = "RGBA"
    glow.inputs["A"].default_value = (0, 0, 0, 1)
    glow.inputs["B"].default_value = (0.7, 0.12, 1.0, 1)
    L.new(veins.outputs[0], glow.inputs["Factor"])
    L.new(glow.outputs["Result"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.0

    # Relieve: rugosidad de la piel, poros hundidos y vetas en surco
    height = N.new("ShaderNodeMath")
    height.operation = "SUBTRACT"
    L.new(skin_n.outputs["Fac"], height.inputs[0])
    groove = N.new("ShaderNodeMath")
    groove.operation = "ADD"
    L.new(veins.outputs[0], groove.inputs[0])
    L.new(pore_mask.outputs["Result"], groove.inputs[1])
    L.new(groove.outputs[0], height.inputs[1])
    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.02
    L.new(height.outputs[0], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def bake_skin(ob, mats):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    os.makedirs(TEX_DIR, exist_ok=True)

    proc = procedural_skin()
    ob.data.materials.clear()
    ob.data.materials.append(proc)
    for o in bpy.context.scene.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob

    target = proc.node_tree.nodes.new("ShaderNodeTexImage")
    proc.node_tree.nodes.active = target

    def bake(kind, name, non_color=False, **kw):
        img = bpy.data.images.new(name, TEX_SIZE, TEX_SIZE, alpha=False)
        if non_color:
            img.colorspace_settings.name = "Non-Color"
        target.image = img
        bpy.ops.object.bake(type=kind, margin=12, use_clear=True, **kw)
        img.filepath_raw = os.path.join(TEX_DIR, name + ".png")
        img.file_format = "PNG"
        img.save()
        log("horneado", name)
        return img

    col = bake("DIFFUSE", "borojo_color", pass_filter={"COLOR"})
    emi = bake("EMIT", "borojo_emision")
    nrm = bake("NORMAL", "borojo_normal", non_color=True)

    # Material final con las texturas
    mat = mats["piel"]
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    t_col = nt.nodes.new("ShaderNodeTexImage")
    t_col.image = col
    t_emi = nt.nodes.new("ShaderNodeTexImage")
    t_emi.image = emi
    t_nrm = nt.nodes.new("ShaderNodeTexImage")
    t_nrm.image = nrm
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t_col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(t_emi.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 3.0
    nt.links.new(t_nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    bpy.data.materials.remove(proc)


def calyx(mats):
    """Corona de hojas y tallo sobre el fruto."""
    bm = bmesh.new()
    top = RADIUS * 0.9 - RADIUS * 0.06
    leaves = 6
    for i in range(leaves):
        a = 2 * math.pi * i / leaves
        dir_ = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-math.sin(a), math.cos(a), 0))
        # Hoja: 5 vértices, curvada hacia abajo sobre el fruto
        base = Vector((0, 0, top)) + dir_ * 0.03
        mid_l = base + dir_ * 0.12 + side * 0.06 + Vector((0, 0, 0.03))
        mid_r = base + dir_ * 0.12 - side * 0.06 + Vector((0, 0, 0.03))
        tip = base + dir_ * 0.24 + Vector((0, 0, -0.03))
        vs = [bm.verts.new(p) for p in (base, mid_l, tip, mid_r)]
        bm.faces.new(vs)
        # (el material sin backface culling se exporta como doubleSided)
    # Tallo
    ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.035,
                                radius2=0.022, depth=0.14)
    bmesh.ops.translate(bm, verts=ret["verts"], vec=Vector((0, 0, top + 0.06)))
    ob = new_object("Caliz", bm)
    ob.data.materials.append(mats["hoja"])
    return ob


def base_ring(mats):
    """Anillo metálico con luz en la base del fruto (toque tecnológico)."""
    bm = bmesh.new()
    z = -RADIUS * 0.9 + 0.035
    ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.19,
                                radius2=0.15, depth=0.06)
    bmesh.ops.translate(bm, verts=ret["verts"], vec=Vector((0, 0, z)))
    for f in bm.faces:
        f.material_index = 0
    # banda de luz
    ret = bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=0.196,
                                radius2=0.186, depth=0.015)
    bmesh.ops.translate(bm, verts=ret["verts"], vec=Vector((0, 0, z)))
    for f in bm.faces:
        if f.material_index == 0 and all(v in ret["verts"] for v in f.verts):
            f.material_index = 1
    ob = new_object("Base", bm)
    ob.data.materials.append(mats["metal"])
    ob.data.materials.append(mats["neon"])
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob


def orbit_ring(name, radius, tilt, mats, nodes=4):
    """Anillo de contención: aro de metal con nodos de luz."""
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.014,
                                     major_segments=48, minor_segments=6)
    ring = bpy.context.active_object
    ring.name = name
    ring.data.materials.append(mats["neon"])
    # Nodos metálicos sobre el aro
    for i in range(nodes):
        a = 2 * math.pi * i / nodes
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.032,
                                             location=(radius * math.cos(a), radius * math.sin(a), 0))
        node = bpy.context.active_object
        node.data.materials.append(mats["metal"])
        node.select_set(True)
    ring.select_set(True)
    bpy.context.view_layer.objects.active = ring
    bpy.ops.object.join()
    ring.rotation_euler = tilt
    bpy.ops.object.transform_apply(rotation=True)
    for p in ring.data.polygons:
        p.use_smooth = True
    return ring


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {
        "piel": material("Borojo_Piel", (0.16, 0.085, 0.045), roughness=0.55),
        "hoja": material("Borojo_Hoja", (0.08, 0.5, 0.2), roughness=0.45,
                         emission=(0.05, 0.6, 0.25), strength=0.4),
        "metal": material("Borojo_Metal", (0.7, 0.74, 0.8), metallic=0.9, roughness=0.25),
        "neon": material("Borojo_Neon", (0.0, 0.85, 1.0), emission=(0.0, 0.9, 1.0), strength=2.5),
    }

    parts = [fruit(mats), calyx(mats), base_ring(mats)]

    # Une fruto, cáliz y base: 1 objeto, una primitiva por material
    for o in bpy.context.scene.objects:
        o.select_set(o in parts)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body = bpy.context.active_object
    body.name = "Borojo_Fruto"

    ring_a = orbit_ring("Anillo_A", 0.66, (math.radians(70), 0, 0), mats)
    ring_b = orbit_ring("Anillo_B", 0.6, (math.radians(70), 0, math.radians(90)), mats, nodes=3)

    root = bpy.data.objects.new("BOROJO_F01", None)
    bpy.context.scene.collection.objects.link(root)
    for o in (body, ring_a, ring_b):
        o.parent = root

    tris = sum(len(p.vertices) - 2 for o in (body, ring_a, ring_b) for p in o.data.polygons)
    log(f"total: {tris} triángulos")
    return root


def preview():
    out = os.path.join(HERE, "preview")
    os.makedirs(out, exist_ok=True)
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Fondo")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.015, 0.025, 1)
    scene.world = world
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = scene.render.resolution_y = 420
    sun = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    for view, loc in (("frente", (0, -2.4, 0.8)), ("arriba", (1.4, -1.4, 1.9))):
        cam.location = loc
        cam.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out, f"borojo_{view}.png")
        bpy.ops.render.render(write_still=True)
    for o in (cam, sun):
        bpy.data.objects.remove(o, do_unlink=True)
    log("vista previa en", out)


def export(root):
    for o in bpy.context.scene.objects:
        o.select_set(o == root or o.parent == root)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_animations=False,
        export_cameras=False,
        export_lights=False,
    )
    os.makedirs(os.path.dirname(PUBLIC_GLB), exist_ok=True)
    with open(OUT_GLB, "rb") as src, open(PUBLIC_GLB, "wb") as dst:
        dst.write(src.read())
    log("exportado", OUT_GLB, f"{os.path.getsize(OUT_GLB) / 1024:.0f} KB")


root = build()
if PREVIEW:
    preview()
export(root)
log("LISTO")
