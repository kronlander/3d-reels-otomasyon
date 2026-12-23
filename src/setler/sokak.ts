// The street (S2) and every building on it, built as real geometry:
//   building(): a facade in Poly Haven CC0 PBR plaster / stucco / brick (tinted), REAL window openings (reveals,
//   recessed glass with a room behind it, white frames + mullions, sills, lintels), shutters, flower boxes, small
//   balconies with railings, AC units, floor ledges + a cornice, a stone plinth, a downpipe, a weathering overlay
//   (grime streaks, damp base, cracks), side + back walls, a flat roof with a parapet and clutter (tanks, AC, antennas,
//   dishes) or a pitched clay-tile roof. Ground floors: shopfronts (glass + painted display behind, frame, fascia board,
//   a 3D striped awning, door) or apartment doors.
//   the street: asphalt road + side street, herringbone pavements, curbs, markings, lamps, trees (CC0 Kenney), benches,
//   bins, bollards, bikes, a parked scooter, parked cars (CC0 Kenney), overhead wires, the SIRA BURADA cone; moving
//   traffic + birds are posed per frame by world.ts (dyn.cars / dyn.birds).
import * as THREE from "three";
import { Builder } from "../motor/build";
import { SW, GF, FL, BD, SOUTH_Z, HOMEWIN, DUKKAN, EV, DURAK } from "./olculer";
import type { SetAyari } from "../motor/core";
import { durakTex, hatTex } from "./dukkan_tabela";
import { Parts, meters, spot, tag, fixed, chair } from "../motor/setkit";
import { boardTex, displayTex, winInsideTex, grimeTex, frondTex, Display } from "../motor/tex_vg";
import { azulejoTex } from "../motor/tex_er";
import { paint } from "../motor/tex";
import type { PbrName } from "../motor/assets";
import { NOINK } from "../motor/ink";

const hh = (i: number, s: number) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
export type Skin = "stucco" | "plaster" | "brick" | "damaged";
const SKIN: Record<Skin, { set: PbrName; m: number }> = { stucco: { set: "white_stucco", m: 2.4 }, plaster: { set: "painted_plaster_wall", m: 2.6 }, brick: { set: "red_brick_03", m: 1.7 }, damaged: { set: "damaged_plaster", m: 2.6 } };
export type Ground =
  | { kind: "shop"; name: string; bg: string; fg: string; disp: Display; awn: [string, string] | null }
  | { kind: "door" }
  | { kind: "custom"; holes: { x0: number; x1: number; y0: number; y1: number }[] };
export type Bld = { lx0: number; lx1: number; floors: number; wall: string; skin: Skin; ground: Ground; seed: number; roof: "flat" | "tiles" | "none"; shut?: string; balc?: boolean; clutter?: boolean;
  /** one bay is a real room's big bare window (no pane, no shutters; the room is built by sets_home.ts) */
  room?: { fl: number; bay: number };
  /** the facade clad in azulejo tiles of this colour (Lisbon) */
  azul?: string;
  /** old İzmir house: a projecting bay window (cumba) over the middle bay of every upper floor */
  cumba?: boolean };
/** placement of a facade: group origin + yaw; local x runs along the facade, local +z points out of it */
export type Place = { o: [number, number, number]; yaw: number };
export const P_N: Place = { o: [0, 0, 0], yaw: 0 };                       // north row: lx = x
export const P_S: Place = { o: [0, 0, SOUTH_Z], yaw: Math.PI };          // south row: lx = -x
export const P_W: Place = { o: [12, 0, 0], yaw: Math.PI / 2 };            // side street, west side (faces +x): lx = -z
export const P_E: Place = { o: [20.5, 0, 0], yaw: -Math.PI / 2 };         // side street, east side (faces -x): lx = z

const awningTex = (a: string, c: string) => paint(`vg_awn_${a}_${c}`, 512, 256, (g, r, w, h) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? c : a; g.fillRect(i * 64, 0, 64, h); }
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "255,255,255" : "40,20,20"},0.05)`; g.fillRect(r() * w, r() * h, 3, 3); }
});
const valanceTex = (a: string, c: string) => paint(`vg_val_${a}_${c}`, 512, 64, (g, r, w, h) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? c : a; g.fillRect(i * 64, 0, 64, h * 0.55); g.beginPath(); g.arc(i * 64 + 32, h * 0.55, 32, 0, Math.PI); g.fill(); }
  void r;
});
const slatTex = () => paint("vg_slats", 64, 256, (g) => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, 64, 256); for (let y = 0; y < 256; y += 16) { g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(0, y, 64, 4); } g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(0, 0, 4, 256); g.fillRect(60, 0, 4, 256); });

/** a pitched (gable) clay-tile roof over [x0,x1] x [z0,z1] at height y, ridge along x */
const gable = (b: Builder, G: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, y: number, rise: number) => {
  const zm = (z0 + z1) / 2, o = 0.35;
  const P = (x: number, yy: number, z: number) => new THREE.Vector3(x, yy, z);
  const quads = [[P(x0 - o, y - 0.2, z1 + o), P(x1 + o, y - 0.2, z1 + o), P(x1 + o, y + rise, zm), P(x0 - o, y + rise, zm)], [P(x1 + o, y - 0.2, z0 - o), P(x0 - o, y - 0.2, z0 - o), P(x0 - o, y + rise, zm), P(x1 + o, y + rise, zm)]];
  const tiles = b.pbr("roofTiles", "clay_roof_tiles", { tint: "#e8a088", rep: 1 });
  for (const q of quads) {
    const g = new THREE.BufferGeometry(), slope = q[0].distanceTo(q[3]), len = x1 - x0 + 2 * o;
    g.setAttribute("position", new THREE.Float32BufferAttribute([q[0], q[1], q[2], q[0], q[2], q[3]].flatMap((v) => [v.x, v.y, v.z]), 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute([[0, 0], [len / 2, 0], [len / 2, slope / 2], [0, 0], [len / 2, slope / 2], [0, slope / 2]].flat(), 2));
    g.computeVertexNormals(); b.mesh(G, g, tiles);
  }
  const end = b.col("#c9a890");
  for (const x of [x0, x1]) {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute([x, y, z0, x, y, z1, x, y + rise, zm], 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, 0.5, 1], 2));
    g.computeVertexNormals(); const m = b.mesh(G, g, end); (m.material as THREE.MeshStandardMaterial).side = THREE.DoubleSide;
  }
  b.box(G, b.col("#8a4a3a"), x0 - o, x1 + o, y + rise - 0.04, y + rise + 0.1, zm - 0.12, zm + 0.12);
  b.box(G, b.col("#9a8a8a"), x0 + (x1 - x0) * 0.7, x0 + (x1 - x0) * 0.7 + 0.5, y + rise * 0.4, y + rise + 0.9, zm + 0.6, zm + 1.1); // chimney
};

/** roof clutter on a flat roof [x0, x1] x [z0, z1] (local, z negative = into the building) at height y */
export const roofClutter = (b: Builder, G: THREE.Object3D, x0: number, x1: number, y: number, z0: number, z1: number, seed: number) => {
  const r = (k: number) => hh(seed, k), w = x1 - x0, zm = (z0 + z1) / 2;
  const tank = b.col("#d8d4e0"), ac = b.col("#c8c8d4"), dk = b.col("#3a3848");
  const tx = x0 + w * (0.2 + 0.5 * r(1)), tz = zm + (r(2) - 0.5) * 3;
  for (const [dx, dz] of [[-0.5, -0.4], [0.5, -0.4], [-0.5, 0.4], [0.5, 0.4]]) b.box(G, dk, tx + dx - 0.04, tx + dx + 0.04, y, y + 0.7, tz + dz - 0.04, tz + dz + 0.04, false);
  b.cyl(G, tank, tx, y + 0.7, tz, 0.62, 1.1, 14);
  for (let i = 0; i < 2; i++) b.box(G, ac, x0 + 0.6 + i * 1.3 + r(3 + i), x0 + 1.4 + i * 1.3 + r(3 + i), y, y + 0.6, z1 - 1.4, z1 - 0.8);
  b.cyl(G, dk, x1 - 1.2, y, zm + 1.5, 0.12, 1.4, 8);
  const ax = x0 + w * (0.6 + 0.3 * r(5));
  b.cyl(G, dk, ax, y, zm - 2, 0.03, 2.6, 6);
  for (let k = 0; k < 3; k++) b.box(G, dk, ax - 0.4 + k * 0.08, ax + 0.4 - k * 0.08, y + 1.6 + k * 0.35, y + 1.63 + k * 0.35, zm - 2.02, zm - 1.98, false);
  const dish = b.mesh(G, new THREE.SphereGeometry(0.35, 12, 6, 0, Math.PI * 2, 0, 1.1), b.col("#e8e6ee")); dish.position.set(x0 + 0.8, y + 0.6, zm + 2.5); dish.rotation.set(-1.1, 0.4, 0);
};

/** one building on a facade line (see Place); returns its local group */
export const building = (b: Builder, root: THREE.Object3D, P: Place, B: Bld) => {
  const G = new THREE.Group(); G.position.set(...P.o); G.rotation.y = P.yaw; root.add(G);
  const Wd = B.lx1 - B.lx0, H = GF + FL * (B.floors - 1) + 0.6, top = SW + H;
  const sk = SKIN[B.skin];
  const wallM = B.azul ? b.lam(`azul_${B.azul}`, { map: b.tex(azulejoTex(B.azul), true), roughness: 0.3, metalness: 0, envMapIntensity: 1.3 })
    : b.pbr(`wall_${B.skin}_${B.wall}`, sk.set, { tint: B.wall, rep: 1, normal: 1.3 });
  const um = B.azul ? 1.0 : sk.m;
  const uv = (x: number, y: number): [number, number] => [x / um, y / um];
  const trim = b.col("#" + new THREE.Color(B.wall).lerp(new THREE.Color("#fffaf0"), 0.6).getHexString());
  const frameM = b.col("#f6f2ea"), dark = b.col("#2e2c38");
  // ---- window layout ----
  type Win = { cx: number; y0: number; y1: number; w: number; balc: boolean; k: number; room?: boolean };
  const wins: Win[] = [];
  const n = Math.max(2, Math.round((Wd - 0.8) / 2.4)), pitch = Wd / n;
  for (let fl = 1; fl < B.floors; fl++) {
    const fy = SW + GF + (fl - 1) * FL;
    for (let i = 0; i < n; i++) {
      const cx = B.lx0 + pitch * (i + 0.5), r = hh(B.seed * 13 + fl * 7 + i, 3);
      const balc = !!B.balc && fl >= 2 && r < 0.3;
      if (B.room && B.room.fl === fl && B.room.bay === i) { wins.push({ cx, y0: HOMEWIN.y0, y1: HOMEWIN.y1, w: HOMEWIN.x1 - HOMEWIN.x0, balc: false, k: 0, room: true }); continue; }
      wins.push({ cx, y0: balc ? fy + 0.05 : fy + 0.9, y1: fy + 2.5, w: balc ? 1.15 : 1.1, balc, k: Math.floor(hh(B.seed + fl * 3 + i, 9) * 5) });
    }
  }
  // ---- ground floor openings ----
  const gh: { x0: number; x1: number; y0: number; y1: number }[] = [];
  let doorX = 0;
  if (B.ground.kind === "shop") {
    doorX = B.lx1 - 1.2;
    gh.push({ x0: B.lx0 + 0.6, x1: doorX - 0.75, y0: SW + 0.55, y1: SW + 2.7 }, { x0: doorX - 0.55, x1: doorX + 0.55, y0: SW, y1: SW + 2.45 });
  } else if (B.ground.kind === "door") {
    doorX = (B.lx0 + B.lx1) / 2;
    gh.push({ x0: doorX - 0.65, x1: doorX + 0.65, y0: SW, y1: SW + 2.6 });
    for (const s of [-1, 1]) { const cx = doorX + s * Wd * 0.3; gh.push({ x0: cx - 0.55, x1: cx + 0.55, y0: SW + 1.0, y1: SW + 2.5 }); }
  } else gh.push(...B.ground.holes);
  const holes = [...wins.map((w) => ({ x0: w.cx - w.w / 2, x1: w.cx + w.w / 2, y0: w.y0, y1: w.y1 })), ...gh];
  b.wallZ(G, wallM, { x0: B.lx0, x1: B.lx1, y0: SW, y1: top }, 0, 1, uv, holes);
  // side + back walls, roof slab
  const side = b.pbr(`wallS_${B.skin}_${B.wall}`, sk.set, { tint: "#" + new THREE.Color(B.wall).multiplyScalar(0.9).getHexString(), rep: 1, normal: 1.0 });
  b.wallX(G, side, { x0: -BD, x1: 0, y0: SW, y1: top }, B.lx0, -1, (z, y) => [z / sk.m, y / sk.m]);
  b.wallX(G, side, { x0: -BD, x1: 0, y0: SW, y1: top }, B.lx1, 1, (z, y) => [z / sk.m, y / sk.m]);
  b.wallZ(G, side, { x0: B.lx0, x1: B.lx1, y0: SW, y1: top }, -BD, -1, uv);
  // ---- window dressing ----
  const reveal = b.pbr(`rev_${B.wall}`, "white_stucco", { tint: "#" + new THREE.Color(B.wall).lerp(new THREE.Color("#ffffff"), 0.3).getHexString(), rep: 1 });
  const glassFor = (k: number) => b.lam(`glassW${k}`, { map: b.tex(winInsideTex(k)), roughness: 0.08, metalness: 0.15, envMapIntensity: 1.6 });
  const shutM = B.shut ? b.lam(`shut${B.shut}`, { color: B.shut, map: b.tex(slatTex()) }) : null;
  wins.forEach((w, i) => {
    const x0 = w.cx - w.w / 2, x1 = w.cx + w.w / 2, d = 0.2, r = (k: number) => hh(B.seed * 31 + i, k);
    b.box(G, reveal, x0 - 0.02, x0, w.y0, w.y1, -d, 0, false); b.box(G, reveal, x1, x1 + 0.02, w.y0, w.y1, -d, 0, false);
    b.box(G, reveal, x0, x1, w.y1, w.y1 + 0.02, -d, 0, false); b.box(G, reveal, x0, x1, w.y0 - 0.02, w.y0, -d, 0, false);
    if (!w.room) { const gm = b.mesh(G, new THREE.PlaneGeometry(w.w, w.y1 - w.y0), glassFor(w.k), false, true); gm.position.set(w.cx, (w.y0 + w.y1) / 2, -d + 0.02); }
    const ft = 0.055, fz0 = -d + 0.03, fz1 = -d + 0.08;
    b.box(G, frameM, x0, x1, w.y1 - ft, w.y1, fz0, fz1, false); b.box(G, frameM, x0, x1, w.y0, w.y0 + ft, fz0, fz1, false);
    b.box(G, frameM, x0, x0 + ft, w.y0, w.y1, fz0, fz1, false); b.box(G, frameM, x1 - ft, x1, w.y0, w.y1, fz0, fz1, false);
    b.box(G, frameM, w.cx - ft / 2, w.cx + ft / 2, w.y0, w.y1, fz0, fz1, false);
    const ty = w.balc ? w.y1 - 0.5 : w.y0 + (w.y1 - w.y0) * 0.68;
    b.box(G, frameM, x0, x1, ty - ft / 2, ty + ft / 2, fz0, fz1, false);
    // lintel + sill
    b.box(G, trim, x0 - 0.14, x1 + 0.14, w.y1, w.y1 + 0.14, 0, 0.07);
    if (!w.balc) b.box(G, trim, x0 - 0.1, x1 + 0.1, w.y0 - 0.07, w.y0, -0.02, 0.13);
    if (w.room) return;
    if (shutM && !w.balc && r(1) < 0.75) for (const s of [-1, 1]) { const sx = s < 0 ? x0 - 0.03 : x1 + 0.03; b.box(G, shutM, Math.min(sx, sx + s * 0.5), Math.max(sx, sx + s * 0.5), w.y0 + 0.02, w.y1 - 0.02, 0.02, 0.06); }
    if (w.balc) {
      const by = w.y0 - 0.02;
      b.box(G, b.col("#b8b0a8"), x0 - 0.45, x1 + 0.45, by - 0.14, by, 0, 0.75);
      const rail = b.col("#2e2c38");
      for (let k = 0; k <= 9; k++) b.box(G, rail, x0 - 0.43 + k * ((w.w + 0.86) / 9) - 0.012, x0 - 0.43 + k * ((w.w + 0.86) / 9) + 0.012, by, by + 0.95, 0.7, 0.73, false);
      b.box(G, rail, x0 - 0.45, x1 + 0.45, by + 0.93, by + 0.98, 0.68, 0.75, false);
      for (const s of [-1, 1]) b.box(G, rail, (s < 0 ? x0 - 0.45 : x1 + 0.42), (s < 0 ? x0 - 0.42 : x1 + 0.45), by, by + 0.98, 0, 0.75, false);
      if (r(2) < 0.6) { b.kitAt(G, "pottedPlant", { h: 0.7 }, x0 - 0.2, by, 0.45); b.kitAt(G, "plantSmall2", { h: 0.45 }, x1 + 0.15, by, 0.5); }
    } else if (r(3) < 0.35) {
      b.box(G, b.col("#8a5a3a"), x0 - 0.02, x1 + 0.02, w.y0 - 0.3, w.y0 - 0.07, 0.02, 0.24, false);
      for (let k = 0; k < 5; k++) { const fl = b.mesh(G, new THREE.SphereGeometry(0.1, 8, 6), b.col(["#e8604a", "#f2c230", "#e88ab0", "#5ab070", "#ffffff"][(k + i) % 5])); fl.position.set(x0 + 0.1 + k * (w.w - 0.2) / 4, w.y0 - 0.04, 0.13); }
    } else if (r(4) < 0.18) {
      b.box(G, b.col("#dcdce4"), x1 + 0.15, x1 + 0.85, w.y0 - 0.1, w.y0 + 0.4, 0, 0.35);
      b.box(G, b.col("#9a9aa8"), x1 + 0.2, x1 + 0.8, w.y0 + 0.02, w.y0 + 0.3, 0.351, 0.36, false);
    }
  });
  // cumba: a timber-framed bay box projecting 0.6 m over the middle bay, glazed front + sides, a little tiled hood
  if (B.cumba) for (let fl = 1; fl < B.floors; fl++) {
    const fy = SW + GF + (fl - 1) * FL, cx = (B.lx0 + B.lx1) / 2, hw = Math.min(1.5, Wd * 0.18), y0 = fy - 0.15, y1 = fy + 2.75, dz = 0.62;
    const wood = b.col(B.shut ?? "#7a4a3a"), plaster = b.col("#" + new THREE.Color(B.wall).lerp(new THREE.Color("#fffaf0"), 0.25).getHexString());
    b.box(G, plaster, cx - hw, cx + hw, y0, y0 + 0.75, 0, dz);
    b.box(G, plaster, cx - hw, cx + hw, y1 - 0.25, y1, 0, dz);
    for (const s2 of [-1, 1]) b.box(G, plaster, cx + s2 * hw - (s2 > 0 ? 0.12 : 0), cx + s2 * hw + (s2 < 0 ? 0.12 : 0), y0, y1, 0, dz);
    const gl = b.mesh(G, new THREE.PlaneGeometry(2 * hw - 0.24, y1 - y0 - 1.0), glassFor((B.seed + fl) % 5), false, true); gl.position.set(cx, (y0 + 0.75 + y1 - 0.25) / 2, dz - 0.04);
    for (const s2 of [-1, 1]) { const sg = b.mesh(G, new THREE.PlaneGeometry(dz - 0.1, y1 - y0 - 1.0), glassFor((B.seed + fl + 2) % 5), false, true); sg.position.set(cx + s2 * (hw + 0.002), (y0 + 0.75 + y1 - 0.25) / 2, dz / 2); sg.rotation.y = s2 * Math.PI / 2; }
    for (let k = 0; k <= 3; k++) b.box(G, wood, cx - hw + 0.12 + k * ((2 * hw - 0.24) / 3) - 0.035, cx - hw + 0.12 + k * ((2 * hw - 0.24) / 3) + 0.035, y0 + 0.75, y1 - 0.25, dz - 0.04, dz + 0.01, false);
    b.box(G, wood, cx - hw, cx + hw, y0 + 0.7, y0 + 0.78, dz - 0.02, dz + 0.04, false); b.box(G, wood, cx - hw, cx + hw, y1 - 0.28, y1 - 0.2, dz - 0.02, dz + 0.04, false);
    for (const s2 of [-1, 0, 1]) b.box(G, wood, cx + s2 * hw * 0.8 - 0.05, cx + s2 * hw * 0.8 + 0.05, y0 - 0.45, y0, 0, dz * (0.4 + 0.6 * 0), false);   // corbels
    const hood = b.mesh(G, new THREE.BoxGeometry(2 * hw + 0.3, 0.08, dz + 0.25), b.pbr("roofTiles", "clay_roof_tiles", { tint: "#e8a088", rep: 1 })); hood.position.set(cx, y1 + 0.08, dz / 2 + 0.05); hood.rotation.x = 0.22;
  }
  // floor ledges, cornice, plinth, downpipe
  for (let fl = 1; fl < B.floors; fl++) { const fy = SW + GF + (fl - 1) * FL; b.box(G, trim, B.lx0, B.lx1, fy - 0.14, fy, 0, 0.09); }
  b.box(G, trim, B.lx0 - 0.03, B.lx1 + 0.03, top - 0.5, top - 0.18, 0, 0.3);
  b.box(G, trim, B.lx0 - 0.03, B.lx1 + 0.03, top - 0.18, top - 0.08, 0, 0.4);
  if (B.roof !== "tiles") b.box(G, trim, B.lx0, B.lx1, top, top + 0.42, -0.25, 0.02);
  { // stone plinth, interrupted by the openings that reach the pavement
    const cuts = gh.filter((h) => h.y0 < SW + 0.42).sort((a, c) => a.x0 - c.x0);
    let x = B.lx0;
    for (const c of [...cuts, { x0: B.lx1, x1: B.lx1 }]) { if (c.x0 - x > 0.05) b.box(G, b.pbr("plinth", "concrete_floor", { tint: "#a8a0a0", rep: 1 }), x, c.x0, SW, SW + 0.42, 0, 0.05, false); x = Math.max(x, c.x1); }
  }
  if (B.ground.kind !== "custom") b.cyl(G, b.col("#8a8a96"), B.lx1 - 0.12, SW, 0.1, 0.055, H - 0.5, 8); // no downpipe between the döner shops
  // weathering overlay (transparent: not merged)
  const gm = b.lam(`grime${B.seed % 6}`, { map: b.tex(grimeTex(B.seed % 6), true), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, roughness: 1 });
  const gy0 = B.ground.kind === "door" ? 0 : GF, gH = H - gy0;
  const go = b.mesh(G, new THREE.PlaneGeometry(Wd, gH), gm, false, true); go.position.set((B.lx0 + B.lx1) / 2, SW + gy0 + gH / 2, 0.006);
  const ug = go.geometry.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < ug.count; i++) ug.setXY(i, ug.getX(i) * Wd / 7, ug.getY(i) * gH / 7);
  // ---- ground floor ----
  b.box(G, trim, B.lx0, B.lx1, SW + GF - 0.12, SW + GF + 0.08, 0, 0.16);
  if (B.ground.kind === "shop") {
    const S = B.ground, sw = gh[0], dw = gh[1];
    const shopFrame = b.col(S.bg);
    const disp = b.lam(`disp_${S.disp}`, { map: b.tex(displayTex(S.disp)), emissive: "#ffffff", emissiveMap: b.tex(displayTex(S.disp)), emissiveIntensity: 0.35, roughness: 0.25, metalness: 0.05 });
    const dm = b.mesh(G, new THREE.PlaneGeometry(sw.x1 - sw.x0, sw.y1 - sw.y0), disp, false, false); dm.position.set((sw.x0 + sw.x1) / 2, (sw.y0 + sw.y1) / 2, -0.35);
    for (const h of [sw, dw]) {
      b.box(G, shopFrame, h.x0 - 0.1, h.x0, h.y0, h.y1 + 0.08, -0.1, 0.06); b.box(G, shopFrame, h.x1, h.x1 + 0.1, h.y0, h.y1 + 0.08, -0.1, 0.06);
      b.box(G, shopFrame, h.x0 - 0.1, h.x1 + 0.1, h.y1, h.y1 + 0.1, -0.1, 0.06);
      b.box(G, reveal, h.x0, h.x1, h.y1 - 0.01, h.y1, -0.38, -0.1, false);
    }
    b.box(G, shopFrame, sw.x0 - 0.1, sw.x1 + 0.1, SW, sw.y0, -0.06, 0.06);
    b.box(G, shopFrame, sw.x0 - 0.05, sw.x1 + 0.05, sw.y0, sw.y0 + 0.06, -0.1, 0.1);
    // the door: dark leaf with a glass panel, recessed
    b.box(G, dark, dw.x0, dw.x1, SW, dw.y1, -0.42, -0.36);
    const dg = b.mesh(G, new THREE.PlaneGeometry(dw.x1 - dw.x0 - 0.3, 1.3), b.lam("doorGlass", { color: "#3a4a6a", roughness: 0.1, metalness: 0.2 }), false, true); dg.position.set((dw.x0 + dw.x1) / 2, SW + 1.55, -0.355);
    b.box(G, b.col("#c8a050"), dw.x1 - 0.2, dw.x1 - 0.12, SW + 1.0, SW + 1.06, -0.36, -0.3, false);
    // fascia board (unlit face) + awning
    b.box(G, shopFrame, B.lx0 + 0.4, B.lx1 - 0.4, SW + 2.92, SW + 3.3, 0, 0.12);
    b.picture(G, boardTex(S.name, S.bg, S.fg), (B.lx0 + B.lx1) / 2, SW + 3.11, 0.125, Math.min(3.4, Wd - 1.2), 0.36, 0, { unlit: true });
    if (S.awn) {
      const ax0 = sw.x0 - 0.15, ax1 = sw.x1 + 0.15, ay = sw.y1 + 0.18, depth = 1.15, drop = 0.55;
      const am = b.lam(`awn${S.awn.join()}`, { map: b.tex(awningTex(S.awn[0], S.awn[1])), side: THREE.DoubleSide });
      const slope = Math.hypot(depth, drop);
      const a = b.mesh(G, new THREE.PlaneGeometry(ax1 - ax0, slope), am); a.position.set((ax0 + ax1) / 2, ay - drop / 2, depth / 2); a.rotation.x = -Math.atan2(depth, drop);
      const vm = b.lam(`val${S.awn.join()}`, { map: b.tex(valanceTex(S.awn[0], S.awn[1])), side: THREE.DoubleSide, transparent: true, alphaTest: 0.3 });
      const v = b.mesh(G, new THREE.PlaneGeometry(ax1 - ax0, 0.2), vm); v.position.set((ax0 + ax1) / 2, ay - drop - 0.1, depth + 0.002);
      for (const x of [ax0, ax1]) b.box(G, dark, x - 0.012, x + 0.012, ay - drop, ay, depth - 0.02, depth, false);
    }
  } else if (B.ground.kind === "door") {
    const d = gh[0];
    b.box(G, b.col("#5a3a2a"), d.x0, d.x1, SW, d.y1, -0.32, -0.26);
    const dg = b.mesh(G, new THREE.PlaneGeometry(0.8, 1.1), b.lam("doorGlass", { color: "#3a4a6a", roughness: 0.1, metalness: 0.2 }), false, true); dg.position.set(doorX, SW + 1.6, -0.255);
    b.box(G, b.pbr("plinth", "concrete_floor", { tint: "#a8a0a0", rep: 1 }), d.x0 - 0.3, d.x1 + 0.3, 0, SW + 0.12, 0, 0.45, false);
    b.box(G, trim, d.x0 - 0.18, d.x1 + 0.18, d.y1, d.y1 + 0.22, 0, 0.18);
    b.box(G, b.col("#c8c4d0"), d.x1 + 0.2, d.x1 + 0.4, SW + 1.2, SW + 1.55, 0, 0.04);
    for (const h of gh.slice(1)) {
      const gm2 = b.mesh(G, new THREE.PlaneGeometry(h.x1 - h.x0, h.y1 - h.y0), glassFor(B.seed % 5), false, true); gm2.position.set((h.x0 + h.x1) / 2, (h.y0 + h.y1) / 2, -0.18);
      for (let k = 0; k < 5; k++) b.box(G, dark, h.x0 + 0.1 + k * ((h.x1 - h.x0 - 0.2) / 4) - 0.015, h.x0 + 0.1 + k * ((h.x1 - h.x0 - 0.2) / 4) + 0.015, h.y0, h.y1, -0.04, -0.01, false);
      b.box(G, reveal, h.x0, h.x1, h.y0 - 0.02, h.y0, -0.2, 0.08, false);
    }
  }
  // ---- roof ----
  b.box(G, b.col("#7a6a76"), B.lx0, B.lx1, top - 0.05, top, -BD, 0, false);
  if (B.roof === "tiles") gable(b, G, B.lx0, B.lx1, -BD, 0, top, 2.6);
  else if (B.roof === "flat") {
    for (const [a, c, z0, z1] of [[B.lx0, B.lx1, -BD, -BD + 0.25], [B.lx0, B.lx0 + 0.25, -BD, 0], [B.lx1 - 0.25, B.lx1, -BD, 0]] as const) b.box(G, trim, a, c, top, top + 0.42, z0, z1, false);
    if (B.clutter !== false) roofClutter(b, G, B.lx0, B.lx1, top, -BD + 0.3, -0.4, B.seed);
  }
  return G;
};

// ---------------- the street ----------------
export const BAD_BLD: Bld = { lx0: -6, lx1: 6, floors: 2, wall: "#d8c0a8", skin: "damaged", ground: { kind: "custom", holes: [] }, seed: 9, roof: "tiles", shut: "#5a2a2a" };
/** an old wall lantern (iron arm + glass box with a warm bulb), facing (nx, nz) */
export const wallLantern = (b: Builder, G: THREE.Object3D, x: number, y: number, z: number, nx: number, nz: number) => {
  const iron = b.col("#1e1a20");
  const ax = x + nx * 0.32, az = z + nz * 0.32;
  b.box(G, iron, Math.min(x, ax) - 0.02, Math.max(x, ax) + 0.02, y + 0.28, y + 0.32, Math.min(z, az) - 0.02, Math.max(z, az) + 0.02, false);
  b.box(G, iron, ax - 0.13, ax + 0.13, y + 0.22, y + 0.28, az - 0.13, az + 0.13, false);
  const gl = b.basic("lanternGlass", { color: new THREE.Color("#ffd28a").multiplyScalar(2.4) });
  const o = b.mesh(G, new THREE.BoxGeometry(0.2, 0.3, 0.2), gl, false, false); o.position.set(ax, y + 0.07, az); o.layers.set(NOINK);
  b.box(G, iron, ax - 0.12, ax + 0.12, y - 0.1, y - 0.08, az - 0.12, az + 0.12, false);
};
const kuzeySirasi = (A: SetAyari): Bld[] => [
  { lx0: -70, lx1: -58, floors: 5, wall: "#e8c9a0", skin: "stucco", ground: { kind: "door" }, seed: 1, roof: "flat", shut: "#4a8a6a", balc: true },
  { lx0: -58, lx1: -46, floors: 4, wall: "#e0a890", skin: "brick", ground: { kind: "shop", name: "TERZİ", bg: "#3a4a6a", fg: "#f4ead8", disp: "terzi", awn: ["#3a4a6a", "#f4ead8"] }, seed: 2, roof: "tiles" },
  { lx0: -46, lx1: -36, floors: 5, wall: "#d8b0a0", skin: "plaster", ground: { kind: "door" }, seed: 3, roof: "flat", shut: "#6a4a3a", balc: true },
  { lx0: -36, lx1: -26, floors: 4, wall: "#b8c8d8", skin: "stucco", ground: { kind: "shop", name: "BERBER", bg: "#c8443a", fg: "#ffffff", disp: "berber", awn: ["#c8443a", "#f4f1ea"] }, seed: 4, roof: "flat", shut: "#3a5a8a" },
  // Ece's building: 6 storeys, her flat is the top floor, middle bay (the big bare window, sets_home.ts)
  { lx0: -26, lx1: -17, floors: 6, wall: "#efd8b0", skin: "stucco", ground: { kind: "shop", name: "KİTAPÇI", bg: "#2f4a3a", fg: "#f4ead8", disp: "kitap", awn: ["#2f4a3a", "#e8d8b0"] }, seed: 5, roof: "flat", shut: "#2f4a3a", balc: true },
  { lx0: -17, lx1: -9, floors: 4, wall: "#d8a890", skin: "brick", ground: { kind: "shop", name: "MANAV", bg: "#5a8a3a", fg: "#ffffff", disp: "manav", awn: ["#5a8a3a", "#f4f1ea"] }, seed: 6, roof: "tiles" },
  // ---- orta (x -9..4): setler.orta'ya göre ----
  ...(A.orta === "ev" ? [
    { lx0: -9, lx1: -4, floors: 5, wall: "#c8d8c0", skin: "stucco", ground: { kind: "door" }, seed: 7, roof: "flat", shut: "#4a6a8a", balc: true },
    { lx0: -4, lx1: 4, floors: 4, wall: "#e8c8a8", skin: "plaster", ground: { kind: "custom", holes: [EV.win, EV.door] }, seed: 8, roof: "tiles", shut: "#3f7a54" },
  ] : A.orta === "dukkan" ? [
    { lx0: -9, lx1: DUKKAN[0].x0, floors: 5, wall: "#c8d8c0", skin: "stucco", ground: { kind: "door" }, seed: 7, roof: "flat", shut: "#4a6a8a", balc: true },
    ...DUKKAN.map((D, i) => ({ lx0: D.x0, lx1: D.x1, floors: [4, 5, 4][i], wall: ["#e8c8a8", "#d8b8c8", "#c8d0e0"][i], skin: (["plaster", "stucco", "brick"] as const)[i], ground: { kind: "custom" as const, holes: [D.open] }, seed: [8, 14, 15][i], roof: (["flat", "flat", "tiles"] as const)[i], shut: ["#3f7a54", "#4a5a8a", "#7a4a3a"][i], balc: i === 1 })),
  ] : [
    { lx0: -9, lx1: -2.5, floors: 5, wall: "#c8d8c0", skin: "stucco", ground: { kind: "shop", name: "ÇİÇEKÇİ", bg: "#c86aa8", fg: "#ffffff", disp: "cicek", awn: ["#c86aa8", "#ffffff"] }, seed: 7, roof: "flat", shut: "#4a6a8a", balc: true },
    { lx0: -2.5, lx1: 4, floors: 4, wall: "#e8c8a8", skin: "plaster", ground: { kind: "door" }, seed: 8, roof: "tiles", shut: "#3f7a54" },
  ] as Bld[]) as Bld[],
  ...(A.kafe ? [] : [{ lx0: 4, lx1: 12, floors: 4, wall: "#ecdcc4", skin: "stucco", ground: { kind: "door" }, seed: 9, roof: "flat", shut: "#2f5a4a", balc: true }] as Bld[]),
  { lx0: 20.5, lx1: 30, floors: 5, wall: "#e8c0a0", skin: "stucco", ground: { kind: "shop", name: "FIRIN", bg: "#8a4a2a", fg: "#fff1d8", disp: "firin", awn: ["#8a4a2a", "#fff1d8"] }, seed: 10, roof: "flat", shut: "#7a4a6a", balc: true },
  { lx0: 30, lx1: 42, floors: 4, wall: "#c0c8b0", skin: "brick", ground: { kind: "door" }, seed: 11, roof: "tiles", shut: "#5a7a4a" },
  { lx0: 42, lx1: 54, floors: 5, wall: "#e8c8b8", skin: "plaster", ground: { kind: "shop", name: "ECZANE", bg: "#2aa860", fg: "#ffffff", disp: "eczane", awn: null }, seed: 12, roof: "flat", balc: true },
  { lx0: 54, lx1: 66, floors: 4, wall: "#d8c090", skin: "stucco", ground: { kind: "door" }, seed: 13, roof: "flat", shut: "#8a5a3a" },
];
export const CAFE_BLD: Bld = { lx0: 4, lx1: 12, floors: 4, wall: "#ecdcc4", skin: "stucco", ground: { kind: "custom", holes: [] }, seed: 9, roof: "flat", shut: "#2f5a4a", balc: true };
const S_ROW: { x0: number; x1: number; b: Omit<Bld, "lx0" | "lx1"> }[] = [
  { x0: -70, x1: -58, b: { floors: 4, wall: "#a8b8d8", skin: "stucco", ground: { kind: "door" }, seed: 21, roof: "tiles", shut: "#4a5a8a" } },
  { x0: -58, x1: -46, b: { floors: 5, wall: "#c9a0a0", skin: "plaster", ground: { kind: "shop", name: "KIRTASİYE", bg: "#e8a03a", fg: "#2a2a3a", disp: "kirtasiye", awn: ["#e8a03a", "#fff3dc"] }, seed: 22, roof: "flat", balc: true } },
  { x0: -46, x1: -36, b: { floors: 4, wall: "#e8d8b8", skin: "brick", ground: { kind: "door" }, seed: 23, roof: "flat", shut: "#6a3a3a" } },
  { x0: -36, x1: -28, b: { floors: 5, wall: "#d8c090", skin: "damaged", ground: { kind: "door" }, seed: 24, roof: "flat", balc: true } },
  // old two-storey İzmir houses with bay windows (cumba), under Ece's window
  { x0: -28, x1: -22.5, b: { floors: 2, wall: "#e8b8a0", skin: "plaster", ground: { kind: "door" }, seed: 25, roof: "tiles", shut: "#6a3a2a", cumba: true } },
  { x0: -22.5, x1: -17, b: { floors: 2, wall: "#b8d0c8", skin: "plaster", ground: { kind: "door" }, seed: 34, roof: "tiles", shut: "#3a5a6a", cumba: true } },
  { x0: -17, x1: -10.5, b: { floors: 2, wall: "#f0d8a8", skin: "plaster", ground: { kind: "door" }, seed: 26, roof: "tiles", shut: "#4a3a6a", cumba: true } },
  { x0: -10.5, x1: -4, b: { floors: 4, wall: "#b0a0c8", skin: "plaster", ground: { kind: "door" }, seed: 35, roof: "flat", balc: true, shut: "#4a3a6a" } },
  // building R (x -4..6): the rooftop cafe on top (sets_roof.ts builds the roof)
  { x0: -4, x1: 6, b: { floors: 4, wall: "#e8b8a0", skin: "brick", ground: { kind: "shop", name: "KİTAPÇI", bg: "#3a4a6a", fg: "#f4ead8", disp: "kitap", awn: ["#3a4a6a", "#f4ead8"] }, seed: 27, roof: "flat", shut: "#3a4a6a" } },
  { x0: 6, x1: 14.5, b: { floors: 5, wall: "#a0c0b0", skin: "stucco", ground: { kind: "shop", name: "ECZANE", bg: "#2aa860", fg: "#ffffff", disp: "eczane", awn: null }, seed: 28, roof: "flat", balc: true } },
  { x0: 14.5, x1: 22, b: { floors: 4, wall: "#e0b0a0", skin: "brick", ground: { kind: "door" }, seed: 29, roof: "tiles", shut: "#5a6a3a" } },
  { x0: 22, x1: 32, b: { floors: 5, wall: "#c8a8b8", skin: "plaster", ground: { kind: "shop", name: "BAKKAL", bg: "#c8443a", fg: "#fff3dc", disp: "manav", awn: ["#c8443a", "#fff3dc"] }, seed: 30, roof: "flat", balc: true } },
  { x0: 32, x1: 44, b: { floors: 4, wall: "#a8b8d8", skin: "stucco", ground: { kind: "door" }, seed: 31, roof: "flat", shut: "#3a4a6a" } },
  { x0: 44, x1: 56, b: { floors: 5, wall: "#e8d0a0", skin: "damaged", ground: { kind: "door" }, seed: 32, roof: "tiles" } },
  { x0: 56, x1: 68, b: { floors: 4, wall: "#c0d0b8", skin: "plaster", ground: { kind: "door" }, seed: 33, roof: "flat", balc: true } },
];

export const tree = (b: Builder, G: THREE.Object3D, x: number, z: number, h: number, kind = "tree_oak") => {
  b.box(G, b.col("#6a5a50"), x - 0.55, x + 0.55, 0, SW + 0.02, z - 0.55, z + 0.55, false);
  b.box(G, b.col("#4a3a2a"), x - 0.48, x + 0.48, SW + 0.02, SW + 0.025, z - 0.48, z + 0.48, false);
  return b.kitAt(G, kind, { h }, x, SW, z, hh(x, z) * 6, { leafsGreen: "#5aa04a", woodBark: "#7a5236", grass: "#5aa84a" });
};
/** a parked scooter (vespa-like), procedural */
const scooter = (b: Builder, G: THREE.Object3D, x: number, z: number, yaw: number, col: string) => {
  const g = new THREE.Group(); g.position.set(x, SW, z); g.rotation.y = yaw; G.add(g);
  const body = b.col(col), ink = b.col("#24222c"), chrome = b.lam("chrome", { color: "#d8dce4", roughness: 0.25, metalness: 0.8 });
  for (const dx of [-0.55, 0.55]) { const w = b.mesh(g, new THREE.TorusGeometry(0.2, 0.07, 10, 22), ink); w.position.set(dx, 0.22, 0); }
  const shell = b.mesh(g, new THREE.SphereGeometry(0.32, 16, 12), body); shell.scale.set(1.5, 0.95, 0.85); shell.position.set(-0.32, 0.5, 0);
  b.box(g, body, -0.15, 0.4, 0.22, 0.32, -0.2, 0.2);
  const shield = b.mesh(g, new THREE.CylinderGeometry(0.22, 0.26, 0.85, 14, 1, false, -1.2, 2.4), body); shield.position.set(0.48, 0.62, 0); shield.rotation.z = 0.2;
  b.box(g, b.col("#3a2a2a"), -0.62, -0.05, 0.78, 0.86, -0.17, 0.17);
  b.cyl(g, chrome, 0.56, 0.9, 0, 0.025, 0.42, 8);
  b.box(g, chrome, 0.53, 0.6, 1.3, 1.34, -0.34, 0.34);
  const lamp = b.mesh(g, new THREE.SphereGeometry(0.07, 10, 8), b.col("#fff6d8", ["#fff6d8", 0.3])); lamp.position.set(0.62, 1.22, 0);
  const fend = b.mesh(g, new THREE.SphereGeometry(0.24, 12, 8, 0, Math.PI * 2, 0, 1.2), body); fend.position.set(0.55, 0.3, 0);
  return g;
};
/** a date palm: a slightly curved ringed trunk (stacked tapered segments) + a crown of drooping fronds (alpha-cut
 *  textured strips bent down along their length) + a few date clusters */
export const palm = (b: Builder, G: THREE.Object3D, x: number, y: number, z: number, h: number, seed = 1) => {
  const g = new THREE.Group(); g.position.set(x, y, z); G.add(g);
  const bark = b.lam("palmBark", { color: "#9a7a58", roughness: 0.95 }), ring = b.lam("palmRing", { color: "#7a5a40", roughness: 0.95 });
  const lean = (hh(seed, 3) - 0.5) * 0.5, ld = hh(seed, 4) * 6.28, n = 10;
  let px = 0, pz = 0;
  for (let i = 0; i < n; i++) {
    const t = i / n, t1 = (i + 1) / n, r0 = 0.24 - 0.07 * t, r1 = 0.24 - 0.07 * t1, seg = h / n;
    const off = (u: number) => lean * u * u * h * 0.25;
    const x0 = Math.cos(ld) * off(t), z0 = Math.sin(ld) * off(t), x1 = Math.cos(ld) * off(t1), z1 = Math.sin(ld) * off(t1);
    const c = b.mesh(g, new THREE.CylinderGeometry(r1, r0, seg, 10), i % 2 ? bark : ring); c.position.set((x0 + x1) / 2, t * h + seg / 2, (z0 + z1) / 2);
    c.rotation.z = -Math.atan2(x1 - x0, seg); c.rotation.x = Math.atan2(z1 - z0, seg);
    px = x1; pz = z1;
  }
  const fm = b.lam("frond", { map: b.tex(frondTex()), alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.8 });
  const fg = (() => { const geo = new THREE.PlaneGeometry(0.62, 2.5, 1, 10); const pa = geo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pa.count; i++) { const v = (pa.getY(i) + 1.25) / 2.5; pa.setXYZ(i, pa.getX(i), v * 2.2, -0.9 * v * v); }
    geo.computeVertexNormals(); return geo; })();
  const top = new THREE.Vector3(px, h, pz), nf = 13;
  for (let i = 0; i < nf; i++) {
    const a = (i / nf) * Math.PI * 2 + hh(seed, i) * 0.4, up = i % 3 === 0 ? 0.55 : 0.15 + 0.25 * hh(seed, i + 9);
    const f = new THREE.Mesh(fg, fm); f.castShadow = true; f.position.copy(top);
    f.rotation.order = "YXZ"; f.rotation.set(-Math.PI / 2 + up + 0.6, a, 0); g.add(f);
  }
  for (let k = 0; k < 3; k++) { const d = b.mesh(g, new THREE.SphereGeometry(0.16, 8, 6), b.col("#c8843a")); d.scale.set(1, 1.5, 1); const a = k * 2.1; d.position.set(px + Math.cos(a) * 0.22, h - 0.3, pz + Math.sin(a) * 0.22); }
  b.mesh(g, new THREE.SphereGeometry(0.26, 10, 8), b.col("#6a7a3a")).position.copy(top);
  return g;
};
/** a street lamp: pole, arm, a lantern head (3D), a warm spot (for the sunset / interior-less states it is off) */
export const lamp = (b: Builder, G: THREE.Object3D, x: number, z: number, dir: number) => {
  const pole = b.col("#2e2c3e");
  b.cyl(G, pole, x, SW, z, 0.075, 0.5, 10, 0.1);
  b.cyl(G, pole, x, SW, z, 0.05, 4.6, 10, 0.06);
  const hz = z + dir * 0.7;
  b.box(G, pole, x - 0.03, x + 0.03, SW + 4.45, SW + 4.52, Math.min(z, hz), Math.max(z, hz));
  b.cyl(G, pole, x, SW + 4.0, hz, 0.02, 0.45, 6);
  b.cyl(G, pole, x, SW + 4.02, hz, 0.18, 0.08, 12, 0.12);
  b.cyl(G, b.col("#fff2d8", ["#ffd8a0", 0.6]), x, SW + 3.72, hz, 0.12, 0.3, 12, 0.16);
  b.cyl(G, pole, x, SW + 3.66, hz, 0.1, 0.06, 12);
};
const bench = (b: Builder, G: THREE.Object3D, x: number, z: number, yaw: number) => b.kitAt(G, "bench", { w: 1.6 }, x, SW, z, yaw, { wood: "#9a6a4a" });
const bike = (b: Builder, G: THREE.Object3D, x: number, z: number, yaw = 0, col = "#d8604a") => {
  const g = new THREE.Group(); g.position.set(x, SW, z); g.rotation.y = yaw; G.add(g);
  const ink = b.col("#2a2a36"), fr = b.col(col);
  for (const dx of [-0.52, 0.52]) { const w = b.mesh(g, new THREE.TorusGeometry(0.33, 0.025, 8, 28), ink); w.position.set(dx, 0.34, 0); }
  const bar = (a: [number, number], c: [number, number], m = fr) => {
    const len = Math.hypot(c[0] - a[0], c[1] - a[1]), o = b.mesh(g, new THREE.CylinderGeometry(0.022, 0.022, len, 6), m);
    o.position.set((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, 0); o.rotation.z = Math.atan2(c[1] - a[1], c[0] - a[0]) - Math.PI / 2;
  };
  bar([-0.52, 0.34], [-0.05, 0.34]); bar([-0.05, 0.34], [-0.2, 0.82]); bar([-0.52, 0.34], [-0.2, 0.82]); bar([-0.2, 0.82], [0.38, 0.8]);
  bar([-0.05, 0.34], [0.38, 0.8]); bar([0.52, 0.34], [0.38, 0.95]); bar([0.3, 0.98], [0.5, 0.98], ink);
  b.box(g, ink, -0.3, -0.1, 0.84, 0.88, -0.06, 0.06);
  b.box(g, b.col("#c89a5a"), 0.48, 0.78, 0.82, 1.0, -0.15, 0.15);
};
const planter = (b: Builder, G: THREE.Object3D, x: number, z: number) => { b.box(G, b.col("#5a6070"), x - 0.4, x + 0.4, SW, SW + 0.5, z - 0.25, z + 0.25); b.kitAt(G, "plant_bushDetailed", { h: 0.7 }, x, SW + 0.45, z, 0, { grass: "#5aa84a" }); };

export const CAR_KINDS = ["sedan", "taxi", "hatchback-sports", "suv", "van", "delivery", "sedan-sports"];

/** belediye otobüsü: 9 m, -x yönüne gider (burnu x = 0'da), kapısı kuzey (kaldırım) tarafında, içi ışıklı */
const otobus = (b: Builder, G: THREE.Object3D) => {
  const O = fixed(new THREE.Group()); G.add(O);
  const L = 9, W = 1.2, y0 = 0.42, y1 = 2.95, red = b.lam("busRed", { color: "#d8342e", roughness: 0.35 }), cream = b.col("#f6efe0"), dark = b.col("#1e1a26");
  const win = b.basic("busWin", { color: new THREE.Color("#ffdf9a").multiplyScalar(1.25) }), lamp = b.basic("busLamp", { color: new THREE.Color("#fff2c8").multiplyScalar(3) });
  const D0 = 0.75, D1 = 1.95;                                                    // ön kapı x aralığı
  b.box(O, red, 0, L, y0, 1.25, -W + 0.04, W); b.box(O, cream, 0, L, 1.25, 1.4, -W + 0.02, W + 0.02); b.box(O, red, 0, L, 2.35, y1, -W, W); b.box(O, cream, 0.1, L - 0.1, y1, y1 + 0.12, -W + 0.15, W - 0.15);
  b.box(O, win, 0.06, L - 0.06, 1.4, 2.35, -W + 0.1, W - 0.1, false);
  for (const z of [-W + 0.02, W - 0.02]) for (let x = z < 0 ? D1 + 0.1 : 0; x <= L; x += 1.28) b.box(O, dark, x - 0.06, x + 0.06, 1.38, 2.37, z - 0.05, z + 0.05, false);
  b.box(O, win, D0, D1, y0 + 0.05, 2.35, -W - 0.015, -W + 0.06, false); b.box(O, dark, D0 - 0.07, D0, y0, 2.42, -W - 0.04, -W + 0.05, false); b.box(O, dark, D1, D1 + 0.07, y0, 2.42, -W - 0.04, -W + 0.05, false);
  b.box(O, dark, -0.03, 0.02, 1.3, 2.4, -W + 0.12, W - 0.12, false); b.box(O, b.col("#9fc4e8"), -0.045, -0.02, 1.36, 2.34, -W + 0.18, W - 0.18, false);
  b.picture(O, hatTex("25  SAHİL"), -0.035, 2.66, 0, 1.7, 0.3, -Math.PI / 2, { unlit: true }); b.picture(O, hatTex("25  SAHİL"), 3.2, 2.66, -W - 0.012, 1.7, 0.3, Math.PI, { unlit: true });
  for (const z of [-0.8, 0.8]) b.cyl(O, lamp, -0.02, 0.72, z, 0.12, 0.05, 14).rotation.z = Math.PI / 2;
  for (const x of [2.9, 7.1]) for (const z of [-W + 0.06, W - 0.06]) { const w = b.cyl(O, dark, x, 0.1, z, 0.46, 0.26, 20); w.rotation.x = Math.PI / 2; w.position.y = 0.46; const h = b.cyl(O, cream, x, 0.1, z + Math.sign(z) * 0.14, 0.2, 0.02, 16); h.rotation.x = Math.PI / 2; h.position.y = 0.46; }
  return O;
};
export const buildSokak = (b: Builder, A: SetAyari): Parts => {
  const G = new THREE.Group(), lights: THREE.Light[] = [], dyn: Record<string, THREE.Object3D> = {};
  b.root.add(G);
  // ---- ground: road (asphalt), pavements (herringbone pavers), curbs, markings ----
  const asph = b.pbr("asphalt", "asphalt_02", { tint: "#c8c8d4", rep: 1, normal: 1.3 });
  const pav = b.pbr("pavers", "herringbone_pavement", { tint: "#e8dcd0", rep: 1, normal: 1.0 });
  b.floorY(G, asph, { x0: -90, x1: 90, y0: 3, y1: 10 }, 0, 1, meters(4));
  b.floorY(G, asph, { x0: 14.5, x1: 20.5, y0: -60, y1: 3 }, 0, 1, meters(4));
  const walk = (x0: number, x1: number, z0: number, z1: number) => {
    const o = b.box(G, pav, x0, x1, 0, SW, z0, z1, false); o.receiveShadow = true;
    const u = o.geometry.attributes.uv as THREE.BufferAttribute;
    for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * Math.abs(x1 - x0) / 2.2, u.getY(i) * Math.abs(z1 - z0) / 2.2);
  };
  walk(-90, 14.5, 0, 3); walk(20.5, 90, 0, 3); walk(-90, 90, 10, 13); walk(12, 14.5, -60, 0); walk(20.5, 23, -60, 0);
  const curb = b.pbr("curb", "concrete_floor", { tint: "#d8d4dc", rep: 1 });
  b.box(G, curb, -90, 14.5, 0, SW + 0.015, 2.82, 3.0, false); b.box(G, curb, 20.5, 90, 0, SW + 0.015, 2.82, 3.0, false);
  b.box(G, curb, -90, 90, 0, SW + 0.015, 10, 10.18, false);
  b.box(G, curb, 14.32, 14.5, 0, SW + 0.015, -60, 3, false); b.box(G, curb, 20.5, 20.68, 0, SW + 0.015, -60, 3, false);
  const white = b.col("#ece8e0");
  for (let x = -88; x < 88; x += 4) if (x < 13 || x > 22) b.box(G, white, x, x + 2, 0, 0.012, 6.42, 6.58, false);
  for (let z = 3.4; z < 9.8; z += 0.8) b.box(G, white, 15.0, 20.0, 0, 0.012, z, z + 0.42, false);    // zebra at the side street
  for (let z = 3.4; z < 9.8; z += 0.8) b.box(G, white, -12.6, -10.2, 0, 0.012, z, z + 0.42, false);
  // a manhole + drain grates
  for (const [x, z] of [[-6, 6.2], [9, 7.6], [-30, 5.2]] as const) b.cyl(G, b.col("#5a5a64"), x, 0, z, 0.38, 0.016, 18);
  // ---- buildings ----
  for (const B of kuzeySirasi(A)) building(b, G, P_N, B);
  for (const s of S_ROW) building(b, G, P_S, { ...s.b, lx0: -s.x1, lx1: -s.x0 } as Bld);
  // the side street: the cafe block's back neighbours (west, facing +x) and the east side (facing -x)
  building(b, G, P_W, { lx0: 11, lx1: 24, floors: 4, wall: "#d8c8b0", skin: "stucco", ground: { kind: "door" }, seed: 41, roof: "flat", shut: "#4a6a5a", balc: true });
  building(b, G, P_W, { lx0: 24, lx1: 38, floors: 5, wall: "#c8a090", skin: "brick", ground: { kind: "shop", name: "KUAFÖR", bg: "#c86aa8", fg: "#ffffff", disp: "berber", awn: ["#c86aa8", "#ffffff"] }, seed: 42, roof: "tiles" });
  building(b, G, P_E, { lx0: -38, lx1: -24, floors: 4, wall: "#b8c8a8", skin: "plaster", ground: { kind: "door" }, seed: 43, roof: "flat", shut: "#6a4a3a" });
  building(b, G, P_E, { lx0: -24, lx1: -11, floors: 5, wall: "#e8c8a8", skin: "stucco", ground: { kind: "door" }, seed: 44, roof: "flat", balc: true });
  // ---- street furniture ----
  for (const x of [-62, -44, -26, -6, 23, 41, 59]) lamp(b, G, x, 2.62, -1);
  for (const x of [-53, -35, -15, 5, 30, 50]) lamp(b, G, x, 10.38, 1);
  for (const [x, z, h] of [[-50, 2.3, 5.5], [-31, 2.3, 5.0], [26, 2.3, 5.2], [46, 2.3, 5.6], [-40, 10.75, 5.3], [-10, 10.7, 5.0], [38, 10.75, 5.2], [21.6, -16, 5.4]] as const)
    tree(b, G, x, z, h, (x * 7) % 3 > 1 ? "tree_default" : "tree_oak");
  bench(b, G, -18, 10.55, Math.PI); bench(b, G, 33, 0.55, 0);
  for (const [x, z] of [[-24, 2.6], [8, 10.4], [36, 10.4]] as const) b.kitAt(G, "trashcan", { h: 0.75 }, x, SW, z);
  for (let x = -60; x < 60; x += 3.2) if (x > 16 || x < -30) b.cyl(G, b.col("#3a3a46"), x, SW, 2.88, 0.05, 0.7, 8); // none where Deniz walks / the cart stands
  bike(b, G, -35.5, 2.55, 0.15, "#3a8ad8"); bike(b, G, -36.6, 2.5, -0.1, "#d8604a"); bike(b, G, 24, 2.55, 0.1, "#5ab070");
  scooter(b, G, -12.4, 2.45, 0.08, "#9ad8c8"); scooter(b, G, -14.6, 10.5, Math.PI - 0.1, "#f2c060");
  planter(b, G, 22, 0.45); planter(b, G, -20.2, 12.55); planter(b, G, -24.0, 12.55);
  // palms (İzmir): on the south pavement under Ece's window, by the cafe corner, along the south kerb
  // (İstanbul, not İzmir): plane / oak trees instead of the palms
  for (const [x, z, h] of [[-25.2, 11.5, 6.4], [-13.5, 11.5, 6.0], [13.4, 2.45, 6.6], [8.6, 11.5, 6.8], [-7.6, 2.4, 5.8], [24.5, 11.5, 6.5]] as const) tree(b, G, x, z, h, (Math.round(x) % 2) ? "tree_oak" : "tree_default");
  // overhead wires across the street + bunting over the side street
  const wire = b.col("#1e1c26");
  for (const [x0, x1, y] of [[-40, -34, 7.6], [-8, -4, 8.2], [24, 30, 7.4], [44, 50, 8.0]] as const) {
    const pts: THREE.Vector3[] = []; for (let i = 0; i <= 20; i++) { const t = i / 20; pts.push(new THREE.Vector3(x0 + (x1 - x0) * t, y - 0.9 * 4 * t * (1 - t), 0.05 + 12.9 * t)); }
    b.mesh(G, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 20, 0.012, 4), wire, false, false);
  }
  // parked cars (south kerb + a few on the north kerb west of the cafe)
  const parked: [number, number, number, string][] = [[-46, 9.0, 0, "sedan"], [-40.5, 9.0, 0, "hatchback-sports"], [-28, 9.05, 0, "suv"], [-21.5, 9.0, 0, "taxi"], [27, 9.0, 0, "van"], [33.5, 9.0, 0, "sedan"], [-52, 3.95, Math.PI, "sedan"], [-58.5, 3.95, Math.PI, "suv"]];
  parked.forEach(([x, z, yaw, k]) => b.kitAt(G, k, { d: k === "van" ? 4.8 : 4.2 }, x, 0, z, yaw + Math.PI / 2));
  // moving traffic: a pool of cars posed per frame (world.ts)
  const cars = fixed(new THREE.Group()); G.add(cars);
  CAR_KINDS.forEach((k, i) => { const c = b.kitAt(cars, k, { d: k === "van" || k === "delivery" ? 4.8 : 4.2 }, 0, 0, 0, 0); c.userData.kind = k; c.userData.i = i; });
  dyn.cars = cars;
  // lamp light pools for the evening (tagged; off by day)
  const L = spot("#ffbd78", 0, [0, 5, 2], [0, 0, 2], 1, 0.7, 14, 1.7); tag(lights, G, "streetN", L);
  // the two street lamps nearest the shops burn at night (x -6 north kerb, x 5 south kerb)
  tag(lights, G, "lampN", spot("#ffc890", 22, [-6, SW + 4.3, 1.92], [-5.5, 0, 2.6], 0.85, 0.8, 16, 1.6), spot("#ffc890", 18, [5, SW + 4.3, 11.08], [4.5, 0, 9.6], 0.85, 0.8, 16, 1.6),
    // kuzey kaldırımı okunur tutan iki ek havuz (dükkanların ve kafenin önü)
    spot("#ffcf98", 34, [0.5, SW + 5.2, 4.4], [0.5, 0, 1.0], 0.8, 0.9, 14, 1.5), spot("#ffcf98", 30, [7.5, SW + 5.2, 4.4], [7.5, 0, 1.0], 0.8, 0.9, 14, 1.5));
  // ---- otobüs durağı + otobüs (varsayılan gizli; hikaye.ts `dunya` ile gösterilir ve konumlanır) ----
  const durak = fixed(new THREE.Group()); durak.position.set(...DURAK); G.add(durak); dyn.durak = durak;
  b.cyl(durak, b.col("#8a90a4"), 0, 0, 0, 0.045, 2.9, 10); b.cyl(durak, b.col("#5a6070"), 0, 0, 0, 0.16, 0.05, 14);
  const lev = new THREE.Group(); lev.position.y = 2.35; lev.rotation.y = -0.7; durak.add(lev);                // levha hem yoldan hem kaldırımdan okunur
  b.box(lev, b.col("#e8ecf4"), -0.33, 0.33, -0.455, 0.455, 0.05, 0.09);
  b.picture(lev, durakTex(), 0, 0, 0.094, 0.62, 0.87, 0, { emissive: 0.45 }); b.picture(lev, durakTex(), 0, 0, 0.046, 0.62, 0.87, Math.PI, { emissive: 0.45 });
  dyn.otobus = otobus(b, G);
  void NOINK;
  return { group: G, lights, dyn };
};
