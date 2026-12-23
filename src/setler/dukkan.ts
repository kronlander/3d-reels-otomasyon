// Yan yana üç dar dükkan (x -5.6..4): fayanslı iç mekan, çelik tezgah, salata camekanı, dönen şiş, menü, dolap, raf,
// floresan; dışarıda kepenk, çizgili tente, tabela. Tabela yazıları video ayarından gelir (setler.tabelalar).
// Hareketli parçalar (dyn): sis0..2, kepenk0..2, isik0..2, kapali (orta kepenkteki KAPALI levhası).
import * as THREE from "three";
import { Builder } from "../motor/build";
import { SW, DUKKAN, DUKKAN_D as SHOP_D, TEZGAH as COUNTER, SIS } from "./olculer";
import { Parts, meters, point, spot, fixed } from "../motor/setkit";
import { tabelaTex, menuTex, kapaliTex, shutterTex, wallTileTex, meatTex } from "./dukkan_tabela";
import { NOINK } from "../motor/ink";

const awnTex = (() => {
  let cv: HTMLCanvasElement | null = null;
  return () => {
    if (cv) return cv;
    cv = document.createElement("canvas"); cv.width = 512; cv.height = 256;
    const g = cv.getContext("2d")!;
    for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#fff4e6" : "#f07a2a"; g.fillRect(i * 64, 0, 64, 256); }
    return cv;
  };
})();
const valTex = (() => {
  let cv: HTMLCanvasElement | null = null;
  return () => {
    if (cv) return cv;
    cv = document.createElement("canvas"); cv.width = 512; cv.height = 64;
    const g = cv.getContext("2d")!;
    for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#fff4e6" : "#f07a2a"; g.fillRect(i * 64, 0, 64, 36); g.beginPath(); g.arc(i * 64 + 32, 36, 32, 0, Math.PI); g.fill(); }
    return cv;
  };
})();

export const buildDukkan = (b: Builder, adlar: [string, string, string] = ["BÜFE", "DÖNERCİ", "TOSTÇU"]): Parts => {
  const G = new THREE.Group(), lights: THREE.Light[] = [], dyn: Record<string, THREE.Object3D> = {};
  b.root.add(G);
  const tileM = b.lam("gdWallTile", { map: b.tex(wallTileTex(), true), roughness: 0.35 });
  const floorM = b.pbr("gdFloor", "concrete_floor", { tint: "#c8b8b0", rep: 1 });
  const ceilM = b.col("#ece8e2");
  const steel = b.lam("gdSteel", { color: "#c4c8d2", roughness: 0.32, metalness: 0.55 });
  const steelTop = b.lam("gdSteelTop", { color: "#e6e8ee", roughness: 0.22, metalness: 0.6 });
  const dark = b.col("#2e2c38");
  const orange = b.col("#f08a2c");
  const glass = b.lam("gdGlass", { color: "#cfe8f0", roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.22, depthWrite: false });
  const meat = b.lam("gdMeat", { map: b.tex(meatTex(), true), roughness: 0.75 });
  const heat = b.basic("gdHeat", { color: new THREE.Color("#ff7a2a").multiplyScalar(2.2) });
  const tube = b.basic("gdTube", { color: new THREE.Color("#f4f8ff").multiplyScalar(2.0) });
  const lavash = b.col("#f0dcae");
  const awnM = b.lam("gdAwn", { map: b.tex(awnTex()), side: THREE.DoubleSide, roughness: 0.8 });
  const valM = b.lam("gdVal", { map: b.tex(valTex()), side: THREE.DoubleSide, transparent: true, alphaTest: 0.3 });
  const shutBase = b.tex(shutterTex(), true);

  for (const S of DUKKAN) {
    const { i, x0, x1, cx, open: O } = S;
    const ix0 = x0 + 0.12, ix1 = x1 - 0.12, H = 2.95;
    // ---- the room ----
    b.floorY(G, floorM, { x0: ix0, x1: ix1, y0: -SHOP_D, y1: 0.02 }, SW + 0.004, 1, meters(1.2));
    b.floorY(G, ceilM, { x0: ix0, x1: ix1, y0: -SHOP_D, y1: 0 }, SW + H, -1, meters(2));
    b.wallZ(G, tileM, { x0: ix0, x1: ix1, y0: SW, y1: SW + H }, -SHOP_D, 1, meters(0.6));
    b.wallX(G, tileM, { x0: -SHOP_D, x1: 0, y0: SW, y1: SW + H }, ix0, 1, meters(0.6));
    b.wallX(G, tileM, { x0: -SHOP_D, x1: 0, y0: SW, y1: SW + H }, ix1, -1, meters(0.6));
    // ---- the front counter (steel body, orange stripe, top slab, glass salad case on the left half) ----
    b.box(G, steel, O.x0 + 0.04, O.x1 - 0.04, SW, COUNTER.h - 0.05, COUNTER.z0, COUNTER.z1);
    b.box(G, orange, O.x0 + 0.04, O.x1 - 0.04, SW + 0.55, SW + 0.66, COUNTER.z1, COUNTER.z1 + 0.012, false);
    b.box(G, steelTop, O.x0, O.x1, COUNTER.h - 0.05, COUNTER.h, COUNTER.z0 - 0.04, COUNTER.z1 + 0.05);
    const gx0 = O.x0 + 0.12, gx1 = cx - 0.12;
    for (const xx of [gx0, gx1]) b.box(G, dark, xx - 0.015, xx + 0.015, COUNTER.h, COUNTER.h + 0.34, COUNTER.z0 + 0.02, COUNTER.z1 - 0.02, false);
    b.box(G, dark, gx0, gx1, COUNTER.h + 0.33, COUNTER.h + 0.36, COUNTER.z0 + 0.02, COUNTER.z1 - 0.02, false);
    const gl = b.mesh(G, new THREE.PlaneGeometry(gx1 - gx0, 0.34), glass, false, false); gl.position.set((gx0 + gx1) / 2, COUNTER.h + 0.17, COUNTER.z1 - 0.03); gl.renderOrder = 2;
    const salads = ["#5aa84a", "#e8443a", "#9a5ac8", "#f2d05a", "#e8e2d0"];
    for (let k = 0; k < 5; k++) {
      const sx = gx0 + 0.08 + k * ((gx1 - gx0 - 0.16) / 4);
      b.box(G, steelTop, sx - 0.08, sx + 0.08, COUNTER.h, COUNTER.h + 0.05, -0.45, -0.2, false);
      const heap = b.mesh(G, new THREE.SphereGeometry(0.075, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), b.col(salads[k])); heap.position.set(sx, COUNTER.h + 0.045, -0.33); heap.scale.set(1, 0.6, 1.4);
    }
    // napkins + a stack of ayran cups at the right end of the counter
    b.box(G, b.col("#f4f4f4"), O.x1 - 0.42, O.x1 - 0.28, COUNTER.h, COUNTER.h + 0.12, -0.42, -0.32);
    for (let k = 0; k < 3; k++) b.cyl(G, b.col("#f4f8ff"), O.x1 - 0.18, COUNTER.h + k * 0.07, -0.45, 0.045, 0.07, 10, 0.05);
    // ---- the spit on its steel stand, the heater behind it ----
    const [sx, sy, sz] = SIS(i);
    b.box(G, steel, sx - 0.32, sx + 0.32, SW, sy, sz - 0.32, sz + 0.3);
    const spit = fixed(new THREE.Group()); spit.position.set(sx, sy, sz); G.add(spit);
    b.cyl(spit, steelTop, 0, 0.02, 0, 0.2, 0.03, 18);
    b.cyl(spit, dark, 0, 0, 0, 0.012, 1.05, 6);
    const cone = b.mesh(spit, new THREE.CylinderGeometry(0.21, 0.14, 0.66, 18, 1), meat); cone.position.set(0, 0.42, 0);
    b.cyl(spit, steelTop, 0, 0.77, 0, 0.1, 0.025, 14);
    dyn[`sis${i}`] = spit;
    b.box(G, steel, sx - 0.34, sx + 0.34, sy - 0.02, sy + 0.98, sz - 0.42, sz - 0.36);
    // ---- the back counter (lavash stacks, a cutting board), menu board, soda shelf, fridge ----
    b.box(G, steel, ix0 + 0.9, ix1 - 0.05, SW, SW + 0.92, -SHOP_D, -SHOP_D + 0.55);
    b.box(G, b.col("#d8a868"), cx - 0.2, cx + 0.3, SW + 0.92, SW + 0.95, -SHOP_D + 0.08, -SHOP_D + 0.4, false);
    for (let k = 0; k < 2; k++) b.cyl(G, lavash, cx + 0.62 + k * 0.32, SW + 0.92, -SHOP_D + 0.28, 0.14, 0.12 + 0.04 * k, 16);
    b.picture(G, menuTex(), cx, SW + 2.25, -SHOP_D + 0.02, 1.5, 0.87, 0, { emissive: 0.12 });
    b.box(G, b.col("#c8a070"), ix1 - 1.0, ix1 - 0.05, SW + 1.55, SW + 1.58, -SHOP_D, -SHOP_D + 0.22, false);
    for (let k = 0; k < 5; k++) b.kitAt(G, "soda-can", { h: 0.13 }, ix1 - 0.9 + k * 0.18, SW + 1.58, -SHOP_D + 0.11, 0, { red: ["#e8443a", "#3a8ad8", "#f2c230", "#5ab070", "#e8443a"][k] });
    b.kitAt(G, "kitchenFridgeSmall", { h: 1.25 }, ix0 + 0.4, SW, -SHOP_D + 0.4, 0);
    // ---- per-shop light (dyn lit{i}): the tube, the heater glow, the room light warm / cold / red, the spill onto the pavement ----
    const lit = fixed(new THREE.Group()); G.add(lit); dyn[`isik${i}`] = lit;
    const tb = b.mesh(lit, new THREE.BoxGeometry(1.2, 0.05, 0.08), tube, false, false); tb.position.set(cx, SW + H - 0.05, -1.7); tb.layers.set(NOINK);
    const ht = b.mesh(lit, new THREE.PlaneGeometry(0.56, 0.86), heat, false, false); ht.position.set(sx, sy + 0.5, sz - 0.355); ht.layers.set(NOINK);
    const warm = point("#ffc890", 7, [cx, SW + 2.45, -1.2], 7, 2); warm.userData.tag = `shop${i}`; lights.push(warm); lit.add(warm);
    const cold = point("#cfe6ff", 4.5, [cx, SW + 2.6, -1.4], 7, 2); cold.userData.tag = `cold${i}`; lights.push(cold); lit.add(cold);
    const red = point("#ff4a3a", 9, [cx + 0.2, SW + 2.2, -0.4], 8, 2); red.userData.tag = `red${i}`; lights.push(red); lit.add(red);
    const pool = spot("#ffb878", 14, [cx, SW + 2.55, -0.5], [cx, 0, 2.4], 0.95, 0.75, 9, 1.8); pool.userData.tag = `pool${i}`; lights.push(pool); lit.add(pool);
    // ---- outside: the shutter box, the rolling shutter, the awning, the fascia board ----
    b.box(G, b.col("#8a8c9a"), O.x0 - 0.06, O.x1 + 0.06, SW + 2.7, SW + 2.98, -0.02, 0.24);
    const sm = b.lam(`gdShut${i}`, { map: shutBase.clone(), roughness: 0.45, metalness: 0.35 });
    (sm.map as THREE.Texture).wrapS = (sm.map as THREE.Texture).wrapT = THREE.RepeatWrapping;
    const sg = new THREE.PlaneGeometry(O.x1 - O.x0, 2.7); sg.translate(0, -1.35, 0);
    const shut = fixed(new THREE.Group()); shut.position.set(cx, SW + 2.7, 0.14); G.add(shut);
    const sp = b.mesh(shut, sg, sm, true, true); sp.userData.mat = sm;
    b.box(shut, dark, O.x0 - cx, O.x1 - cx, -2.72, -2.66, -0.02, 0.03); // the bottom bar (scaled with the shutter: see world)
    dyn[`kepenk${i}`] = shut;
    const ax0 = O.x0 - 0.12, ax1 = O.x1 + 0.12, ay = SW + 3.02, depth = 1.05, drop = 0.5, slope = Math.hypot(depth, drop);
    const a = b.mesh(G, new THREE.PlaneGeometry(ax1 - ax0, slope), awnM); a.position.set((ax0 + ax1) / 2, ay - drop / 2, depth / 2); a.rotation.x = -Math.atan2(depth, drop);
    const v = b.mesh(G, new THREE.PlaneGeometry(ax1 - ax0, 0.2), valM); v.position.set((ax0 + ax1) / 2, ay - drop - 0.1, depth + 0.002);
    for (const x of [ax0, ax1]) b.box(G, dark, x - 0.012, x + 0.012, ay - drop, ay, depth - 0.02, depth, false);
    b.picture(G, tabelaTex(adlar[i]), cx, SW + 3.36, 0.2, 2.5, 0.65, 0, { emissive: 0.16 });
    if (i === 1) dyn.kapali = fixed(b.picture(G, kapaliTex(), cx, SW + 1.95, 0.17, 0.95, 0.42, 0, { emissive: 0.25 }));
  }
  return { group: G, lights, dyn };
};
