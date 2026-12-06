import { BufferAttribute, Group, Mesh } from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

/**
 * Fusiona todas las mallas estáticas de un modelo en una malla por material.
 *
 * Los .glb exportados desde Blender traen cientos de objetos sueltos
 * (el mundo tiene 624): cada uno es un draw call y en móvil eso es lo que
 * más baja los FPS. Tras fusionar, el mundo pasa a ~14 draw calls.
 *
 * Las mallas con esqueleto (SkinnedMesh) se ignoran. El resultado se cachea
 * por escena, así que puede llamarse en cada render sin coste.
 */
const cache = new WeakMap();

export default function mergeByMaterial(scene, { shadows = false } = {}) {
  if (cache.has(scene)) return cache.get(scene);

  scene.updateMatrixWorld(true);

  const groups = new Map();

  scene.traverse((object) => {
    if (!object.isMesh || object.isSkinnedMesh) return;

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
      const geo = toFloat(geometry.clone()).applyMatrix4(object.matrixWorld);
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
