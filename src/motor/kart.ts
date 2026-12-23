// Oyuncular 3D dünyada düz kartlardır (2D çizim, her zaman kameraya döner): one canvas per distinct
// drawing in a per-World pool, yaw-only billboards (or flat on the floor), tinted by the scene light of the take
// (heads stay bright, take the light colour, soft far-side falloff), unlit effect cards, contact blobs.
// Cards / effects live on the NOINK layer (they carry their own ink).
import * as THREE from "three";
import { Pen, bodyFront, bodySide, Outfit, FrontOpts, SideOpts, INK, fxBurst, fxGlow, fxContact } from "./toon";
import { fxSweat, fxGlint } from "./fx2d";
import { NOINK } from "./ink";
import { V3, easeOut } from "./core";

// character / effect outlines at 60 % of the diva-yemek weight (the references draw a thin contour)
export const INK_K = 0.6;
// ---------------- canvas pool (per World) ----------------
type Entry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type Req = { key: string; w: number; h: number; k: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };
export class Pool {
  private live = new Map<string, Entry>();
  private free: Entry[] = [];
  private reqs: Req[] = [];
  req(key: string, w: number, h: number, k: number, draw: (p: Pen) => void) {
    const r: Req = { key: `${w}x${h}|${key}`, w, h, k, draw };
    this.reqs.push(r);
    return r;
  }
  flush() {
    const want = new Map<string, Req[]>();
    for (const r of this.reqs) { const l = want.get(r.key); if (l) l.push(r); else want.set(r.key, [r]); }
    for (const [key, e] of this.live) if (!want.has(key)) { this.live.delete(key); this.free.push(e); }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0], i = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        if (i >= 0) e = this.free.splice(i, 1)[0];
        else {
          const cv = document.createElement("canvas"); cv.width = r.w; cv.height = r.h;
          const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
          e = { cv, tex, w: r.w, h: r.h };
        }
        const g = e.cv.getContext("2d")!;
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, e.w, e.h); g.setTransform(r.k, 0, 0, r.k, 0, 0);
        const pen = new Pen(g); pen.inkK = INK_K; r.draw(pen);
        e.tex.needsUpdate = true;
        this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}

// ---------------- meshes ----------------
const blankTex = () => { const c = document.createElement("canvas"); c.width = c.height = 2; return new THREE.CanvasTexture(c); };
export const SU = 0.00216; // metres per design unit (1000 units = 2.16 m; an adult is ~1.68 m)
const bodyGeo = () => { const g = new THREE.PlaneGeometry(600 * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; };

/** lit character card: texture x scene tint, soft far-side falloff toward uFar (lavender) */
export class Actor {
  mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; r: Req | null = null;
  u = { uTint: { value: new THREE.Vector3(1, 1, 1) }, uFar: { value: new THREE.Vector3(0.84, 0.82, 0.96) }, uDir: { value: 1 } };
  constructor(parent: THREE.Object3D, geo: THREE.BufferGeometry, blank: THREE.Texture) {
    this.mat = new THREE.MeshBasicMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mat.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, this.u);
      sh.fragmentShader = sh.fragmentShader
        .replace("#include <common>", "#include <common>\nuniform vec3 uTint; uniform vec3 uFar; uniform float uDir;")
        .replace("#include <map_fragment>", `#include <map_fragment>
          float tt = (vMapUv.x - 0.5) * 2.0 * uDir;
          float farK = smoothstep(-0.05, 0.85, -tt);
          diffuseColor.rgb *= uTint * mix(vec3(1.0), uFar, farK);`);
    };
    this.mat.customProgramCacheKey = () => "akcard1";
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.mesh.visible = false; this.mesh.rotation.order = "YXZ"; this.mesh.renderOrder = 1; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  bind() { const t = this.r?.tex; if (t) this.mat.map = t; }
}
/** unlit effect card: cut-out, soft see-through, additive glow, or multiply ground blob */
export class Fx {
  mesh: THREE.Mesh; cut: THREE.MeshBasicMaterial; soft: THREE.MeshBasicMaterial; add: THREE.MeshBasicMaterial; mul: THREE.MeshBasicMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D, geo: THREE.BufferGeometry, blank: THREE.Texture) {
    this.cut = new THREE.MeshBasicMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.soft = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    this.add = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false });
    this.mul = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, blending: THREE.MultiplyBlending, premultipliedAlpha: true, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(geo, this.cut);
    this.mesh.visible = false; this.mesh.layers.set(NOINK); this.mesh.rotation.order = "YXZ";
    parent.add(this.mesh);
  }
  use(p: FxPlace) {
    const m = p.mul ? this.mul : p.add ? this.add : p.soft ? this.soft : this.cut;
    this.mesh.material = m;
    m.color.setScalar(p.glow ?? 1);
    if (p.tint) m.color.multiply(new THREE.Color(p.tint));
    if (m === this.soft) m.opacity = p.alpha ?? 1;
    this.mesh.renderOrder = p.mul ? 0.5 : p.add ? 3 : 2;
  }
  bind() { const t = this.r?.tex; if (t) { this.cut.map = t; this.soft.map = t; this.add.map = t; this.mul.map = t; } }
}
export const makeGeos = () => ({ body: bodyGeo(), card: new THREE.PlaneGeometry(1, 1), blank: blankTex() });

// ---------------- placements ----------------
export type Place = {
  key: string; draw: (p: Pen) => void; x: number; y: number; z: number;
  scale?: number; mirror?: boolean; yaw?: number; flat?: number; tint?: V3; size?: [number, number, number];
};
export type FxPlace = {
  key: string; cw: number; ch: number; draw: (p: Pen) => void; x: number; y: number; z: number; w: number; h: number;
  flat?: boolean; rot?: number; soft?: boolean; add?: boolean; mul?: boolean; glow?: number; tint?: string; yaw?: number; alpha?: number;
  /** true = kartın tamamı kadraj içinde tutulur (konuşma balonları) */
  kadrajda?: boolean;
};
export type CamInfo = { pos: THREE.Vector3; right: THREE.Vector3; up: THREE.Vector3 };
export type Cable = { a: V3; b: V3; sag: number };
export type Stage = { places: Place[]; fx: FxPlace[]; tint: V3; light: number; cables: Cable[] };

const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const q = (v: number, n = 120) => Math.round(v * n) / n;
const tier = (d: number): [number, number, number] =>
  d < 2.2 ? [1800, 3000, 3.0] : d < 4.5 ? [1080, 1800, 1.8] : d < 10 ? [600, 1000, 1.0] : [300, 500, 0.5];
const LID = [0.5, 1, 1, 0.5];
const lidAt = (f: number, i: number) => {
  let s = Math.round(-60 * hh(i, 9));
  for (let n = 0; s <= f && n < 400; n++) {
    const k = f - s;
    if (k >= 0 && k < 4) return LID[k];
    s += Math.round(18 + 50 * hh(i * 31 + n, 13));
  }
  return 0;
};
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));


const tmp = new THREE.Vector3();
/** oyuncu kadrosu: ad -> kıyafet. Dönen `front` (önden/3-4) ve `side` (yandan) karakteri sahneye koyar.
 *  kullanım (karakterler.ts): export const { front, side } = kadro({ usta: {...}, cocuk: {...} }); */
export const kadro = (oyuncular: Record<string, Outfit>) => {
  const WHO: Record<string, { i: number; o: Outfit }> = Object.fromEntries(Object.entries(oyuncular).map(([k, o], i) => [k, { i: i + 1, o }]));
  const front = (out: Stage, cam: CamInfo, who: string, f: number, x: number, y: number, z: number, fo: FrontOpts, o: { tint?: V3; flat?: number; scale?: number; blob?: boolean } = {}) => {
    const W0 = WHO[who];
    if (!W0) throw new Error(`karakterler.ts içinde "${who}" yok`);
    const d = cam.pos.distanceTo(tmp.set(x, y + (o.flat !== undefined ? 0 : 1.1), z));
    const [w, h, k] = tier(d);
    const f2: FrontOpts = { blink: fo.back ? 0 : lidAt(f, W0.i), light: out.light, seed: (W0.i % 7) + 1, ...fo };
    out.places.push({ key: `F|${who}|${fkey(f2)}`, x, y, z, draw: (p) => bodyFront(p, W0.o, f2), size: [w, h, k], tint: o.tint, flat: o.flat, scale: o.scale });
    if (o.blob !== false && o.flat === undefined) blob(out, x, y, z, fo.mode === "chair" || fo.mode === "sit" ? 0.8 : 1);
  };
  const side = (out: Stage, cam: CamInfo, who: string, f: number, x: number, y: number, z: number, so: SideOpts, o: { tint?: V3; mirror?: boolean } = {}) => {
    const W0 = WHO[who];
    if (!W0) throw new Error(`karakterler.ts içinde "${who}" yok`);
    const d = cam.pos.distanceTo(tmp.set(x, y + 1.1, z));
    const [w, h, k] = tier(d);
    const s2: SideOpts = { blink: lidAt(f, W0.i), light: out.light, seed: (W0.i % 7) + 1, ...so };
    out.places.push({ key: `S|${who}|${fkey(s2)}|${o.mirror ? 1 : 0}`, x, y, z, draw: (p) => bodySide(p, W0.o, s2), size: [w, h, k], tint: o.tint, mirror: o.mirror });
    blob(out, x, y, z, 1);
  };
  return { front, side };
};
export const blob = (out: Stage, x: number, y: number, z: number, sc = 1) =>
  out.fx.push({ key: "blob", cw: 128, ch: 128, draw: (p) => fxContact(p, "#6a5e70"), x, y: y + 0.012, z, w: 0.5 * sc, h: 0.36 * sc, flat: true, mul: true });
export const sweat = (out: Stage, f: number, f0: number, x: number, y: number, z: number, s = 0.12, f1 = 1e9) => {
  if (f < f0 || f >= f1) return;
  // pops in with an overshoot, then slides down the head accelerating (gravity), wobbling slightly
  const u = f - f0, slide = 0.0009 * u * u * 0.5 + 0.002 * u, pop = Math.min(1.15, easeOut(u / 4) * (1 + 0.15 * Math.exp(-Math.max(0, u - 4) / 3)));
  out.fx.push({ key: "sweat", cw: 160, ch: 220, draw: fxSweat, x, y: y - Math.min(0.14, slide), z, w: s * 0.73 * pop * (1 + 0.04 * Math.sin(u * 0.9)), h: s * pop, rot: 0.08 * Math.sin(u * 0.5) });
};
/** tear drops flung off a crying face: n drops, each born every `every` frames, ballistic (pure in f) */
export const tearDrops = (out: Stage, cam: CamInfo, f: number, f0: number, x: number, y: number, z: number, s = 0.045, every = 3) => {
  if (f < f0) return;
  for (let i = 0; i < 14; i++) {
    const born = f0 + i * every, t = f - born;
    if (t < 0 || t > 14) continue;
    const side = i % 2 ? 1 : -1, vx = side * (0.012 + 0.006 * ((i * 7) % 3)), vy = 0.018 + 0.004 * (i % 3);
    const dx = vx * t, dy = vy * t - 0.0016 * t * t;
    out.fx.push({ key: "tear", cw: 160, ch: 220, draw: fxSweat, x: x + cam.right.x * (side * 0.07 + dx), y: y + dy, z: z + cam.right.z * (side * 0.07 + dx) + 0.03, w: s * 0.73, h: s, rot: -side * 0.5 - side * t * 0.05, tint: "#cfeeff" });
  }
};
export const burst = (out: Stage, f: number, f0: number, x: number, y: number, z: number, s = 0.3) => {
  if (f < f0 || f >= f0 + 8) return;
  const u = q((f - f0) / 8, 16);
  out.fx.push({ key: `burst${u}`, cw: 500, ch: 500, draw: (p) => fxBurst(p, u, "#fff3b0"), x, y, z, w: s * (0.7 + 0.6 * u), h: s * (0.7 + 0.6 * u), glow: 1.15 });
};
export const glint = (out: Stage, f: number, f0: number, n: number, x: number, y: number, z: number, s = 0.07) => {
  if (f < f0 || f >= f0 + n) return;
  const k = s * Math.sin(((f - f0) / n) * Math.PI);
  out.fx.push({ key: "glint", cw: 200, ch: 200, draw: fxGlint, x, y, z, w: k, h: k });
};
export const glowAt = (out: Stage, x: number, y: number, z: number, s = 0.32, k = 0.55, tint = "#cfe0ff") =>
  out.fx.push({ key: "glow", cw: 256, ch: 256, draw: fxGlow, x, y, z, w: s, h: s, add: true, glow: k, tint });
/** which way a character faces (unit x, z on the floor) -> back view? and the 3/4 turn toward the camera's left/right */
export const orient = (cam: CamInfo, x: number, z: number, fx: number, fz: number, thr = 0.3): { back: boolean; facing: -1 | 0 | 1 } => {
  const back = (cam.pos.x - x) * fx + (cam.pos.z - z) * fz < 0;
  const pr = fx * cam.right.x + fz * cam.right.z;
  return { back, facing: back ? 0 : pr > thr ? 1 : pr < -thr ? -1 : 0 };
};
/** screen side (canvas -1 / 1) of point b seen from point a */
export const sideOf = (cam: CamInfo, ax: number, az: number, bx: number, bz: number): -1 | 1 => ((bx - ax) * cam.right.x + (bz - az) * cam.right.z >= 0 ? 1 : -1);
export const rad = (d: number) => (d * Math.PI) / 180;
export { q };
