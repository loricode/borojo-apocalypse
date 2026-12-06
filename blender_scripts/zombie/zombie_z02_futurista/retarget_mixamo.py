"""
Retarget de la animación Mixamo al esqueleto de NEXUS_Z02 y exportación GLB.

    blender -b NEXUS_Z02.blend --python retarget_mixamo.py

El .blend tiene la animación "mixamo.com" sobre el esqueleto de Mixamo
("Armature", 65 huesos mixamorig:*), pero la malla Z02_Nexus va pegada a su
propio esqueleto de 20 huesos. Este script:

  1. Copia la orientación de cada hueso Mixamo al hueso equivalente del Z02,
     corrigiendo la diferencia de pose de reposo (Mixamo en T, Z02 en A).
  2. Copia el movimiento de la cadera escalado a la altura del Z02 y le quita
     el avance neto (el juego ya mueve al zombie): queda "en el sitio" pero
     conserva el balanceo, y el ciclo encaja (último fotograma = primero).
  3. Hornea todo en la acción ACTION_NAME del esqueleto Z02_Rig, guarda el
     .blend y exporta NEXUS_Z02.glb (malla + esqueleto + animación).

Después: npm run models:optimize
"""
import os

import bpy
from mathutils import Matrix, Quaternion, Vector

SRC_ARM = "Armature"
SRC_ACTION = "mixamo.com"
MESH = "Z02_Nexus"
RIG_NAME = "Z02_Rig"
ACTION_NAME = "Z02_Caminar"

# hueso Z02 -> hueso Mixamo (se copia la orientación en el mundo, así que
# Spine/Chest recogen el giro acumulado de Spine+Spine1 / Spine2)
BONE_MAP = {
    "Hips": "Hips",
    "Spine": "Spine1",
    "Chest": "Spine2",
    "Neck": "Neck",
    "Head": "Head",
    "Shoulder_L": "LeftShoulder",
    "UpperArm_L": "LeftArm",
    "Forearm_L": "LeftForeArm",
    "Hand_L": "LeftHand",
    "Shoulder_R": "RightShoulder",
    "UpperArm_R": "RightArm",
    "Forearm_R": "RightForeArm",
    "Hand_R": "RightHand",
    "Thigh_L": "LeftUpLeg",
    "Shin_L": "LeftLeg",
    "Foot_L": "LeftFoot",
    "Thigh_R": "RightUpLeg",
    "Shin_R": "RightLeg",
    "Foot_R": "RightFoot",
}

HERE = os.path.dirname(bpy.data.filepath)
scene = bpy.context.scene
src = bpy.data.objects[SRC_ARM]
body = bpy.data.objects[MESH]
rig = body.find_armature()
rig.name = RIG_NAME
rig.data.name = RIG_NAME

# La acción Mixamo debe mover al esqueleto Mixamo, y el Z02 parte de cero
src.animation_data.action = bpy.data.actions[SRC_ACTION]
if rig.animation_data:
    rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"
    pb.matrix_basis = Matrix.Identity(4)

f_start, f_end = (int(round(v)) for v in bpy.data.actions[SRC_ACTION].frame_range)


def rot(m):
    return m.to_3x3().normalized().to_quaternion()


def src_bone(name):
    return "mixamorig:" + name


# --- Pose de reposo -------------------------------------------------------
rest_t = {b.name: rig.matrix_world @ b.matrix_local for b in rig.data.bones}
rest_s = {b.name: src.matrix_world @ b.matrix_local for b in src.data.bones}

# offset[b]: rotación que, aplicada al hueso Mixamo, da el hueso Z02.
# Se alinea antes la dirección del hueso Z02 (eje Y) con la del Mixamo para
# que la pose en T de Mixamo produzca una pose en T en el Z02.
offset = {}
for t, s in BONE_MAP.items():
    qt = rot(rest_t[t])
    qs = rot(rest_s[src_bone(s)])
    align = (qt @ Vector((0, 1, 0))).rotation_difference(qs @ Vector((0, 1, 0)))
    offset[t] = qs.inverted() @ (align @ qt)

# Rotación de reposo de cada hueso relativa a su padre
rel_rest = {
    b.name: rot(b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else rot(b.matrix_local)
    for b in rig.data.bones
}

# Cadera: escala de altura y avance neto a eliminar
hips_s = src_bone("Hips")
hips_rest_t = rest_t["Hips"].translation.copy()
hips_rest_s = rest_s[hips_s].translation.copy()
k = hips_rest_t.z / hips_rest_s.z


def src_world(frame):
    scene.frame_set(frame)
    return {
        name: src.matrix_world @ src.pose.bones[name].matrix
        for name in [src_bone(s) for s in BONE_MAP.values()]
    }


first = src_world(f_start)[hips_s].translation.copy()
last = src_world(f_end)[hips_s].translation.copy()
drift = last - first
drift.z = 0

# --- Horneado -------------------------------------------------------------
action = bpy.data.actions.get(ACTION_NAME)
if action:
    bpy.data.actions.remove(action)
rig.animation_data_create()
rig.animation_data.action = bpy.data.actions.new(ACTION_NAME)
rig.animation_data.action.use_fake_user = True

order = [b.name for b in rig.data.bones]  # Blender los lista padres primero
prev = {}

for frame in range(f_start, f_end + 1):
    # El último fotograma repite el primero: el ciclo cierra sin salto
    sample = f_start if frame == f_end else frame
    sw = src_world(sample)

    world_q = {}
    for name in order:
        bone = rig.data.bones[name]
        pb = rig.pose.bones[name]
        parent_q = world_q[bone.parent.name] if bone.parent else Quaternion()

        if name in BONE_MAP:
            target_q = rot(sw[src_bone(BONE_MAP[name])]) @ offset[name]
            basis = (parent_q @ rel_rest[name]).inverted() @ target_q
            if name in prev and basis.dot(prev[name]) < 0:
                basis.negate()  # continuidad entre fotogramas
            prev[name] = basis.copy()
            pb.rotation_quaternion = basis
            pb.keyframe_insert("rotation_quaternion", frame=frame)
        else:
            basis = Quaternion()

        world_q[name] = parent_q @ rel_rest[name] @ basis

    # Traslación de la cadera, en el espacio de reposo del hueso
    t = (sample - f_start) / (f_end - f_start)
    pos = sw[hips_s].translation - drift * t
    delta = (pos - hips_rest_s) * k
    hb = rig.pose.bones["Hips"]
    hb.location = rest_t["Hips"].to_3x3().normalized().inverted() @ delta
    hb.keyframe_insert("location", frame=frame)

scene.frame_start, scene.frame_end = f_start, f_end
scene.frame_set(f_start)
bpy.ops.wm.save_mainfile()

# --- Exportación ----------------------------------------------------------
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(
    filepath=os.path.join(HERE, "NEXUS_Z02.glb"),
    export_format="GLB",
    use_selection=True,
    export_yup=True,
    export_animations=True,
    export_animation_mode="ACTIVE_ACTIONS",
    export_force_sampling=True,
    export_frame_range=True,
)

print("================================")
print("RETARGET OK:", ACTION_NAME, f"{f_start}-{f_end}", f"{(f_end - f_start) / scene.render.fps:.2f}s")
print("================================")
