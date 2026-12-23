// Ground detail (the "lived-in" layer of the references: dust, crumbs, paper scraps, leaves, scuffs, stains, pebbles,
// bottle caps, gum dots): one painted atlas, scattered as flat quads merged into ONE mesh per area, lying a few mm
// above the floor (polygon offset, no depth write). Seeded, so both slots get the same layout.
import * as THREE from "three";
import { Builder } from "./build";
import { SW } from "../setler/olculer";

const hh = (i: number, s: number) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const CELLS = 4;
/** atlas cells: 0 dust, 1 crumpled paper, 2 receipt, 3 confetti, 4 leaf orange, 5 leaf green, 6 scuff, 7 coffee ring,
 *  8 crumbs, 9 pebbles, 10 straw wrapper, 11 grime blotch, 12 bottle cap, 13 sticky note, 14 gum dots, 15 sand */
const atlas = (() => {
  let cv: HTMLCanvasElement | null = null;
  return () => {
    if (cv) return cv;
    cv = document.createElement("canvas"); cv.width = cv.height = 1024;
    const g = cv.getContext("2d")!, S = 256;
    let seed = 7; const r = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    const cell = (i: number, fn: (cx: number, cy: number) => void) => { g.save(); const x = (i % CELLS) * S, y = Math.floor(i / CELLS) * S; g.beginPath(); g.rect(x, y, S, S); g.clip(); fn(x + S / 2, y + S / 2); g.restore(); };
    const blot = (cx: number, cy: number, rad: number, col: string, a: number) => { const gr = g.createRadialGradient(cx, cy, 0, cx, cy, rad); gr.addColorStop(0, col.replace("A", String(a))); gr.addColorStop(1, col.replace("A", "0")); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, rad, 0, 7); g.fill(); };
    cell(0, (cx, cy) => { for (let k = 0; k < 14; k++) blot(cx + (r() - 0.5) * 120, cy + (r() - 0.5) * 120, 30 + r() * 50, "rgba(120,100,80,A)", 0.16); for (let k = 0; k < 120; k++) { g.fillStyle = `rgba(90,70,60,${0.2 + r() * 0.3})`; g.fillRect(cx + (r() - 0.5) * 200, cy + (r() - 0.5) * 200, 2, 2); } });
    cell(1, (cx, cy) => { g.fillStyle = "#f4f0e6"; g.beginPath(); for (let k = 0; k < 11; k++) { const a = (k / 11) * 6.283, rr = 60 + r() * 40; g.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.closePath(); g.fill(); g.strokeStyle = "rgba(150,140,130,0.8)"; g.lineWidth = 3; for (let k = 0; k < 7; k++) { g.beginPath(); g.moveTo(cx + (r() - 0.5) * 90, cy + (r() - 0.5) * 90); g.lineTo(cx + (r() - 0.5) * 90, cy + (r() - 0.5) * 90); g.stroke(); } g.strokeStyle = "#3a2a3a"; g.lineWidth = 4; g.stroke(); });
    cell(2, (cx, cy) => { g.save(); g.translate(cx, cy); g.rotate(0.4); g.fillStyle = "#fbfaf2"; g.fillRect(-35, -100, 70, 200); for (let y = -85; y < 90; y += 16) { g.fillStyle = "rgba(60,60,70,0.55)"; g.fillRect(-25, y, 30 + r() * 20, 4); } g.strokeStyle = "#3a2a3a"; g.lineWidth = 3; g.strokeRect(-35, -100, 70, 200); g.restore(); });
    cell(3, (cx, cy) => { const cols = ["#ff5a7a", "#ffd23a", "#3ac8ff", "#7ae05a", "#c87aff", "#ff8a3a"]; for (let k = 0; k < 40; k++) { g.save(); g.translate(cx + (r() - 0.5) * 220, cy + (r() - 0.5) * 220); g.rotate(r() * 6); g.fillStyle = cols[k % cols.length]; g.fillRect(-7, -4, 14, 8); g.restore(); } });
    const leaf = (cx: number, cy: number, col: string, vein: string) => { g.save(); g.translate(cx, cy); g.rotate(r() * 6); g.fillStyle = col; g.beginPath(); g.moveTo(0, -80); g.quadraticCurveTo(60, -10, 0, 80); g.quadraticCurveTo(-60, -10, 0, -80); g.fill(); g.strokeStyle = vein; g.lineWidth = 4; g.beginPath(); g.moveTo(0, -75); g.lineTo(0, 95); g.stroke(); g.strokeStyle = "#3a2a2a"; g.lineWidth = 3; g.beginPath(); g.moveTo(0, -80); g.quadraticCurveTo(60, -10, 0, 80); g.quadraticCurveTo(-60, -10, 0, -80); g.stroke(); g.restore(); };
    cell(4, (cx, cy) => leaf(cx, cy, "#e8903a", "#b8602a"));
    cell(5, (cx, cy) => leaf(cx, cy, "#8ab84a", "#5a8a3a"));
    cell(6, (cx, cy) => { g.strokeStyle = "rgba(40,30,40,0.35)"; g.lineCap = "round"; for (let k = 0; k < 4; k++) { g.lineWidth = 6 + r() * 8; g.beginPath(); g.arc(cx + (r() - 0.5) * 40, cy + (r() - 0.5) * 40, 50 + r() * 50, r() * 6, r() * 6 + 0.8); g.stroke(); } });
    cell(7, (cx, cy) => { g.strokeStyle = "rgba(110,60,30,0.45)"; g.lineWidth = 10; g.beginPath(); g.arc(cx, cy, 70, 0, 5.6); g.stroke(); blot(cx + 10, cy, 60, "rgba(120,70,40,A)", 0.18); });
    cell(8, (cx, cy) => { for (let k = 0; k < 60; k++) { g.fillStyle = r() < 0.5 ? "#d8a860" : "#b8803a"; g.beginPath(); g.arc(cx + (r() - 0.5) * 180, cy + (r() - 0.5) * 180, 3 + r() * 6, 0, 7); g.fill(); } });
    cell(9, (cx, cy) => { for (let k = 0; k < 26; k++) { const x = cx + (r() - 0.5) * 200, y = cy + (r() - 0.5) * 200, rr = 6 + r() * 14; g.fillStyle = ["#9a948c", "#7a746c", "#b8b0a4"][k % 3]; g.beginPath(); g.ellipse(x, y, rr, rr * 0.75, r() * 3, 0, 7); g.fill(); g.strokeStyle = "rgba(40,30,40,0.6)"; g.lineWidth = 2; g.stroke(); } });
    cell(10, (cx, cy) => { g.save(); g.translate(cx, cy); g.rotate(-0.7); g.fillStyle = "#f4f0ea"; g.fillRect(-100, -9, 200, 18); g.fillStyle = "#e84a4a"; for (let x = -95; x < 95; x += 24) g.fillRect(x, -9, 8, 18); g.restore(); });
    cell(11, (cx, cy) => { for (let k = 0; k < 8; k++) blot(cx + (r() - 0.5) * 80, cy + (r() - 0.5) * 80, 60 + r() * 50, "rgba(60,45,50,A)", 0.14); });
    cell(12, (cx, cy) => { g.fillStyle = "#c8c8d0"; g.beginPath(); g.arc(cx, cy, 34, 0, 7); g.fill(); g.strokeStyle = "#3a2a3a"; g.lineWidth = 5; g.stroke(); g.fillStyle = "#e84a3a"; g.beginPath(); g.arc(cx, cy, 22, 0, 7); g.fill(); });
    cell(13, (cx, cy) => { g.save(); g.translate(cx, cy); g.rotate(0.3); g.fillStyle = "#ffe868"; g.fillRect(-60, -60, 120, 120); g.strokeStyle = "#3a2a3a"; g.lineWidth = 4; g.strokeRect(-60, -60, 120, 120); g.restore(); });
    cell(14, (cx, cy) => { for (let k = 0; k < 9; k++) { g.fillStyle = "rgba(70,60,70,0.4)"; g.beginPath(); g.arc(cx + (r() - 0.5) * 180, cy + (r() - 0.5) * 180, 8 + r() * 6, 0, 7); g.fill(); } });
    cell(15, (cx, cy) => { for (let k = 0; k < 400; k++) { g.fillStyle = `rgba(${150 + r() * 40},${130 + r() * 30},${100 + r() * 20},${0.3 + r() * 0.4})`; g.fillRect(cx + (r() - 0.5) * 240, cy + (r() - 0.5) * 240, 3, 3); } });
    return cv;
  };
})();

type Spec = { kinds: number[]; weights: number[]; n: number; size: [number, number] };
const scatter = (b: Builder, key: string, x0: number, x1: number, z0: number, z1: number, y: number, seed: number, sp: Spec) => {
  const pos: number[] = [], uv: number[] = [], nor: number[] = [];
  const tot = sp.weights.reduce((a, c) => a + c, 0);
  for (let i = 0; i < sp.n; i++) {
    const x = x0 + (x1 - x0) * hh(i, seed), z = z0 + (z1 - z0) * hh(i, seed + 1);
    let w = hh(i, seed + 2) * tot, kind = sp.kinds[0];
    for (let j = 0; j < sp.kinds.length; j++) { w -= sp.weights[j]; if (w <= 0) { kind = sp.kinds[j]; break; } }
    const big = kind === 0 || kind === 11 || kind === 15 || kind === 6;
    const s = (big ? 3.2 : 1) * (sp.size[0] + (sp.size[1] - sp.size[0]) * hh(i, seed + 3)) / 2, a = hh(i, seed + 4) * 6.283;
    const c = Math.cos(a) * s, sn = Math.sin(a) * s, yy = y + 0.002 + (big ? 0 : 0.002);
    const P = [[-c + sn, -sn - c], [c + sn, sn - c], [c - sn, sn + c], [-c - sn, -sn + c]].map(([dx, dz]) => [x + dx, yy, z + dz]);
    const u0 = (kind % CELLS) / CELLS, v0 = 1 - (Math.floor(kind / CELLS) + 1) / CELLS, du = 1 / CELLS;
    const T = [[u0, v0], [u0 + du, v0], [u0 + du, v0 + du], [u0, v0 + du]];
    for (const k of [0, 2, 1, 0, 3, 2]) { pos.push(...P[k]); uv.push(...T[k]); nor.push(0, 1, 0); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
  const m = b.lam("m3decal", { map: b.tex(atlas()), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, roughness: 0.95 });
  const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; mesh.renderOrder = 0.2; mesh.name = key; mesh.userData.nomerge = true;
  b.root.add(mesh);
  return mesh;
};

export const dressDecals = (b: Builder) => {
  scatter(b, "pave", -60, 40, 0.1, 2.85, SW, 37, { kinds: [4, 5, 1, 9, 12, 11, 2, 10, 0, 14], weights: [5, 3, 2, 3, 1, 4, 1, 1, 3, 2], n: 650, size: [0.08, 0.2] });
  scatter(b, "road", -60, 40, 3.2, 9.8, 0, 41, { kinds: [11, 9, 4, 1, 6, 0], weights: [5, 3, 2, 1, 3, 3], n: 380, size: [0.1, 0.24] });
  scatter(b, "paveS", -60, 40, 10.2, 12.9, SW, 53, { kinds: [4, 5, 1, 9, 11, 0, 14, 12], weights: [5, 3, 2, 3, 4, 3, 2, 1], n: 380, size: [0.08, 0.2] });
  scatter(b, "side", 12.1, 14.4, -30, 0, SW, 59, { kinds: [4, 5, 1, 11, 0, 14], weights: [4, 3, 2, 3, 3, 2], n: 160, size: [0.08, 0.2] });
};
