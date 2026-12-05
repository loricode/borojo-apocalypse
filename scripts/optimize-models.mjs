/**
 * Comprime los modelos del juego con glTF-Transform.
 *
 *   npm run models:optimize
 *
 * Lee los .glb fuente (sin comprimir) que exportan los scripts de Blender en
 * blender_scripts/ y escribe la versión comprimida en public/models/.
 *
 *  - Geometría: Meshopt (EXT_meshopt_compression). drei/useGLTF trae el
 *    decodificador incluido: no hace falta cargar nada desde un CDN.
 *  - Texturas: WebP, máximo 1024 px.
 *  - Se desactivan join / instance / flatten / palette / simplify:
 *      join y flatten unirían o moverían los anillos del borojó (giran por nombre),
 *      instance chocaría con mergeByMaterial,
 *      simplify deformaría al corredor (ya se reduce en Blender).
 *
 * Importante: los scripts de Blender copian el .glb SIN comprimir a
 * public/models/; después de regenerar un modelo hay que volver a ejecutar esto.
 */
import { execFileSync } from "node:child_process";
import { statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");

// [fuente, opciones extra]
const MODELS = [
  ["blender_scripts/corredor/RUNNER_F01.glb"],
  ["blender_scripts/BIOHAZARD_WORLD_V3/BIOHAZARD_WORLD_V3_OPT.glb"],
  ["blender_scripts/zombie/zombie_z02_futurista/NEXUS_Z02.glb"],
  // El borojó ocupa poco en pantalla: 512 px de textura bastan
  ["blender_scripts/borojo/BOROJO_F01.glb", ["--texture-size", "512"]]
];

const FLAGS = [
  "--compress", "meshopt",
  "--texture-compress", "webp",
  "--texture-size", "1024",
  "--join", "false",
  "--instance", "false",
  "--flatten", "false",
  "--palette", "false",
  "--simplify", "false"
];

const kb = (f) => Math.round(statSync(f).size / 1024);
let before = 0;
let after = 0;

for (const [rel, extra = []] of MODELS) {
  const src = join(ROOT, rel);
  const out = join(ROOT, "public", "models", rel.split("/").pop());

  execFileSync(
    process.execPath,
    [join(ROOT, "node_modules", "@gltf-transform", "cli", "bin", "cli.js"), "optimize", src, out, ...FLAGS, ...extra],
    { stdio: "ignore" }
  );

  before += kb(src);
  after += kb(out);
  console.log(`${rel.split("/").pop().padEnd(28)} ${String(kb(src)).padStart(5)} KB -> ${String(kb(out)).padStart(5)} KB`);
}

console.log(`${"TOTAL".padEnd(28)} ${String(before).padStart(5)} KB -> ${String(after).padStart(5)} KB`);
