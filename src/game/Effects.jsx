import { useEffect, useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import {
  AdditiveBlending,
  Color,
  DoubleSide,
  DynamicDrawUsage,
  IcosahedronGeometry,
  Matrix4,
  MeshBasicMaterial
} from "three";

/**
 * Efectos de impacto: explosión + sangre verde + manchas en el suelo.
 *
 * Pensado para móvil:
 *  - sin luces (todo MeshBasicMaterial, el brillo es mezcla aditiva);
 *  - gotas y chispas en InstancedMesh (1 draw call por tipo para cientos);
 *  - explosiones y manchas recicladas de un pool fijo (nada se crea al jugar).
 *
 * Uso: controls.current.effects.explode(x, y, z)
 */

const GRAVITY = 14;
const EXPLOSION_POOL = 4;
const EXPLOSION_TIME = 1.2;
const SPLAT_POOL = 14;
const SPLAT_LIFE = 4;
const BLOOD_MAX = 220;
const SPARK_MAX = 120;
const GROUND_Y = 0.02;

const sphere = new IcosahedronGeometry(1, 1);
const tmp = new Matrix4();
const hidden = new Matrix4().makeScale(0, 0, 0);

// ---------------------------------------------------------------------------
// Partículas (gotas de sangre y chispas)
// ---------------------------------------------------------------------------

function createParticles(max) {
  return {
    max,
    next: 0,
    pos: new Float32Array(max * 3),
    vel: new Float32Array(max * 3),
    life: new Float32Array(max),
    maxLife: new Float32Array(max),
    size: new Float32Array(max),
    stuck: new Uint8Array(max)
  };
}

// k agranda el estallido (velocidad); sizeK el tamaño de cada partícula
function emit(p, mesh, count, x, y, z, make, k = 1, sizeK = k) {
  for (let n = 0; n < count; n++) {
    const i = p.next;
    p.next = (p.next + 1) % p.max;
    const o = make();
    p.pos.set([x, y, z], i * 3);
    const kv = Math.sqrt(k);
    p.vel.set([o.vel[0] * kv, o.vel[1] * kv, o.vel[2] * kv], i * 3);
    p.life[i] = p.maxLife[i] = o.life;
    p.size[i] = o.size * sizeK;
    p.stuck[i] = 0;
    if (o.color && mesh.instanceColor) mesh.setColorAt(i, o.color);
  }
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
}

function updateParticles(p, mesh, delta, scroll, { sticky, gravity }) {
  for (let i = 0; i < p.max; i++) {
    if (p.life[i] <= 0) continue;

    p.life[i] -= delta;
    const k = i * 3;

    if (p.life[i] <= 0) {
      mesh.setMatrixAt(i, hidden);
      continue;
    }

    if (!p.stuck[i]) {
      p.vel[k + 1] -= gravity * delta;
      p.pos[k] += p.vel[k] * delta;
      p.pos[k + 1] += p.vel[k + 1] * delta;
      p.pos[k + 2] += p.vel[k + 2] * delta;

      if (p.pos[k + 1] <= GROUND_Y) {
        if (sticky) {
          // La gota se aplasta contra el asfalto
          p.stuck[i] = 1;
          p.pos[k + 1] = GROUND_Y;
        } else {
          p.life[i] = 0;
          mesh.setMatrixAt(i, hidden);
          continue;
        }
      }
    }

    // El suelo se desplaza hacia el jugador
    p.pos[k + 2] += scroll;

    const t = p.life[i] / p.maxLife[i];
    const s = p.size[i] * (p.stuck[i] ? Math.min(1, t * 2.5) : 0.4 + 0.6 * t);

    if (p.stuck[i]) {
      tmp.makeScale(s * 1.8, s * 0.2, s * 1.8);
    } else {
      tmp.makeScale(s, s, s);
    }
    tmp.setPosition(p.pos[k], p.pos[k + 1], p.pos[k + 2]);
    mesh.setMatrixAt(i, tmp);
  }
  mesh.instanceMatrix.needsUpdate = true;
}

const rand = (a, b) => a + Math.random() * (b - a);

const BLOOD_COLORS = ["#3dff1a", "#7dff3a", "#22c414", "#a6ff4d", "#159c0c"].map(
  (c) => new Color(c)
);
const SPARK_COLORS = ["#ffd36b", "#ff8a1f", "#fff3c4", "#ff5a1a"].map((c) => new Color(c));

const bloodDrop = () => ({
  // Salpica hacia arriba y algo hacia atrás (el misil viene de delante)
  vel: [rand(-4, 4), rand(2.5, 7.5), rand(-5, 2)],
  life: rand(1.6, 2.6),
  size: rand(0.022, 0.06),
  color: BLOOD_COLORS[(Math.random() * BLOOD_COLORS.length) | 0]
});

const spark = () => {
  const a = Math.random() * Math.PI * 2;
  const speed = rand(4, 10);
  return {
    vel: [Math.cos(a) * speed, rand(1, 8), Math.sin(a) * speed],
    life: rand(0.25, 0.55),
    size: rand(0.03, 0.07),
    color: SPARK_COLORS[(Math.random() * SPARK_COLORS.length) | 0]
  };
};

// ---------------------------------------------------------------------------
// Explosión (destello, fuego, nube tóxica, onda y humo)
// ---------------------------------------------------------------------------

const additive = (color) =>
  new MeshBasicMaterial({
    color,
    transparent: true,
    blending: AdditiveBlending,
    depthWrite: false,
    toneMapped: false
  });

function Explosion({ slot }) {
  const mats = useMemo(
    () => ({
      core: additive("#fff2b0"),
      fire: additive("#ff6a00"),
      toxic: additive("#6cff2e"),
      ring: new MeshBasicMaterial({
        color: "#9dff3a",
        transparent: true,
        depthWrite: false,
        side: DoubleSide,
        toneMapped: false
      }),
      smoke: new MeshBasicMaterial({
        color: "#28331f",
        transparent: true,
        depthWrite: false
      })
    }),
    []
  );

  const core = useRef();
  const fire = useRef();
  const toxic = useRef();
  const ring = useRef();
  const smoke = useRef();

  useFrame((_, delta) => {
    const g = slot.node;
    if (!g || !slot.active) return;

    slot.t += delta;
    g.position.z += slot.scroll * delta;
    const t = slot.t;
    const p = {
      core: core.current,
      fire: fire.current,
      toxic: toxic.current,
      ring: ring.current,
      smoke: smoke.current
    };

    // Destello blanco muy corto
    const c = Math.min(1, t / 0.08);
    p.core.scale.setScalar(0.25 + 0.75 * c);
    mats.core.opacity = Math.max(0, 1 - t / 0.25);

    // Bola de fuego
    const f = Math.min(1, t / 0.45);
    p.fire.scale.setScalar(0.3 + 1.1 * (1 - (1 - f) ** 3));
    mats.fire.opacity = Math.max(0, 0.95 * (1 - t / 0.5));

    // Nube tóxica verde
    const v = Math.min(1, t / 0.6);
    p.toxic.scale.setScalar(0.2 + 1.2 * (1 - (1 - v) ** 2));
    mats.toxic.opacity = Math.max(0, 0.55 * (1 - t / 0.65));

    // Onda expansiva en el suelo
    const r = Math.min(1, t / 0.5);
    p.ring.scale.setScalar(0.4 + 3.6 * r);
    p.ring.position.y = slot.ringY; // pegada al asfalto
    mats.ring.opacity = Math.max(0, 0.8 * (1 - r));

    // Humo que sube
    const s = Math.min(1, t / EXPLOSION_TIME);
    p.smoke.scale.setScalar(0.35 + 0.9 * s);
    p.smoke.position.y = 0.3 + 1.8 * s;
    mats.smoke.opacity = 0.3 * Math.sin(Math.PI * Math.min(1, t / 0.9)) * (1 - s);

    if (t >= EXPLOSION_TIME) {
      slot.active = false;
      g.visible = false;
    }
  });

  return (
    <group ref={(o) => (slot.node = o)} visible={false}>
      <mesh ref={smoke} geometry={sphere} material={mats.smoke} />
      <mesh ref={toxic} geometry={sphere} material={mats.toxic} />
      <mesh ref={fire} geometry={sphere} material={mats.fire} />
      <mesh ref={core} geometry={sphere} material={mats.core} />
      <mesh
        ref={ring}
        rotation={[-Math.PI / 2, 0, 0]}
        position={[0, GROUND_Y - 1.1, 0]}
      >
        <ringGeometry args={[0.8, 1, 32]} />
        <primitive object={mats.ring} attach="material" />
      </mesh>
    </group>
  );
}

// ---------------------------------------------------------------------------
// Mancha verde en el asfalto
// ---------------------------------------------------------------------------

function Splat({ slot }) {
  const mat = useMemo(
    () =>
      new MeshBasicMaterial({
        color: slot.color,
        transparent: true,
        depthWrite: false,
        polygonOffset: true,
        polygonOffsetFactor: -2
      }),
    [slot]
  );

  useFrame((state, delta) => {
    const m = slot.node;
    if (!m || !slot.active) return;

    slot.t += delta;
    m.position.z += state.scene.userData.scroll * delta;

    const grow = Math.min(1, slot.t / 0.25);
    m.scale.set(slot.sx * grow, slot.sy * grow, 1);
    mat.opacity = 0.85 * Math.min(1, (SPLAT_LIFE - slot.t) / 1);

    if (slot.t >= SPLAT_LIFE || m.position.z > 20) {
      slot.active = false;
      m.visible = false;
    }
  });

  return (
    <mesh
      ref={(o) => (slot.node = o)}
      visible={false}
      rotation={[-Math.PI / 2, 0, 0]}
      material={mat}
    >
      <circleGeometry args={[1, 14]} />
    </mesh>
  );
}

// ---------------------------------------------------------------------------
// Sistema
// ---------------------------------------------------------------------------

export default function Effects({ controls }) {
  const blood = useRef();
  const sparks = useRef();

  const bloodData = useMemo(() => createParticles(BLOOD_MAX), []);
  const sparkData = useMemo(() => createParticles(SPARK_MAX), []);

  const explosions = useMemo(
    () =>
      Array.from({ length: EXPLOSION_POOL }, (_, id) => ({
        id,
        node: null,
        active: false,
        t: 0,
        scroll: 18,
        ringY: GROUND_Y - 1.1
      })),
    []
  );

  const splats = useMemo(
    () =>
      Array.from({ length: SPLAT_POOL }, (_, id) => ({
        id,
        node: null,
        active: false,
        t: 0,
        sx: 1,
        sy: 1,
        color: id % 3 === 0 ? "#2fae17" : id % 3 === 1 ? "#3ccf1f" : "#228c12"
      })),
    []
  );

  useEffect(() => {
    for (const mesh of [blood.current, sparks.current]) {
      if (!mesh) continue;
      mesh.instanceMatrix.setUsage(DynamicDrawUsage);
      for (let i = 0; i < mesh.count; i++) {
        mesh.setMatrixAt(i, hidden);
        mesh.setColorAt(i, BLOOD_COLORS[0]);
      }
      mesh.instanceMatrix.needsUpdate = true;
      mesh.instanceColor.needsUpdate = true;
    }

    const game = controls.current;

    game.effects = {
      // (x, z) = posición del zombie en el suelo; y = altura del impacto
      explode(x, y, z) {
        // Más grande cuanto más lejos, para que se lea a 30-45 m
        const k = Math.min(2.4, Math.max(1, 1 + (-z - 10) / 18));

        const ex = explosions.find((e) => !e.active) ?? explosions[0];
        if (ex.node) {
          ex.active = true;
          ex.t = 0;
          ex.scroll = game.speed || 18;
          ex.node.position.set(x, y, z);
          ex.node.scale.setScalar(k);
          // Altura local del suelo dentro del grupo escalado
          ex.ringY = (GROUND_Y + 0.01 - y) / k;
          ex.node.visible = true;
        }

        // Las gotas caen al suelo y se acercan con él: tamaño normal
        emit(bloodData, blood.current, 70, x, y, z, bloodDrop, k, 1);
        emit(sparkData, sparks.current, 40, x, y, z, spark, k);

        // 3 manchas alrededor del punto del impacto
        let placed = 0;
        for (const s of splats) {
          if (s.active || !s.node || placed >= 3) continue;
          s.active = true;
          s.t = -placed * 0.12; // aparecen escalonadas
          s.sx = rand(0.35, 0.9);
          s.sy = s.sx * rand(0.5, 1);
          s.node.position.set(x + rand(-0.8, 0.8), GROUND_Y + placed * 0.002, z + rand(-1.2, 0.4));
          s.node.rotation.z = Math.random() * Math.PI;
          s.node.scale.set(0.001, 0.001, 1);
          s.node.visible = true;
          placed++;
        }

        // Sacudida de cámara
        game.shake = 0.3;
      }
    };

    return () => {
      game.effects = null;
    };
  }, [controls, explosions, splats, bloodData, sparkData]);

  useFrame((state, delta) => {
    const scroll = controls.current.speed || 18;
    state.scene.userData.scroll = scroll;

    if (blood.current) {
      updateParticles(bloodData, blood.current, delta, scroll * delta, {
        sticky: true,
        gravity: GRAVITY
      });
    }
    if (sparks.current) {
      updateParticles(sparkData, sparks.current, delta, scroll * delta, {
        sticky: false,
        gravity: GRAVITY * 0.5
      });
    }
  });

  return (
    <>
      <instancedMesh ref={blood} args={[sphere, undefined, BLOOD_MAX]} frustumCulled={false}>
        <meshBasicMaterial toneMapped={false} />
      </instancedMesh>

      <instancedMesh ref={sparks} args={[sphere, undefined, SPARK_MAX]} frustumCulled={false}>
        <meshBasicMaterial
          toneMapped={false}
          blending={AdditiveBlending}
          transparent
          depthWrite={false}
        />
      </instancedMesh>

      {explosions.map((slot) => (
        <Explosion key={slot.id} slot={slot} />
      ))}

      {splats.map((slot) => (
        <Splat key={slot.id} slot={slot} />
      ))}
    </>
  );
}
