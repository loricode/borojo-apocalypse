import { BufferAttribute, Group, Matrix3, Matrix4, Mesh, Vector3 } from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

/**
 * Fusiona todas las mallas estáticas de un modelo en una malla por material.
 *
 * Los .glb exportados desde Blender traen cientos de objetos sueltos
 * (el mundo tiene 624): cada uno es un draw call y en móvil eso es lo que
 * más baja los FPS. Tras fusionar, el mundo pasa a ~14 draw calls.
 *
 * Las mallas con esqueleto (SkinnedMesh) se ignoran, salvo con
 * { skinned: true }: entonces se hornean en su pose de reposo como mallas
 * estáticas (útil si el modelo trae armadura pero no animaciones).
 * El resultado se cachea por escena, así que puede llamarse en cada render
 * sin coste.
 */
const cache = new WeakMap();

export default function mergeByMaterial(scene, { shadows = false, skinned = false } = {}) {
  if (cache.has(scene)) return cache.get(scene);

  scene.updateMatrixWorld(true);

  const groups = new Map();

  scene.traverse((object) => {
    if (!object.isMesh || (object.isSkinnedMesh && !skinned)) return;

    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material];

    // Una malla con varios materiales se separa en sus grupos
    const parts =
      materials.length === 1
        ? [{ material: materials[0], geometry: object.geometry }]
        : object.geometry.groups.map((g) => ({
            material: materials[g.materialIndex],
            geometry: extractGroup(object.geometry, g)
          }));

    for (const { material, geometry } of parts) {
      const geo = toFloat(geometry.clone());
      if (object.isSkinnedMesh) bakeSkin(geo, object);
      geo.applyMatrix4(object.matrixWorld);
      geo.deleteAttribute("skinIndex");
      geo.deleteAttribute("skinWeight");
      if (!groups.has(material)) groups.set(material, []);
      groups.get(material).push(geo);
    }
  });

  const result = new Group();

  for (const [material, geometries] of groups) {
    const merged = mergeGeometries(normalize(geometries), false);

    if (!merged) {
      console.warn("mergeByMaterial: no se pudo fusionar", material.name);
      continue;
    }

    merged.computeBoundingSphere();

    const mesh = new Mesh(merged, material);
    mesh.name = `merged_${material.name}`;
    mesh.castShadow = shadows;
    mesh.receiveShadow = shadows;
    mesh.matrixAutoUpdate = false;
    result.add(mesh);
  }

  geometriesDispose(groups);
  cache.set(scene, result);
  return result;
}

// Los .glb comprimidos (KHR_mesh_quantization) guardan posiciones y normales
// como enteros normalizados. Hay que pasarlos a float antes de transformarlos
// a coordenadas de mundo: si no, los valores fuera de [-1, 1] se recortan.
function toFloat(geometry) {
  for (const name of Object.keys(geometry.attributes)) {
    const attr = geometry.attributes[name];
    if (attr.array instanceof Float32Array && !attr.isInterleavedBufferAttribute) continue;

    const { count, itemSize } = attr;
    const out = new Float32Array(count * itemSize);
    for (let i = 0; i < count; i++) {
      out[i * itemSize] = attr.getX(i);
      if (itemSize > 1) out[i * itemSize + 1] = attr.getY(i);
      if (itemSize > 2) out[i * itemSize + 2] = attr.getZ(i);
      if (itemSize > 3) out[i * itemSize + 3] = attr.getW(i);
    }
    geometry.setAttribute(name, new BufferAttribute(out, itemSize));
  }
  return geometry;
}

// Aplica el esqueleto (en su pose actual) a posiciones y normales, igual que
// lo haría el shader. Necesario también en reposo: la cuantización de los .glb
// comprimidos se compensa en las matrices de bind, no en el nodo.
function bakeSkin(geometry, mesh) {
  const { bones, boneInverses } = mesh.skeleton;
  const boneMatrices = bones.map((bone, i) =>
    new Matrix4().multiplyMatrices(bone.matrixWorld, boneInverses[i])
  );

  const pos = geometry.attributes.position;
  const nor = geometry.attributes.normal;
  const skinIndex = geometry.attributes.skinIndex;
  const skinWeight = geometry.attributes.skinWeight;

  const m = new Matrix4();
  const tmp = new Matrix4();
  const normalMatrix = new Matrix3();
  const v = new Vector3();

  for (let i = 0; i < pos.count; i++) {
    // M = bindMatrixInverse * Σ wᵢ · boneMatrixᵢ * bindMatrix
    m.set(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    for (let k = 0; k < 4; k++) {
      const w = skinWeight.getComponent(i, k);
      if (w === 0) continue;
      const src = boneMatrices[skinIndex.getComponent(i, k)].elements;
      const dst = m.elements;
      for (let e = 0; e < 16; e++) dst[e] += src[e] * w;
    }
    tmp.multiplyMatrices(mesh.bindMatrixInverse, m).multiply(mesh.bindMatrix);

    v.fromBufferAttribute(pos, i).applyMatrix4(tmp);
    pos.setXYZ(i, v.x, v.y, v.z);

    if (nor) {
      normalMatrix.getNormalMatrix(tmp);
      v.fromBufferAttribute(nor, i).applyMatrix3(normalMatrix).normalize();
      nor.setXYZ(i, v.x, v.y, v.z);
    }
  }
}

// Todas las geometrías deben tener los mismos atributos e índices
function normalize(geometries) {
  const common = Object.keys(geometries[0].attributes).filter((name) =>
    geometries.every((g) => g.attributes[name])
  );

  const indexed = geometries.some((g) => g.index);

  return geometries.map((g) => {
    for (const name of Object.keys(g.attributes)) {
      if (!common.includes(name)) g.deleteAttribute(name);
    }
    g.morphAttributes = {};
    return indexed && !g.index ? toIndexed(g) : g;
  });
}

function toIndexed(geometry) {
  const count = geometry.attributes.position.count;
  geometry.setIndex(Array.from({ length: count }, (_, i) => i));
  return geometry;
}

function extractGroup(geometry, group) {
  const part = geometry.clone();
  const index = geometry.index;
  if (index) {
    part.setIndex(
      Array.from(index.array.slice(group.start, group.start + group.count))
    );
  }
  part.clearGroups();
  return part;
}

// Las geometrías temporales ya están copiadas en la fusionada
function geometriesDispose(groups) {
  for (const list of groups.values()) {
    for (const g of list) g.dispose();
  }
}
