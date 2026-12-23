// the cafe (No 14, x 4..12): the building (sets_street building() with the shop window + door as
// holes), its front (deep green frame, brass, the KAFE board ringed by warm marquee bulbs, a striped awning, glass
// lettering FİLTRE KAHVE, the AÇIK sign, planters, two bistro tables, the A-frame chalkboard BUGÜN + the day), the
// pink "kahve" neon on the side-street wall, and the interior (S3): worn plank floor, cement-tile wainscot, plaster
// walls with prints, a brick back wall with dense shelves, the counter (espresso machine, grinder, register, cup
// tower, pastry case), the chalk menu (FİLTRE KAHVE), eight marble tables with two chairs each (Ece's by the window,
// the boy's 2.9 m across), cups / books / a laptop on them, the wall calendar with one week crossed out, pendants.
// Dyn parts: the door leaf, the chalkboard faces.
import * as THREE from "three";
import { Builder } from "../motor/build";
import { SW, GF, KAFE as CAFE, VITRIN as SHOPWIN, KAPI as DOOR, BAR as COUNTER, MASALAR as TABLES, SANDALYELER as CHAIRS, CALW, BOARD, TH } from "./olculer";
import { Parts, meters, point, tag, bulb, chair, neon, fixed } from "../motor/setkit";
import { building, CAFE_BLD, P_N } from "./sokak";
import { kafeSignTex, acikTex, menuTex, printTex, tileTex, glassLetteringTex, wallCalTex, chalkTex, KAFE_BG } from "../motor/tex_vg";
import { neonTex } from "../motor/tex2";
import { FONT } from "../motor/tex";
import { NOINK } from "../motor/ink";

const hh = (i: number, s: number) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };

export const buildKafe = (b: Builder): Parts => {
  const G = new THREE.Group(), lights: THREE.Light[] = [], dyn: Record<string, THREE.Object3D> = {};
  b.root.add(G);
  // ---- the building with the shop window + door cut out ----
  building(b, G, P_N, { ...CAFE_BLD, ground: { kind: "custom", holes: [{ x0: SHOPWIN.x0, x1: SHOPWIN.x1, y0: SHOPWIN.y0, y1: SHOPWIN.y1 }, { x0: DOOR.x0, x1: DOOR.x1, y0: SW, y1: DOOR.y1 }] } });
  const green = b.col(KAFE_BG), brass = b.lam("brass", { color: "#d8b060", roughness: 0.35, metalness: 0.7 }), dark = b.col("#1e2a26");
  // front cladding: deep green pilasters + stall riser + fascia
  b.box(G, green, 4.05, SHOPWIN.x0, SW, SW + 2.95, 0.0, 0.1); b.box(G, green, SHOPWIN.x1, DOOR.x0, SW, SW + 2.95, 0.0, 0.1); b.box(G, green, DOOR.x1, 11.95, SW, SW + 2.95, 0.0, 0.1);
  b.box(G, green, SHOPWIN.x0, SHOPWIN.x1, SW, SHOPWIN.y0, 0.0, 0.1);
  for (let x = SHOPWIN.x0 + 0.15; x < SHOPWIN.x1 - 0.5; x += 0.76) b.box(G, dark, x, x + 0.6, SW + 0.12, SHOPWIN.y0 - 0.12, 0.1, 0.12, false);
  for (const [a, c] of [[SHOPWIN.x0 - 0.05, SHOPWIN.x0], [SHOPWIN.x1, SHOPWIN.x1 + 0.05], [(SHOPWIN.x0 + SHOPWIN.x1) / 2 - 0.03, (SHOPWIN.x0 + SHOPWIN.x1) / 2 + 0.03]]) b.box(G, brass, a, c, SHOPWIN.y0, SHOPWIN.y1, -0.12, 0.04, false);
  b.box(G, brass, SHOPWIN.x0, SHOPWIN.x1, SHOPWIN.y1 - 0.05, SHOPWIN.y1, -0.12, 0.04, false); b.box(G, brass, SHOPWIN.x0 - 0.05, SHOPWIN.x1 + 0.05, SHOPWIN.y0, SHOPWIN.y0 + 0.06, -0.12, 0.14, false);
  // reveals between the facade and the interior wall
  for (const h of [SHOPWIN, { x0: DOOR.x0, x1: DOOR.x1, y0: SW, y1: DOOR.y1 }]) {
    b.box(G, green, h.x0, h.x1, h.y1, h.y1 + 0.01, -0.3, 0, false);
    b.box(G, green, h.x0 - 0.01, h.x0, h.y0, h.y1, -0.3, 0, false); b.box(G, green, h.x1, h.x1 + 0.01, h.y0, h.y1, -0.3, 0, false);
  }
  const glass = b.basic("cafeGlass", { color: "#e8f4ff", transparent: true, opacity: 0.08, depthWrite: false });
  const gp = b.mesh(G, new THREE.PlaneGeometry(SHOPWIN.x1 - SHOPWIN.x0, SHOPWIN.y1 - SHOPWIN.y0), glass, false, false); gp.position.set((SHOPWIN.x0 + SHOPWIN.x1) / 2, (SHOPWIN.y0 + SHOPWIN.y1) / 2, -0.05); gp.layers.set(NOINK);
  b.picture(G, glassLetteringTex(), (SHOPWIN.x0 + SHOPWIN.x1) / 2, SHOPWIN.y0 + 0.5, -0.045, 2.6, 0.65, 0, { unlit: true, transparent: true });
  // the door: hinge on its west jamb, opens inward (dyn)
  const hinge = fixed(new THREE.Group()); hinge.position.set(DOOR.x0 + 0.02, SW, -0.2); G.add(hinge);
  const dw = DOOR.x1 - DOOR.x0 - 0.04;
  b.box(hinge, green, 0, dw, 0, DOOR.y1 - SW - 0.02, -0.03, 0.03);
  const dgl = b.mesh(hinge, new THREE.PlaneGeometry(dw - 0.3, 1.55), b.lam("cafeDoorGlass", { color: "#9ab8c8", roughness: 0.08, metalness: 0.3, envMapIntensity: 1.5 }), false, false); dgl.position.set(dw / 2, 1.45, 0.032);
  b.box(hinge, brass, dw - 0.16, dw - 0.1, 0.85, 1.25, 0.03, 0.08);
  b.picture(hinge, acikTex(), dw / 2, 1.85, 0.035, 0.36, 0.2, 0, { unlit: true });
  dyn.door = hinge;
  // KAFE board on the fascia + marquee bulbs (dyn: they die on "bitiyor")
  b.box(G, green, 4.6, 11.4, SW + 2.95, SW + 3.62, 0.0, 0.18);
  b.picture(G, kafeSignTex(), 8.0, SW + 3.285, 0.185, 3.1, 0.66, 0, { unlit: true });
  const marq = fixed(new THREE.Group()); G.add(marq);
  const bOn = b.basic("marqOn", { color: new THREE.Color("#ffd89a").multiplyScalar(3.2) }), bOff = b.lam("marqOff", { color: "#3e3a36", roughness: 0.35 });
  marq.userData.on = bOn; marq.userData.off = bOff; dyn.marquee = marq;
  const bx0 = 6.35, bx1 = 9.65, by0 = SW + 2.98, by1 = SW + 3.6;
  const pts: [number, number][] = [];
  for (let i = 0; i <= 10; i++) { const x = bx0 + ((bx1 - bx0) * i) / 10; pts.push([x, by1], [x, by0]); }
  for (const x of [bx0, bx1]) pts.push([x, (by0 + by1) / 2]);
  pts.forEach(([x, y], i) => { const o = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), bOn); o.position.set(x, y, 0.22); o.userData.i = i; o.layers.set(NOINK); marq.add(o); });
  // awning over the shop window (terracotta / cream stripes) + brass rod
  const awnCv = document.createElement("canvas"); awnCv.width = 512; awnCv.height = 256;
  { const g = awnCv.getContext("2d")!; for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#fbf2e2" : "#c8553a"; g.fillRect(i * 64, 0, 64, 256); } }
  const awnM = b.lam("cafeAwn", { map: b.tex(awnCv), side: THREE.DoubleSide });
  const ax0 = SHOPWIN.x0 - 0.1, ax1 = SHOPWIN.x1 + 0.1, ay = SHOPWIN.y1 + 0.08, dep = 1.2, drop = 0.6;
  const aw = b.mesh(G, new THREE.PlaneGeometry(ax1 - ax0, Math.hypot(dep, drop)), awnM); aw.position.set((ax0 + ax1) / 2, ay - drop / 2, dep / 2 + 0.05); aw.rotation.x = -Math.atan2(dep, drop);
  for (let i = 0; i < 12; i++) { const s = b.mesh(G, new THREE.SphereGeometry(0.11, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), awnM); s.rotation.x = Math.PI; s.position.set(ax0 + 0.2 + i * ((ax1 - ax0 - 0.4) / 11), ay - drop + 0.005, dep + 0.05); s.scale.set(1, 0.9, 0.25); }
  b.cyl(G, brass, (ax0 + ax1) / 2, ay - drop - 0.02, dep + 0.05, 0.015, 0.03, 6).scale.set(1, 1, 1);
  // planters + a menu A-frame + a bike rack by the door
  for (const x of [4.35, 11.6]) { b.box(G, b.col("#2a3a34"), x - 0.25, x + 0.25, SW, SW + 0.55, 0.12, 0.62); b.kitAt(G, "plant_bushLarge", { h: 0.8 }, x, SW + 0.5, 0.37, 0, { grass: "#4f9a48" }); }
  b.kitAt(G, "pottedPlant", { h: 1.2 }, 11.65, SW, 1.0);
  // ---- the A-frame chalkboard by the door (dyn: two faces cross-fade the day PZT -> SALI -> ÇARŞAMBA) ----
  const ab = fixed(new THREE.Group()); ab.position.set(...BOARD); ab.rotation.y = 0.32; G.add(ab);
  const frameW = b.pbr("abWood", "dark_wooden_planks", { tint: "#d8a070", rep: 1 });
  const aTilt = 0.2, aH = 1.05;
  const legs = new THREE.Group(); ab.add(legs);
  for (const s2 of [-1, 1]) for (const sx of [-0.33, 0.33]) { const l = b.box(legs, frameW, sx - 0.025, sx + 0.025, 0, aH, -0.02, 0.02); l.position.z = s2 * 0.11; l.rotation.x = -s2 * aTilt; }
  const face0 = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.84), b.basic("chalk_PAZARTESİ", { map: b.tex(chalkTex("PAZARTESİ")) }));
  face0.position.set(0, aH / 2 + 0.02, 0.135); face0.rotation.x = -aTilt; ab.add(face0);
  const face1 = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.84), b.basic("chalk_SALI_t", { map: b.tex(chalkTex("SALI")), transparent: true, opacity: 0, depthWrite: false }));
  face1.position.set(0, aH / 2 + 0.02, 0.137); face1.rotation.x = -aTilt; face1.layers.set(NOINK); ab.add(face1);
  const back = b.box(ab, b.col("#26302e"), -0.31, 0.31, 0.1, aH - 0.05, -0.15, -0.13); back.rotation.x = aTilt;
  ab.userData.faces = [face0, face1]; dyn.board = ab;
  // two small bistro tables on the pavement under the awning (chairs facing the street)
  for (const x of [5.6, 7.5]) {
    b.cyl(G, b.col("#2a2a30"), x, SW, 0.72, 0.03, 0.72, 8); b.cyl(G, b.col("#2a2a30"), x, SW, 0.72, 0.2, 0.02, 14);
    b.cyl(G, b.lam("marble", { color: "#f4f0ea", roughness: 0.3 }), x, SW + 0.72, 0.72, 0.3, 0.03, 22);
    for (const s2 of [-1, 1]) chair(b, G, "chairRounded", 0.84, x + s2 * 0.45, SW, 0.72, x, 0.72, { wood: "#2f5a4a" });
    b.kitAt(G, "cup-saucer", { w: 0.15 }, x + 0.08, SW + 0.75, 0.68, 0.4);
  }
  // ---- the pink "kahve" neon wall (east side wall, x = 12, in the side street) ----
  const NEONW = { x: 12.0, z0: -5.6, z1: -0.6, y0: SW, y1: SW + 3.3 };
  const pink = b.pbr("neonWall", "red_brick_03", { tint: "#ffb0c8", rep: 1, normal: 1.2 });
  b.wallX(G, pink, { x0: NEONW.z0, x1: NEONW.z1, y0: NEONW.y0, y1: NEONW.y1 }, NEONW.x + 0.02, 1, (z, y) => [z / 1.7, y / 1.7]);
  b.box(G, b.col("#f4f1ea"), NEONW.x, NEONW.x + 0.08, NEONW.y1, NEONW.y1 + 0.1, NEONW.z0 - 0.05, NEONW.z1 + 0.05);
  neon(b, G, neonTex("kahve", ["kahve"], "#ff4fa0", { w: 1100, h: 420, board: null, font: FONT.hand }), NEONW.x + 0.06, SW + 2.25, (NEONW.z0 + NEONW.z1) / 2, 2.9, 1.1, Math.PI / 2, 1.9, true);
  for (const z of [NEONW.z0 + 0.3, NEONW.z1 - 0.3]) { b.cyl(G, b.col("#e8d8c8"), NEONW.x + 0.35, SW, z, 0.22, 0.45, 14, 0.18); b.kitAt(G, "plant_bushDetailed", { h: 0.75 }, NEONW.x + 0.35, SW + 0.42, z, 0, { grass: "#4f9a48" }); }
  // ---- the interior (S1) ----
  const C = CAFE, y = C.y0, H = C.y1 - y;
  const floor = b.pbr("cFloor", "wood_floor_worn", { tint: "#f0c8a0", rep: 1, normal: 1.0 });
  const plaster = b.pbr("cPlaster", "painted_plaster_wall", { tint: "#f2e2cc", rep: 1, normal: 1.1 });
  const brick = b.pbr("cBrick", "red_brick_03", { tint: "#f4c8b0", rep: 1, normal: 1.3 });
  const tiles = b.lam("cTiles", { map: b.tex(tileTex(), true), roughness: 0.55 });
  b.floorY(G, floor, { x0: C.x0, x1: C.x1, y0: C.z0, y1: C.z1 }, y, 1, meters(1.6));
  b.floorY(G, b.col("#f4efe6"), { x0: C.x0, x1: C.x1, y0: C.z0, y1: C.z1 }, C.y1, -1, meters(2)).castShadow = true;
  b.wallZ(G, brick, { x0: C.x0, x1: C.x1, y0: y, y1: C.y1 }, C.z0, 1, (x, yy) => [x / 1.7, yy / 1.7]);
  b.wallX(G, plaster, { x0: C.z0, x1: C.z1, y0: y, y1: C.y1 }, C.x0, 1, (z, yy) => [z / 2.6, yy / 2.6]);
  b.wallX(G, plaster, { x0: C.z0, x1: C.z1, y0: y, y1: C.y1 }, C.x1, -1, (z, yy) => [z / 2.6, yy / 2.6]);
  b.wallZ(G, plaster, { x0: C.x0, x1: C.x1, y0: y, y1: C.y1 }, C.z1, -1, (x, yy) => [x / 2.6, yy / 2.6], [{ x0: SHOPWIN.x0, x1: SHOPWIN.x1, y0: SHOPWIN.y0, y1: SHOPWIN.y1 }, { x0: DOOR.x0, x1: DOOR.x1, y0: y - 0.01, y1: DOOR.y1 }]);
  // cement-tile wainscot (side walls) + an oak rail, ceiling beams
  for (const [x, s] of [[C.x0, 1], [C.x1, -1]] as const) {
    const t = b.mesh(G, new THREE.PlaneGeometry(C.z1 - C.z0, 1.0), tiles); t.position.set(x + s * 0.012, y + 0.5, (C.z0 + C.z1) / 2); t.rotation.y = s * Math.PI / 2;
    const u = t.geometry.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * (C.z1 - C.z0) / 1.0, u.getY(i) * 1.0);
    b.box(G, b.col("#8a5a3a"), Math.min(x, x + s * 0.05), Math.max(x, x + s * 0.05), y + 1.0, y + 1.06, C.z0, C.z1, false);
  }
  for (let z = C.z0 + 0.9; z < C.z1; z += 1.6) b.box(G, b.pbr("cBeam", "dark_wooden_planks", { tint: "#d8a070", rep: 1 }), C.x0, C.x1, C.y1 - 0.2, C.y1, z, z + 0.18);
  // ---- the counter ----
  const K = COUNTER, Hc = K.h;
  const front = b.mesh(G, new THREE.PlaneGeometry(K.x1 - K.x0, Hc - y - 0.06), tiles); front.position.set((K.x0 + K.x1) / 2, (y + Hc - 0.06) / 2, K.z1 + 0.005);
  const fu = front.geometry.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < fu.count; i++) fu.setXY(i, fu.getX(i) * (K.x1 - K.x0), fu.getY(i) * (Hc - y));
  b.box(G, b.col("#c8a080"), K.x0, K.x1, y, Hc - 0.06, K.z0, K.z1 - 0.01);
  b.box(G, b.pbr("cTop", "wood_table_001", { tint: "#f0d8c0", rep: 1 }), K.x0 - 0.05, K.x1 + 0.05, Hc - 0.06, Hc, K.z0 - 0.05, K.z1 + 0.06);
  b.box(G, b.col("#c8a080"), K.x0, K.x0 + 0.85, y, Hc - 0.06, K.z1 - 0.01, K.z1 + 1.1);           // the short return
  b.box(G, b.pbr("cTop", "wood_table_001", { tint: "#f0d8c0", rep: 1 }), K.x0 - 0.05, K.x0 + 0.9, Hc - 0.06, Hc, K.z1, K.z1 + 1.15);
  // espresso machine (Kenney) + grinder + knock box + milk jugs
  b.kitAt(G, "kitchenCoffeeMachine", { w: 0.7 }, 9.6, Hc, K.z0 + 0.32, 0);
  b.cyl(G, b.col("#2a2a32"), 10.25, Hc, K.z0 + 0.3, 0.09, 0.28, 12); b.cyl(G, b.basic("beans", { color: "#5a3420" }), 10.25, Hc + 0.28, K.z0 + 0.3, 0.1, 0.16, 12, 0.06);
  const chrome = b.lam("chrome", { color: "#e0e4ea", roughness: 0.2, metalness: 0.85 });
  for (const dx of [0, 0.14]) b.cyl(G, chrome, 9.75 + dx, Hc, K.z1 - 0.15, 0.05, 0.12, 12, 0.04);
  // register + tip jar + card reader
  b.box(G, b.col("#e8e4dc"), 10.55, 10.97, Hc, Hc + 0.12, K.z0 + 0.3, K.z0 + 0.62);
  const scr = b.box(G, b.col("#2a2a36"), 10.58, 10.94, Hc + 0.12, Hc + 0.4, K.z0 + 0.5, K.z0 + 0.53); scr.rotation.x = -0.25;
  b.cyl(G, b.basic("tipjar", { color: "#e0f2fa", transparent: true, opacity: 0.4, depthWrite: false }), 10.75, Hc, K.z1 - 0.15, 0.07, 0.2, 14).layers.set(NOINK);
  // the cup tower (stacked paper cups) + lids
  for (let k = 0; k < 3; k++) for (let j = 0; j < 9; j++) b.cyl(G, b.col(k === 1 ? KAFE_BG : "#fbf6ec"), K.x0 + 0.25 + k * 0.17, Hc + j * 0.045, K.z1 + 0.6, 0.055, 0.05, 12, 0.042);
  // the pastry case: glass box with croissants, cookies, muffins
  b.box(G, b.col("#f4efe6"), 6.75, 7.75, Hc, Hc + 0.04, K.z1 - 0.62, K.z1 - 0.06);
  const pc = b.box(G, b.basic("caseGlass", { color: "#e8f4ff", transparent: true, opacity: 0.18, depthWrite: false }), 6.75, 7.75, Hc + 0.04, Hc + 0.42, K.z1 - 0.62, K.z1 - 0.06, false); pc.layers.set(NOINK);
  ["croissant", "croissant", "muffin", "cookie-chocolate", "donut-sprinkles", "croissant", "muffin", "cookie"].forEach((k, i) => b.kitAt(G, k, { w: 0.13 }, 6.88 + (i % 4) * 0.25, Hc + 0.05, K.z1 - 0.45 + Math.floor(i / 4) * 0.25, hh(i, 5) * 3));
  b.kitAt(G, "plantSmall1", { h: 0.3 }, 8.95, Hc, K.z1 - 0.2);
  // two cups waiting on the pass + the order rail with tickets
  b.kitAt(G, "cup-saucer", { w: 0.15 }, 8.2, Hc, K.z1 - 0.15, 0.3); b.kitAt(G, "cup-saucer", { w: 0.15 }, 8.45, Hc, K.z1 - 0.18, 1.2);
  // ---- back wall: menu board, shelves dense with stuff, the tear-off calendar ----
  b.picture(G, menuTex(), 8.85, y + 2.38, C.z0 + 0.03, 2.2, 1.24, 0);
  const shelfM = b.pbr("cShelf", "dark_wooden_planks", { tint: "#e0b088", rep: 1 });
  const bagCols = ["#2f5a4a", "#c8553a", "#e8a04a", "#3a4a6a", "#f4ead8"];
  for (const [sx0, sx1, ys] of [[6.25, 7.65, [1.25, 1.75, 2.25]], [10.05, 11.55, [1.25, 1.75, 2.25]]] as const) {
    for (const sy of ys) {
      b.box(G, shelfM, sx0, sx1, y + sy, y + sy + 0.04, C.z0, C.z0 + 0.3);
      let x = sx0 + 0.08, i = 0;
      while (x < sx1 - 0.12) {
        const r = hh(sx0 * 10 + sy * 7 + i, 3), kind = Math.floor(r * 5);
        if (kind === 0) { b.cyl(G, b.col("#fbf6ec"), x + 0.05, y + sy + 0.04, C.z0 + 0.15, 0.045, 0.1, 12, 0.036); b.cyl(G, b.col("#fbf6ec"), x + 0.05, y + sy + 0.14, C.z0 + 0.15, 0.045, 0.1, 12, 0.036); x += 0.13; }
        else if (kind === 1) { b.box(G, b.col(bagCols[i % 5]), x, x + 0.13, y + sy + 0.04, y + sy + 0.3, C.z0 + 0.08, C.z0 + 0.2); x += 0.17; }
        else if (kind === 2) { const j = b.cyl(G, b.basic("jarG", { color: "#eef6f8", transparent: true, opacity: 0.4, depthWrite: false }), x + 0.06, y + sy + 0.04, C.z0 + 0.15, 0.06, 0.22, 12); j.layers.set(NOINK); b.cyl(G, b.col(r < 0.5 ? "#5a3420" : "#d8b070"), x + 0.06, y + sy + 0.05, C.z0 + 0.15, 0.054, 0.12, 12); x += 0.15; }
        else if (kind === 3) { b.kitAt(G, ["plantSmall1", "plantSmall2", "plantSmall3"][i % 3], { h: 0.28 }, x + 0.08, y + sy + 0.04, C.z0 + 0.15); x += 0.18; }
        else { for (let k = 0; k < 4; k++) b.box(G, b.col(["#c8443a", "#3a6ab0", "#e8a04a", "#2f5a4a"][(k + i) % 4]), x + k * 0.04, x + k * 0.04 + 0.035, y + sy + 0.04, y + sy + 0.26 - (k % 2) * 0.03, C.z0 + 0.06, C.z0 + 0.22); x += 0.2; }
        i++;
      }
    }
  }
  // the wall calendar (right wall): one week crossed out in red
  b.picture(G, wallCalTex(), CALW[0], CALW[1], CALW[2], 0.56, 0.7, -Math.PI / 2);
  b.box(G, b.col("#3a3440"), CALW[0] - 0.01, CALW[0], CALW[1] + 0.34, CALW[1] + 0.37, CALW[2] - 0.02, CALW[2] + 0.02, false);
  // ---- side walls: prints, a wall clock, sconces, a shelf with plants ----
  [[-1.4, 0], [-3.2, 1], [-5.4, 2], [-8.2, 3]].forEach(([z, k]) => b.picture(G, printTex(k), C.x0 + 0.03, y + 1.75, z, 0.5, 0.66, Math.PI / 2));
  [[-2.0, 4], [-6.6, 0]].forEach(([z, k]) => b.picture(G, printTex(k), C.x1 - 0.03, y + 1.75, z, 0.5, 0.66, -Math.PI / 2));
  b.box(G, shelfM, C.x1 - 0.25, C.x1, y + 2.15, y + 2.19, -3.65, -2.65);
  for (let k = 0; k < 3; k++) b.kitAt(G, ["plantSmall2", "plantSmall3", "plantSmall1"][k], { h: 0.32 }, C.x1 - 0.13, y + 2.19, -3.5 + k * 0.38);
  // hanging plants
  for (const [x, z] of [[6.6, -2.4], [9.6, -1.6], [7.2, -5.9]] as const) {
    b.cyl(G, b.col("#2a2226"), x, C.y1 - 0.55, z, 0.006, 0.55, 4);
    b.cyl(G, b.col("#c86a3a"), x, C.y1 - 0.78, z, 0.13, 0.2, 12, 0.1);
    for (let k = 0; k < 8; k++) { const l = b.mesh(G, new THREE.ConeGeometry(0.05, 0.45, 5), b.col(k % 2 ? "#4a9a5a" : "#3a7a48")); l.position.set(x + Math.cos(k) * 0.12, C.y1 - 0.98, z + Math.sin(k) * 0.12); l.rotation.set(Math.PI + Math.sin(k) * 0.4, 0, Math.cos(k) * 0.4); }
  }
  b.kitAt(G, "pottedPlant", { h: 1.5 }, C.x0 + 0.35, y, -0.75);
  b.kitAt(G, "pottedPlant", { h: 1.25 }, C.x1 - 0.35, y, -8.9);
  b.kitAt(G, "pottedPlant", { h: 1.1 }, C.x0 + 0.35, y, -9.3);
  // ---- tables (marble tops), two chairs each facing the table, cups / books / a laptop on them ----
  const marble = b.lam("marble", { color: "#f4f0ea", roughness: 0.3 });
  TABLES.forEach(([x, z], i) => {
    b.cyl(G, b.col("#2a2a30"), x, y, z, 0.04, 0.72, 8); b.cyl(G, b.col("#2a2a30"), x, y, z, 0.24, 0.025, 16);
    b.cyl(G, marble, x, y + 0.72, z, 0.38, 0.035, 28);
    if (i > 1) { b.cyl(G, b.col("#c8a080"), x + 0.14, TH, z - 0.14, 0.03, 0.08, 10); const fl = b.mesh(G, new THREE.SphereGeometry(0.035, 8, 6), b.col(["#e8604a", "#f2c230", "#e88ab0"][i % 3])); fl.position.set(x + 0.14, TH + 0.11, z - 0.14); }
  });
  CHAIRS.forEach(([x, z, t]) => chair(b, G, "chair", 0.88, x, y, z, TABLES[t][0], TABLES[t][1], { wood: "#9a6a4a" }));
  // Ece's table: her cup + a notebook; the boy's table: his coffee + a book (both before + after they meet)
  const [ex, ez] = TABLES[0], [bx, bz] = TABLES[1];
  b.kitAt(G, "cup-saucer", { w: 0.16 }, ex + 0.12, TH, ez + 0.02, 0.5);
  b.box(G, b.col("#e8604a"), ex - 0.2, ex + 0.0, TH, TH + 0.02, ez - 0.1, ez + 0.16).rotation.y = 0.4;
  b.kitAt(G, "cup-saucer", { w: 0.16 }, bx + 0.14, TH, bz - 0.12, 2.0);
  b.box(G, b.col("#3a5a8a"), bx - 0.05, bx + 0.17, TH, TH + 0.04, bz + 0.05, bz + 0.2).rotation.y = -0.3;
  // the other tables: cups, a laptop, a plate with a croissant
  ([[2, "cup-saucer"], [3, "croissant"], [4, "cup-saucer"], [5, "cup-saucer"], [6, "muffin"]] as const).forEach(([i, k], j) => b.kitAt(G, k, { w: k === "cup-saucer" ? 0.15 : 0.12 }, TABLES[i][0] - 0.12, TH, TABLES[i][1] + 0.08, j));
  b.kitAt(G, "laptop", { w: 0.32 }, TABLES[6][0] + 0.02, TH, TABLES[6][1] - 0.05, -Math.PI / 2);
  // ---- pendants (warm bulbs) + interior fill lights ----
  for (const [x, z, drop] of [...TABLES.map(([x, z]) => [x, z, 1.15] as const), [7.6, -7.65, 1.0], [9.6, -7.65, 1.0]] as const) {
    const yy = C.y1 - drop;
    b.cyl(G, b.col("#2a2226"), x, yy, z, 0.006, drop, 4);
    const s = b.mesh(G, new THREE.SphereGeometry(0.16, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), b.lam("cPend", { color: "#2f5a4a", side: THREE.DoubleSide, roughness: 0.4 })); s.position.set(x, yy - 0.02, z);
    bulb(b, G, x, yy - 0.08, z, 0.045, "#ffd09a", 5);
  }
  const L1 = point("#ffc890", 3.2, [8.4, C.y1 - 0.9, -7.2], 6, 2);
  const L2 = point("#ffc890", 2.4, [6.4, C.y1 - 1.2, -3.2], 5, 2);
  const L3 = point("#ffd8b0", 2.0, [9.8, C.y1 - 1.2, -4.0], 5, 2);
  tag(lights, G, "cafe", L1, L2, L3);
  const Ld = point("#fff0dc", 3.0, [7.2, 1.6, -1.2], 8, 1.6); tag(lights, G, "dayIn", Ld);

  void GF;
  return { group: G, lights, dyn };
};
