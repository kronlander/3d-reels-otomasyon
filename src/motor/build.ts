// Geometry + material helpers for one World (each canvas owns one Builder: its own materials and textures).
import * as THREE from "three";
import { KitMaker, Kits, Size } from "./kit";
import { NOINK } from "./ink";
import { Assets, PbrName } from "./assets";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

export type Rect = { x0: number; x1: number; y0: number; y1: number };
/** rectangles covering [x0,x1]x[y0,y1] minus the holes (horizontal bands) */
export const minusHoles = (o: Rect, holes: Rect[]): Rect[] => {
  const hs = holes.filter((h) => h.x1 > o.x0 && h.x0 < o.x1 && h.y1 > o.y0 && h.y0 < o.y1)
    .map((h) => ({ x0: Math.max(o.x0, h.x0), x1: Math.min(o.x1, h.x1), y0: Math.max(o.y0, h.y0), y1: Math.min(o.y1, h.y1) }));
  const ys = [...new Set([o.y0, o.y1, ...hs.flatMap((h) => [h.y0, h.y1])])].sort((a, b) => a - b);
  const out: Rect[] = [];
  for (let i = 0; i < ys.length - 1; i++) {
    const y0 = ys[i], y1 = ys[i + 1], cut = hs.filter((h) => h.y0 <= y0 + 1e-6 && h.y1 >= y1 - 1e-6).sort((a, b) => a.x0 - b.x0);
    let x = o.x0;
    for (const h of cut) { if (h.x0 > x + 1e-6) out.push({ x0: x, x1: h.x0, y0, y1 }); x = Math.max(x, h.x1); }
    if (o.x1 > x + 1e-6) out.push({ x0: x, x1: o.x1, y0, y1 });
  }
  return out;
};

export type UV = (x: number, y: number) => [number, number];
const quadGeo = (p: THREE.Vector3[], uv: [number, number][]) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute([p[0], p[1], p[2], p[0], p[2], p[3]].flatMap((v) => [v.x, v.y, v.z]), 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute([uv[0], uv[1], uv[2], uv[0], uv[2], uv[3]].flat(), 2));
  g.computeVertexNormals();
  return g;
};
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

export class Builder {
  root = new THREE.Group();
  private mats = new Map<string, THREE.Material>();
  private texs = new Map<string, THREE.Texture>();
  readonly allMats: THREE.MeshStandardMaterial[] = [];
  kit: KitMaker;
  constructor(kits: Kits, readonly assets: Assets) { this.kit = new KitMaker(kits, (m) => this.allMats.push(m)); }

  tex(cv: HTMLCanvasElement, repeat = false, srgb = true) {
    const key = cv.width + "x" + cv.height + "|" + (canvasId(cv)) + "|" + repeat + srgb;
    let t = this.texs.get(key);
    if (!t) {
      t = new THREE.CanvasTexture(cv);
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
      if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
      this.texs.set(key, t);
    }
    return t;
  }
  /** v3: physically based material (rough dielectric, takes the HDRI ambient), cached per world by key */
  lam(key: string, p: THREE.MeshStandardMaterialParameters) {
    let m = this.mats.get(key) as THREE.MeshStandardMaterial | undefined;
    if (!m) { m = new THREE.MeshStandardMaterial({ roughness: 0.86, metalness: 0, ...p }); this.mats.set(key, m); this.allMats.push(m); }
    return m;
  }
  /** v3: Poly Haven CC0 PBR set (albedo x tint, normal, roughness); `rep` = texture repeats per geometry UV unit.
   *  Falls back to a flat tinted material when the set did not load. */
  pbr(key: string, name: PbrName, o: { tint?: string; rep?: number | [number, number]; normal?: number; rough?: number; emissive?: [string, number] } = {}) {
    const set = this.assets.pbr[name];
    if (!set) return this.lam(key, { color: o.tint ?? "#c8b8a8" });
    let m = this.mats.get(key) as THREE.MeshStandardMaterial | undefined;
    if (m) return m;
    const r = Array.isArray(o.rep) ? o.rep : [o.rep ?? 1, o.rep ?? 1];
    const c = (t: THREE.Texture) => { const x = t.clone(); x.repeat.set(r[0], r[1]); x.needsUpdate = true; return x; };
    m = new THREE.MeshStandardMaterial({ map: c(set.map), normalMap: c(set.normal), roughnessMap: c(set.rough), color: o.tint ?? "#ffffff",
      roughness: o.rough ?? 1, metalness: 0, normalScale: new THREE.Vector2(o.normal ?? 1, o.normal ?? 1),
      ...(o.emissive ? { emissive: o.emissive[0], emissiveIntensity: o.emissive[1] } : {}) });
    this.mats.set(key, m); this.allMats.push(m);
    return m;
  }
  col(hex: string, emissive?: [string, number]) {
    return this.lam("c" + hex + (emissive ? emissive.join(",") : ""), emissive ? { color: hex, emissive: emissive[0], emissiveIntensity: emissive[1] } : { color: hex });
  }
  basic(key: string, p: THREE.MeshBasicMaterialParameters) {
    let m = this.mats.get(key) as THREE.MeshBasicMaterial | undefined;
    if (!m) { m = new THREE.MeshBasicMaterial(p); this.mats.set(key, m); }
    return m;
  }
  mesh(parent: THREE.Object3D, g: THREE.BufferGeometry, m: THREE.Material, cast = true, recv = true) {
    const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = recv; parent.add(o); return o;
  }
  box(parent: THREE.Object3D, m: THREE.Material, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, cast = true) {
    const g = new THREE.BoxGeometry(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0));
    const o = this.mesh(parent, g, m, cast);
    o.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    return o;
  }
  /** rounded-ish cushion: a box with bevel via RoundedBoxGeometry-like scaling of a sphere-cube (cheap: box) */
  cyl(parent: THREE.Object3D, m: THREE.Material, x: number, y0: number, z: number, r: number, h: number, seg = 16, r1?: number) {
    const o = this.mesh(parent, new THREE.CylinderGeometry(r1 ?? r, r, h, seg), m);
    o.position.set(x, y0 + h / 2, z);
    return o;
  }
  /** axis-aligned rectangle facing +z (dir 1) or -z (dir -1) at depth z, with holes; uv(x, y) per vertex */
  wallZ(parent: THREE.Object3D, m: THREE.Material, r: Rect, z: number, dir: 1 | -1, uv: UV, holes: Rect[] = []) {
    for (const q of minusHoles(r, holes)) {
      const p = dir > 0 ? [V(q.x0, q.y0, z), V(q.x1, q.y0, z), V(q.x1, q.y1, z), V(q.x0, q.y1, z)] : [V(q.x1, q.y0, z), V(q.x0, q.y0, z), V(q.x0, q.y1, z), V(q.x1, q.y1, z)];
      this.mesh(parent, quadGeo(p, p.map((v) => uv(v.x, v.y))), m, true);
    }
  }
  /** rectangle facing +x (dir 1) or -x (dir -1) at x; r uses (z, y) as (x, y) */
  wallX(parent: THREE.Object3D, m: THREE.Material, r: Rect, x: number, dir: 1 | -1, uv: UV, holes: Rect[] = []) {
    for (const q of minusHoles(r, holes)) {
      const p = dir > 0 ? [V(x, q.y0, q.x1), V(x, q.y0, q.x0), V(x, q.y1, q.x0), V(x, q.y1, q.x1)] : [V(x, q.y0, q.x0), V(x, q.y0, q.x1), V(x, q.y1, q.x1), V(x, q.y1, q.x0)];
      this.mesh(parent, quadGeo(p, p.map((v) => uv(v.z, v.y))), m, true);
    }
  }
  /** horizontal rectangle at height y facing up (dir 1) or down (dir -1); r uses (x, z) */
  floorY(parent: THREE.Object3D, m: THREE.Material, r: Rect, y: number, dir: 1 | -1, uv: UV) {
    const p = dir > 0 ? [V(r.x0, y, r.y1), V(r.x1, y, r.y1), V(r.x1, y, r.y0), V(r.x0, y, r.y0)] : [V(r.x0, y, r.y0), V(r.x1, y, r.y0), V(r.x1, y, r.y1), V(r.x0, y, r.y1)];
    return this.mesh(parent, quadGeo(p, p.map((v) => uv(v.x, v.z))), m, false);
  }
  /** a flat picture (poster, sign, label) facing direction yaw (0 = +z), centre (x, y, z), size w x h */
  picture(parent: THREE.Object3D, cv: HTMLCanvasElement, x: number, y: number, z: number, w: number, h: number, yaw = 0, o: { emissive?: number; unlit?: boolean; transparent?: boolean; noink?: boolean; tilt?: number } = {}) {
    const t = this.tex(cv);
    const key = "pic" + canvasId(cv) + JSON.stringify(o);
    const m = o.unlit
      ? this.basic(key, { map: t, transparent: !!o.transparent, depthWrite: !o.transparent, toneMapped: true })
      : this.lam(key, { map: t, transparent: !!o.transparent, alphaTest: o.transparent ? 0.02 : 0, ...(o.emissive ? { emissive: "#ffffff", emissiveMap: t, emissiveIntensity: o.emissive } : {}) });
    const mesh = this.mesh(parent, new THREE.PlaneGeometry(w, h), m, false, !o.unlit);
    mesh.position.set(x, y, z); mesh.rotation.set(o.tilt ?? 0, yaw, 0, "YXZ");
    if (o.noink || o.transparent) mesh.layers.set(NOINK);
    return mesh;
  }
  kitAt(parent: THREE.Object3D, name: string, size: Size, x: number, y: number, z: number, yaw = 0, recolor: Record<string, string> = {}, emissive: Record<string, [string, number]> = {}) {
    const o = this.kit.make(name, size, recolor, emissive);
    o.position.set(x, y, z); o.rotation.y = yaw;
    parent.add(o);
    return o;
  }
}
const ids = new WeakMap<HTMLCanvasElement, number>();
let nextId = 1;
export const canvasId = (cv: HTMLCanvasElement) => { let i = ids.get(cv); if (!i) { i = nextId++; ids.set(cv, i); } return i; };

/** merge the static, opaque, default-layer meshes of a world into one mesh per (material, shadow flags,
 *  24 m cell): thousands of facade boxes / window frames become a few hundred draw calls, frustum culling still works
 *  per cell. Anything flagged userData.nomerge (moving / per-state objects) and its subtree is left alone. */
export const mergeStatic = (root: THREE.Object3D) => {
  root.updateMatrixWorld(true);
  const groups = new Map<string, { mat: THREE.Material; cast: boolean; recv: boolean; geos: THREE.BufferGeometry[] }>();
  const kill: THREE.Mesh[] = [];
  const v = new THREE.Vector3();
  const walk = (o: THREE.Object3D) => {
    if (o.userData.nomerge || !o.visible) return;
    for (const c of [...o.children]) walk(c);
    const m = o as THREE.Mesh;
    if (!m.isMesh || (m as unknown as { isInstancedMesh?: boolean }).isInstancedMesh || Array.isArray(m.material)) return;
    const mat = m.material as THREE.MeshStandardMaterial;
    if (!mat.isMeshStandardMaterial || mat.transparent || m.layers.mask !== 1 || m.renderOrder !== 0) return;
    const keys = Object.keys(m.geometry.attributes).sort().join(",");
    if (keys !== "normal,position,uv") return;
    let g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone();
    g.applyMatrix4(m.matrixWorld);
    g.morphAttributes = {};
    g = new THREE.BufferGeometry().copy(g); g.groups = [];
    v.setFromMatrixPosition(m.matrixWorld);
    const key = `${mat.uuid}|${m.castShadow}|${m.receiveShadow}|${Math.floor(v.x / 24)},${Math.floor(v.z / 24)}`;
    let e = groups.get(key);
    if (!e) { e = { mat, cast: m.castShadow, recv: m.receiveShadow, geos: [] }; groups.set(key, e); }
    e.geos.push(g); kill.push(m);
  };
  walk(root);
  for (const m of kill) m.parent?.remove(m);
  let n = 0;
  for (const e of groups.values()) {
    const g = mergeGeometries(e.geos, false);
    if (!g) continue;
    const mesh = new THREE.Mesh(g, e.mat); mesh.castShadow = e.cast; mesh.receiveShadow = e.recv; mesh.matrixAutoUpdate = false;
    root.add(mesh); n++;
  }
  return { merged: kill.length, meshes: n };
};
