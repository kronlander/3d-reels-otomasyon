// Set helpers shared by the set builders (lights, bulbs, neon, festoon strings, chairs, room shells):
// sets_street.ts (the street + every building), sets_cafe.ts (the new cafe inside + its front), sets_roof.ts (the
// rooftop cafe), far.ts (the far 3D scenery). `fixed(o)` marks an object the static merge must leave alone.
import * as THREE from "three";
import { Builder, canvasId } from "./build";
import { NOINK } from "./ink";

export type Parts = {
  group: THREE.Group;
  lights: THREE.Light[];
  /** dynamic bits the World poses per frame */
  dyn: Record<string, THREE.Object3D>;
};
export const meters = (s: number): ((x: number, y: number) => [number, number]) => (x, y) => [x / s, y / s];

export const spot = (col: string, I: number, pos: [number, number, number], target: [number, number, number], angle: number, pen = 0.6, dist = 0, decay = 2, shadow = false) => {
  const l = new THREE.SpotLight(col, I, dist, angle, pen, decay);
  l.position.set(...pos); l.target.position.set(...target);
  l.add(l.target); l.target.position.sub(l.position);
  if (shadow) { l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.0006; l.shadow.normalBias = 0.02; l.shadow.camera.near = 0.2; l.shadow.radius = 4; }
  return l;
};
export const point = (col: string, I: number, pos: [number, number, number], dist: number, decay = 2) => {
  const l = new THREE.PointLight(col, I, dist, decay); l.position.set(...pos); return l;
};
/** glowing bulb (emissive, blooms) */
export const bulb = (b: Builder, parent: THREE.Object3D, x: number, y: number, z: number, r: number, col: string, k: number) => {
  const m = b.basic(`bulb${col}${k}`, { color: new THREE.Color(col).multiplyScalar(k), toneMapped: true });
  const o = new THREE.Mesh(new THREE.SphereGeometry(r, 10, 6), m); o.position.set(x, y, z); parent.add(o); o.layers.set(NOINK);
  return o;
};
export const tag = (lights: THREE.Light[], G: THREE.Group, t: string, ...ls: THREE.Light[]) => { for (const l of ls) { l.userData.tag = t; lights.push(l); G.add(l); } };
const faceYaw = (x: number, z: number, tx: number, tz: number) => Math.atan2(tx - x, tz - z);
export const chair = (b: Builder, G: THREE.Group, name: string, h: number, x: number, y: number, z: number, tx: number, tz: number, recolor: Record<string, string> = {}) =>
  b.kitAt(G, name, { h }, x, y, z, faceYaw(x, z, tx, tz), recolor);
/** neon sign: unlit plane (reads in any light, blooms), facing yaw (0 = +z) */
export const neon = (b: Builder, G: THREE.Object3D, cv: HTMLCanvasElement, x: number, y: number, z: number, w: number, h: number, yaw = 0, k = 1.6, transparent = false) => {
  const m = b.basic(`neon${canvasId(cv)}_${k}_${transparent}`, { map: b.tex(cv), color: new THREE.Color(k, k, k), transparent, depthWrite: !transparent, toneMapped: true });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, z); o.rotation.y = yaw; o.layers.set(NOINK); G.add(o);
  return o;
};
/** a sagging string of bulbs between two points (catenary), n bulbs */
export const festoon = (b: Builder, G: THREE.Object3D, a: [number, number, number], c: [number, number, number], sag: number, n: number, col = "#ffd9a0", k = 7, r = 0.05) => {
  const wire = b.col("#1a1418"), pts: THREE.Vector3[] = [];
  for (let i = 0; i <= 24; i++) { const t = i / 24; pts.push(new THREE.Vector3(a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (c[2] - a[2]) * t)); }
  const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.008, 4), wire); G.add(tube);
  for (let i = 1; i < n; i++) { const t = i / n; bulb(b, G, a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t - sag * 4 * t * (1 - t) - r * 1.2, a[2] + (c[2] - a[2]) * t, r, col, k); }
};


/** a closed room shell: floor, ceiling, four walls (holes per wall: back = z0, front = z1, left = x0, right = x1; wall
 *  holes for left/right use (z, y) as (x, y)), skirting; returns the wall materials it used */
export type Box3 = { x0: number; x1: number; z0: number; z1: number; y0: number; y1: number };
export const roomShell = (b: Builder, G: THREE.Group, R: Box3, m: { floor: THREE.Material; ceil: THREE.Material; back: THREE.Material; side: THREE.Material; front?: THREE.Material; skirt?: string },
  holes: { back?: { x0: number; x1: number; y0: number; y1: number }[]; front?: { x0: number; x1: number; y0: number; y1: number }[]; left?: { x0: number; x1: number; y0: number; y1: number }[]; right?: { x0: number; x1: number; y0: number; y1: number }[] } = {}, floorTile = 1.4) => {
  const y = R.y0, H = R.y1 - R.y0;
  const uvW = (x: number, yy: number): [number, number] => [x / 4, (yy - y) / H];
  b.floorY(G, m.floor, { x0: R.x0, x1: R.x1, y0: R.z0, y1: R.z1 }, y, 1, meters(floorTile));
  b.floorY(G, m.ceil, { x0: R.x0, x1: R.x1, y0: R.z0, y1: R.z1 }, R.y1, -1, meters(2)).castShadow = true; // the sun must not shine through the ceiling
  b.wallZ(G, m.back, { x0: R.x0, x1: R.x1, y0: y, y1: R.y1 }, R.z0, 1, uvW, holes.back ?? []);
  b.wallZ(G, m.front ?? m.side, { x0: R.x0, x1: R.x1, y0: y, y1: R.y1 }, R.z1, -1, uvW, holes.front ?? []);
  b.wallX(G, m.side, { x0: R.z0, x1: R.z1, y0: y, y1: R.y1 }, R.x0, 1, (z, yy) => [z / 4, (yy - y) / H], holes.left ?? []);
  b.wallX(G, m.side, { x0: R.z0, x1: R.z1, y0: y, y1: R.y1 }, R.x1, -1, (z, yy) => [z / 4, (yy - y) / H], holes.right ?? []);
  const sk = b.col(m.skirt ?? "#f4efe8");
  b.box(G, sk, R.x0, R.x1, y, y + 0.08, R.z0, R.z0 + 0.02, false);
  b.box(G, sk, R.x0, R.x0 + 0.02, y, y + 0.08, R.z0, R.z1, false); b.box(G, sk, R.x1 - 0.02, R.x1, y, y + 0.08, R.z0, R.z1, false);
};
/** a sky + painted city behind a window hole (outside the room), facing the room */
export const cityBehind = (b: Builder, G: THREE.Group, cx: number, cy: number, cz: number, w: number, yaw: number, sky: string, city: HTMLCanvasElement) => {
  const s = b.mesh(G, new THREE.PlaneGeometry(w, 9), b.basic(`sky${sky}`, { color: sky }), false, false); s.position.set(cx, cy + 2.5, cz); s.rotation.y = yaw;
  const c = b.mesh(G, new THREE.PlaneGeometry(w, 4), b.basic(`city${canvasId(city)}`, { map: b.tex(city), transparent: true }), false, false);
  c.position.set(cx + Math.sin(yaw) * 0.1, cy - 0.8, cz + Math.cos(yaw) * 0.1); c.rotation.y = yaw;
};
/** a framed door (closed) on a wall facing yaw at (x, y0, z): leaf + frame + handle */
export const door = (b: Builder, G: THREE.Group, x: number, y0: number, z: number, yaw: number, col = "#fbf4ea", w = 0.9, h = 2.05) => {
  const g = new THREE.Group(); g.position.set(x, y0, z); g.rotation.y = yaw; G.add(g);
  b.box(g, b.col(col), -w / 2, w / 2, 0, h, 0, 0.04);
  b.box(g, b.col("#f4efe8"), -w / 2 - 0.07, w / 2 + 0.07, h, h + 0.07, 0, 0.05, false);
  for (const s of [-1, 1]) b.box(g, b.col("#f4efe8"), s * (w / 2) - 0.035 + s * 0.035, s * (w / 2) + 0.035 + s * 0.035, 0, h, 0, 0.05, false);
  b.box(g, b.col("#d8c070"), w / 2 - 0.16, w / 2 - 0.08, 1.0, 1.04, 0.04, 0.08);
  return g;
};
/** mark an object (and its subtree) as moving / per-state: the static merge (build.ts mergeStatic) skips it */
export const fixed = <T extends THREE.Object3D>(o: T): T => { o.userData.nomerge = true; return o; };
