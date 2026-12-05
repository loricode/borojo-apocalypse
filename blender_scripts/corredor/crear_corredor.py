"""
BOROJO APOCALYPSE - Corredor futurista RUNNER_F01
=================================================

Toma el humano MPFB con rig "game engine" (huesos mixamorig:*) de
CinematicCharacterGenerator, lo prepara para el juego y le crea por código
un ciclo de carrera en bucle. No depende de Mixamo.

Pasos:
  1. Borra todo lo que no es el humano (rig Mixamo "Armature", Beta_*, cámara...).
  2. Quita shape keys, aplica la máscara de helpers y reduce la malla (~9k tris).
  3. Deja solo los grupos de vértices que deforman (máx. 4 huesos por vértice).
  4. Traje oscuro + casco con visor, mochila y bandas luminosas pegadas a huesos.
  5. Genera la acción "Run" (20 fotogramas a 30 fps, bucle perfecto) e "Idle".
  6. Guarda RUNNER_F01.blend y exporta RUNNER_F01.glb.

Uso (PowerShell o Git Bash):
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b ^
      "C:\\src\\videojuegos\\CinematicCharacterGenerator\\assets\\base_meshes\\mpfb\\Human_PreRig.blend" ^
      --python blender_scripts\\corredor\\crear_corredor.py -- [--preview]

  --preview  además renderiza unas imágenes del ciclo en blender_scripts/corredor/preview/
"""

import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT_BLEND = os.path.join(HERE, "RUNNER_F01.blend")
OUT_GLB = os.path.join(HERE, "RUNNER_F01.glb")
PUBLIC_GLB = os.path.join(PROJECT, "public", "models", "RUNNER_F01.glb")

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS

TARGET_TRIS = 9000
RUN_FRAMES = 20          # 20 fotogramas a 30 fps = 0.67 s por zancada doble
IDLE_FRAMES = 60

P = "mixamorig:"


def log(*a):
    print("[corredor]", *a)


# ---------------------------------------------------------------------------
# 1. Limpieza de escena
# ---------------------------------------------------------------------------

def clean_scene():
    body = bpy.data.objects["Human"]
    rig = bpy.data.objects["Human.rig"]
    for ob in list(bpy.data.objects):
        if ob not in (body, rig):
            bpy.data.objects.remove(ob, do_unlink=True)
    # Acciones vacías importadas de Mixamo (0 keyframes)
    for act in list(bpy.data.actions):
        bpy.data.actions.remove(act)
    if rig.animation_data:
        rig.animation_data.action = None
    body.name = "Runner_Body"
    rig.name = "Runner_Rig"
    rig.data.name = "Runner_Rig"
    return body, rig


def activate(ob):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)


# ---------------------------------------------------------------------------
# 2. Malla ligera para móvil
# ---------------------------------------------------------------------------

def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def prepare_mesh(body, rig):
    activate(body)
    bpy.ops.object.mode_set(mode="OBJECT")

    if body.data.shape_keys:
        bpy.ops.object.shape_key_remove(all=True, apply_mix=True)

    # Aplicar la máscara "Hide helpers" (deja solo el cuerpo)
    for mod in list(body.modifiers):
        if mod.type == "MASK":
            bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
            bpy.ops.object.modifier_apply(modifier=mod.name)

    before = tri_count(body)
    dec = body.modifiers.new("Decimate", "DECIMATE")
    dec.ratio = min(1.0, TARGET_TRIS / max(1, before))
    dec.use_collapse_triangulate = True
    bpy.ops.object.modifier_move_to_index(modifier=dec.name, index=0)
    bpy.ops.object.modifier_apply(modifier=dec.name)
    log(f"triángulos {before} -> {tri_count(body)}")

    # Solo grupos que corresponden a huesos que deforman
    deform = {b.name for b in rig.data.bones if b.use_deform}
    for vg in list(body.vertex_groups):
        if vg.name not in deform:
            body.vertex_groups.remove(vg)
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=0.01)

    for p in body.data.polygons:
        p.use_smooth = True


# ---------------------------------------------------------------------------
# 3. Materiales y accesorios futuristas
# ---------------------------------------------------------------------------

def make_material(name, color, metallic=0.0, roughness=0.5, emission=None, strength=0.0):
    mat = bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    mat.diffuse_color = (*(emission or color), 1.0)   # color en vista previa
    return mat


def bone_world(rig, name):
    b = rig.data.bones[name]
    return rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local


def group_bounds(body, group_names, min_w=0.5):
    idx = {body.vertex_groups[g].index for g in group_names if g in body.vertex_groups}
    pts = [body.matrix_world @ v.co for v in body.data.vertices
           if any(g.group in idx and g.weight >= min_w for g in v.groups)]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def parent_to_bone(ob, rig, bone):
    mw = ob.matrix_world.copy()
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    ob.matrix_world = mw


def add_prop(name, mesh_op, location, scale, material, rig, bone, rotation=(0, 0, 0)):
    mesh_op(location=location, rotation=rotation)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(material)
    parent_to_bone(ob, rig, bone)
    return ob


def limb_radius(body, rig, bone, pct=0.75):
    """Radio aproximado del miembro alrededor del hueso (en reposo)."""
    head, tail = bone_world(rig, bone)
    axis = (tail - head).normalized()
    gi = body.vertex_groups[bone].index
    dists = []
    for v in body.data.vertices:
        if any(g.group == gi and g.weight >= 0.6 for g in v.groups):
            co = body.matrix_world @ v.co
            rel = co - head
            dists.append((rel - axis * rel.dot(axis)).length)
    dists.sort()
    return dists[int(len(dists) * pct)] if dists else 0.04


def sleeve(name, body, rig, bone, t0, t1, scale, material, verts=12, flat=1.0):
    """Cilindro de armadura que envuelve un tramo del hueso (t0..t1)."""
    bone = P + bone
    h, tl = bone_world(rig, bone)
    d = tl - h
    r = limb_radius(body, rig, bone) * scale
    rot_e = d.to_track_quat("Z", "Y").to_euler()
    return add_prop(name,
                    lambda **k: bpy.ops.mesh.primitive_cylinder_add(
                        vertices=verts, radius=1, depth=1, **k),
                    h + d * ((t0 + t1) / 2), (r, r * flat, d.length * (t1 - t0)),
                    material, rig, bone, rotation=rot_e)


def ring(name, body, rig, bone, z, max_x, scale, thickness, material, y_shift=0.0):
    """Anillo (cinturón, collar) ajustado a la sección del cuerpo a la altura z."""
    pts = [body.matrix_world @ v.co for v in body.data.vertices]
    sec = [q for q in pts if abs(q.z - z) < 0.015 and abs(q.x) < max_x]
    lo_x, hi_x = min(q.x for q in sec), max(q.x for q in sec)
    lo_y, hi_y = min(q.y for q in sec), max(q.y for q in sec)
    c = Vector(((lo_x + hi_x) / 2, (lo_y + hi_y) / 2 + y_shift, z))
    rx, ry = (hi_x - lo_x) / 2 * scale, (hi_y - lo_y) / 2 * scale
    return add_prop(name,
                    lambda **k: bpy.ops.mesh.primitive_torus_add(
                        major_radius=1, minor_radius=thickness,
                        major_segments=20, minor_segments=6, **k),
                    c, (rx, ry, rx), material, rig, P + bone)


def box(name, center, size, material, rig, bone, bevel=0.25):
    """Placa de armadura: cubo con bordes redondeados."""
    ob = add_prop(name, lambda **k: bpy.ops.mesh.primitive_cube_add(size=1, **k),
                  center, size, material, rig, P + bone)
    if bevel:
        mod = ob.modifiers.new("Bevel", "BEVEL")
        mod.width = min(size) * bevel
        mod.segments = 2
        activate(ob)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob


def dress(body, rig):
    suit = make_material("Traje", (0.05, 0.07, 0.11), metallic=0.45, roughness=0.42)
    panel = make_material("Traje_Panel", (0.1, 0.16, 0.24), metallic=0.5, roughness=0.35)
    armor = make_material("Blindaje", (0.62, 0.66, 0.72), metallic=0.8, roughness=0.28)
    dark = make_material("Blindaje_Oscuro", (0.07, 0.08, 0.1), metallic=0.9, roughness=0.3)
    neon = make_material("Neon", (0.0, 0.85, 1.0), emission=(0.0, 0.9, 1.0), strength=2.0)
    visor = make_material("Visor", (0.0, 0.55, 0.75), metallic=0.3, roughness=0.08,
                          emission=(0.0, 0.8, 1.0), strength=1.5)

    # Traje en dos tonos: paneles más claros en brazos y muslos
    body.data.materials.clear()
    body.data.materials.append(suit)
    body.data.materials.append(panel)
    panel_bones = {body.vertex_groups[P + b].index
                   for b in ("LeftArm", "RightArm", "LeftUpLeg", "RightUpLeg")
                   if P + b in body.vertex_groups}
    for poly in body.data.polygons:
        best, best_w = None, 0.0
        for vi in poly.vertices:
            for g in body.data.vertices[vi].groups:
                if g.weight > best_w:
                    best, best_w = g.group, g.weight
        poly.material_index = 1 if best in panel_bones else 0

    # --- Cabeza: casco, visor y aleta ---
    lo, hi = group_bounds(body, [P + "Head", P + "Jaw", P + "LeftEye", P + "RightEye"])
    center = (lo + hi) / 2
    size = hi - lo
    add_prop("Casco", lambda **k: bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, **k),
             center + Vector((0, 0.005, 0.012)),
             (size.x * 0.62, size.y * 0.6, size.z * 0.6), dark, rig, P + "Head")
    add_prop("Visor", lambda **k: bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, **k),
             center + Vector((0, -size.y * 0.22, size.z * 0.05)),
             (size.x * 0.52, size.y * 0.42, size.z * 0.2), visor, rig, P + "Head")
    box("Casco_Aleta", center + Vector((0, size.y * 0.1, size.z * 0.55)),
        (0.025, size.y * 0.75, 0.05), armor, rig, "Head")
    for sx in (-1, 1):
        add_prop(f"Casco_Oreja_{sx}",
                 lambda **k: bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=1, depth=1, **k),
                 center + Vector((sx * size.x * 0.6, 0.0, 0.0)), (0.035, 0.035, 0.03),
                 neon, rig, P + "Head", rotation=(0, math.pi / 2, 0))

    # --- Torso: peto, espaldar con mochila, collar y cinturón ---
    tlo, thi = group_bounds(body, [P + "Spine2", P + "LeftBreast", P + "RightBreast"], 0.4)
    chest_z = (tlo.z + thi.z) / 2
    # Peto curvo: esfera aplanada medio hundida en el pecho
    add_prop("Peto", lambda **k: bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, **k),
             Vector((0, tlo.y + 0.06, chest_z + 0.01)),
             ((thi.x - tlo.x) * 0.46, 0.085, (thi.z - tlo.z) * 0.42), armor, rig, P + "Spine2")
    add_prop("Peto_Luz", lambda **k: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, **k),
             Vector((0, tlo.y - 0.022, chest_z - 0.005)),
             (0.022, 0.01, 0.022), neon, rig, P + "Spine2")

    s_head, _ = bone_world(rig, P + "Spine2")
    _, back = group_bounds(body, [P + "Spine2"])
    back_y = back.y - 0.015
    box("Mochila", Vector((0, back_y + 0.04, s_head.z)), (0.22, 0.08, 0.28), dark, rig, "Spine2")
    for sx in (-1, 1):
        box(f"Mochila_Luz_{sx}", Vector((sx * 0.06, back_y + 0.082, s_head.z)),
            (0.02, 0.01, 0.2), neon, rig, "Spine2", bevel=0)

    neck_h, _ = bone_world(rig, P + "Neck")
    ring("Collar", body, rig, "Neck", neck_h.z + 0.01, 0.09, 1.25, 0.18, dark)
    hips_h, _ = bone_world(rig, P + "Hips")
    belt = ring("Cinturon", body, rig, "Hips", hips_h.z + 0.05, 0.2, 1.06, 0.12, dark)
    belt_c = belt.matrix_world.translation
    box("Hebilla", Vector((0, belt_c.y - belt.dimensions.y / 2, belt_c.z)), (0.07, 0.02, 0.04),
        neon, rig, "Hips", bevel=0)

    for side, sx in (("Left", 1), ("Right", -1)):
        # Hombreras
        h, _ = bone_world(rig, P + side + "Arm")
        add_prop(f"Hombrera_{side}",
                 lambda **k: bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=7, **k),
                 h + Vector((sx * 0.02, 0, 0.025)), (0.075, 0.07, 0.05), armor, rig, P + side + "Arm")

        # Guantelete en el antebrazo, con anillo de luz en la muñeca
        sleeve(f"Guantelete_{side}", body, rig, side + "ForeArm", 0.35, 0.95, 1.3, armor)
        sleeve(f"Guantelete_Luz_{side}", body, rig, side + "ForeArm", 0.9, 0.97, 1.4, neon)
        # Guante: cubre la palma
        glo, ghi = group_bounds(body, [P + side + "Hand"], 0.6)
        add_prop(f"Guante_{side}",
                 lambda **k: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, **k),
                 (glo + ghi) / 2, ((ghi - glo) * 0.62)[:], dark, rig, P + side + "Hand")

        # Muslera, rodillera y espinillera
        sleeve(f"Muslera_{side}", body, rig, side + "UpLeg", 0.3, 0.7, 1.1, dark, flat=0.95)
        knee, _ = bone_world(rig, P + side + "Leg")
        kr = limb_radius(body, rig, P + side + "Leg")
        add_prop(f"Rodillera_{side}",
                 lambda **k: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, **k),
                 knee + Vector((0, -kr * 0.9, 0.01)), (0.055, 0.035, 0.06), armor, rig, P + side + "Leg")
        sleeve(f"Espinillera_{side}", body, rig, side + "Leg", 0.15, 0.8, 1.2, armor)
        sleeve(f"Espinillera_Luz_{side}", body, rig, side + "Leg", 0.12, 0.17, 1.3, neon)

        # Bota: envuelve pie y dedos, suela luminosa
        flo, fhi = group_bounds(body, [P + side + "Foot", P + side + "ToeBase"], 0.3)
        fc, fs = (flo + fhi) / 2, fhi - flo
        box(f"Bota_{side}", fc + Vector((0, 0, 0.01)),
            (fs.x * 1.2, fs.y * 1.08, fs.z * 1.1 + 0.02), dark, rig, side + "Foot", bevel=0.3)
        box(f"Bota_Suela_{side}", Vector((fc.x, fc.y, flo.z - 0.002)),
            (fs.x * 1.22, fs.y * 1.1, 0.014), neon, rig, side + "Foot", bevel=0)


def merge_props(body, rig):
    """Une los accesorios al cuerpo con peso 1.0 a su hueso.

    Pegados a huesos serían una malla (y un draw call) por pieza; unidos,
    todo el personaje queda en una malla con una primitiva por material.
    """
    props = [o for o in bpy.data.objects if o.parent == rig and o.parent_type == "BONE"]
    for ob in props:
        bone = ob.parent_bone
        mw = ob.matrix_world.copy()
        ob.parent = None
        ob.matrix_world = mw
        activate(ob)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        vg = ob.vertex_groups.new(name=bone)
        vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    for o in bpy.context.scene.objects:
        o.select_set(o in props or o == body)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    log(f"{len(props)} accesorios unidos al cuerpo: {tri_count(body)} triángulos, "
        f"{len(body.data.materials)} materiales")


# ---------------------------------------------------------------------------
# 4. Animación procedural
# ---------------------------------------------------------------------------
#
# Convención del espacio del armature (el personaje mira hacia -Y, +X es su
# izquierda, Z arriba). Rotación positiva sobre X lleva la punta del hueso
# hacia atrás (+Y). Cada rotación se escribe en ese espacio y se convierte al
# espacio local del hueso en reposo, así el script no depende de los ejes
# locales del rig.

X = Vector((1, 0, 0))
Y = Vector((0, 1, 0))
Z = Vector((0, 0, 1))


def rot(axis, angle):
    return Quaternion(axis, angle)


def to_local(rig, bone, q_arm):
    r = rig.data.bones[bone].matrix_local.to_3x3().to_4x4()
    return (r.inverted() @ q_arm.to_matrix().to_4x4() @ r).to_quaternion()


def loc_local(rig, bone, v_arm):
    r = rig.data.bones[bone].matrix_local.to_3x3()
    return r.inverted() @ v_arm


def run_pose(t):
    """t en [0,1). Devuelve {hueso: (Quaternion en espacio armature, offset)}."""
    p = 2 * math.pi * t
    pose = {}

    def leg(side, ph):
        s, c = math.sin(ph), math.cos(ph)
        thigh = -0.3 - 0.72 * s                       # adelante = negativo
        knee = 0.25 + 1.45 * max(0.0, c) ** 1.4 + 0.25 * max(0.0, -s)
        foot = -0.25 + 0.55 * max(0.0, -s) - 0.2 * max(0.0, c)
        pose[P + side + "UpLeg"] = rot(X, thigh)
        pose[P + side + "Leg"] = rot(X, knee)
        pose[P + side + "Foot"] = rot(X, foot)

    def arm(side, ph, sign):
        s = math.sin(ph)
        lower = rot(Y, sign * 0.72)                   # bajar del A-pose, codos separados
        swing = rot(X, 0.1 + 0.7 * s)
        pose[P + side + "Arm"] = swing @ lower
        pose[P + side + "ForeArm"] = rot(X, -(1.25 + 0.3 * s)) @ rot(Y, sign * 0.2)

    leg("Left", p)
    leg("Right", p + math.pi)
    # Brazo contrario a la pierna del mismo lado
    arm("Left", p + math.pi, 1)
    arm("Right", p, -1)

    s = math.sin(p)
    pose[P + "Hips"] = (rot(Z, -0.14 * s) @ rot(Y, 0.04 * math.cos(p)) @ rot(X, 0.12),
                        Vector((0, 0, -0.03 + 0.035 * math.cos(2 * p))))
    pose[P + "Spine"] = rot(X, 0.06)
    pose[P + "Spine1"] = rot(Z, 0.09 * s) @ rot(X, 0.06)
    pose[P + "Spine2"] = rot(Z, 0.09 * s) @ rot(X, 0.04)
    pose[P + "Neck"] = rot(Z, -0.02 * s) @ rot(X, -0.1)
    pose[P + "Head"] = rot(X, -0.08)
    return pose


def idle_pose(t):
    p = 2 * math.pi * t
    pose = {}
    for side, sign in (("Left", 1), ("Right", -1)):
        pose[P + side + "Arm"] = rot(Y, sign * 1.05) @ rot(X, -0.05)
        pose[P + side + "ForeArm"] = rot(X, -0.35)
    pose[P + "Spine1"] = rot(X, -0.015 * math.sin(p))
    pose[P + "Hips"] = (rot(X, 0.0), Vector((0, 0, -0.005 + 0.005 * math.sin(p))))
    return pose


def fist(rig):
    """Cierra un poco los dedos (rotación sobre el eje X local del hueso)."""
    q = {}
    for b in rig.data.bones:
        n = b.name
        if any(f in n for f in ("Index", "Middle", "Ring", "Pinky")):
            q[n] = Quaternion((1, 0, 0), 0.9)
        elif "Thumb" in n:
            q[n] = Quaternion((1, 0, 0), 0.35)
    return q


def bake_action(rig, name, frames, pose_fn):
    rig.animation_data_create()
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    rig.animation_data.action = action
    fingers = fist(rig)

    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"

    for f in range(frames + 1):                     # el último = el primero (bucle)
        t = (f % frames) / frames
        pose = pose_fn(t)
        for pb in rig.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        for bone, val in pose.items():
            if bone not in rig.pose.bones:
                continue
            q, off = (val if isinstance(val, tuple) else (val, None))
            pb = rig.pose.bones[bone]
            pb.rotation_quaternion = to_local(rig, bone, q)
            if off is not None:
                pb.location = loc_local(rig, bone, off)
        for bone, q in fingers.items():
            rig.pose.bones[bone].rotation_quaternion = q
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=f + 1, group=pb.name)
            if pb.name == P + "Hips":
                pb.keyframe_insert("location", frame=f + 1, group=pb.name)

    log(f"acción {name}: {frames} fotogramas")
    return action


def animate(rig):
    scene = bpy.context.scene
    scene.render.fps = 30
    idle = bake_action(rig, "Idle", IDLE_FRAMES, idle_pose)
    run = bake_action(rig, "Run", RUN_FRAMES, run_pose)
    # Ambas acciones como pistas NLA para que el exportador las incluya
    for act in (idle, run):
        track = rig.animation_data.nla_tracks.new()
        track.name = act.name
        track.strips.new(act.name, 1, act)
    # Blender crea "[Action Stash]" al cambiar de acción: no debe exportarse
    for track in list(rig.animation_data.nla_tracks):
        if track.name.startswith("[Action Stash]"):
            rig.animation_data.nla_tracks.remove(track)
    for track in rig.animation_data.nla_tracks:
        track.mute = track.name != "Run"          # la vista previa solo muestra Run
    rig.animation_data.action = None
    scene.frame_start, scene.frame_end = 1, RUN_FRAMES


# ---------------------------------------------------------------------------
# 5. Vista previa y exportación
# ---------------------------------------------------------------------------

def preview():
    out = os.path.join(HERE, "preview")
    os.makedirs(out, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.render.resolution_x, scene.render.resolution_y = 360, 480
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    for view, loc in (("lado", (4.2, 0, 1.0)), ("frente", (1.2, -4, 1.1)),
                      ("espalda", (0.0, 4.2, 2.2))):
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.9)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        for f in (1, 6, 11, 16):
            scene.frame_set(f)
            scene.render.filepath = os.path.join(out, f"{view}_{f:02d}.png")
            bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    log("vista previa en", out)


def export(rig):
    for o in bpy.context.scene.objects:
        o.select_set(o == rig or o.parent == rig)
    bpy.context.view_layer.objects.active = rig
    for track in rig.animation_data.nla_tracks:
        track.mute = False
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_skins=True,
        export_morph=False,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
        export_force_sampling=True,
        export_optimize_animation_size=True,
        export_def_bones=True,
        export_cameras=False,
        export_lights=False,
    )
    os.makedirs(os.path.dirname(PUBLIC_GLB), exist_ok=True)
    with open(OUT_GLB, "rb") as src, open(PUBLIC_GLB, "wb") as dst:
        dst.write(src.read())
    log("exportado", OUT_GLB, f"{os.path.getsize(OUT_GLB) / 1024:.0f} KB")
    log("copiado a", PUBLIC_GLB)


def main():
    body, rig = clean_scene()
    prepare_mesh(body, rig)
    dress(body, rig)
    merge_props(body, rig)
    animate(rig)
    if PREVIEW:
        preview()
    export(rig)
    log("LISTO")


main()
