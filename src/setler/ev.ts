// Ev (set: ev): kuzey binanın zemin katında salon + açık mutfak: kanepe, kitaplık, tablolar, yuvarlak masa + iki sandalye,
// ocak, buzdolabı, pencere önü minderi, sokak kapısı. dyn: "aile" (oyuncak, çay, çocuk resimleri), "eski" (şişe, koli,
// pizza kutusu), "kapiAcik" / "kapiKapali", "ocak" (ocak alevi). Varsayılan: aile görünür, eski gizli, kapı kapalı.
import * as THREE from "three";
import { Builder } from "../motor/build";
import { Parts, roomShell, point, spot, tag, fixed, bulb, festoon, chair, meters } from "../motor/setkit";
import { EV, SW } from "./olculer";
import { printTex } from "../motor/tex_vg";
import { paint } from "../motor/tex";
import { NOINK } from "../motor/ink";

const haliTex = () => paint("ev_hali", 1024, 1024, (g, r) => {
  ([["#8a3a34", 512], ["#e8c890", 470], ["#a84a40", 440], ["#e8c890", 250], ["#3f6a70", 225]] as [string, number][]).forEach(([c, R]) => { g.fillStyle = c; g.beginPath(); g.arc(512, 512, R, 0, 7); g.fill(); });
  for (let i = 0; i < 18; i++) { const a = (i / 18) * Math.PI * 2; g.fillStyle = i % 2 ? "#e8c890" : "#3f6a70"; g.beginPath(); g.arc(512 + Math.cos(a) * 345, 512 + Math.sin(a) * 345, 34, 0, 7); g.fill(); }
  for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "255,250,235" : "60,40,40"},0.06)`; g.fillRect(r() * 1024, r() * 1024, 6, 2); }
});
const childTex = (k: number) => paint(`ev_cocuk_${k}`, 300, 220, (g, r) => {
  g.fillStyle = "#fffdf4"; g.fillRect(0, 0, 300, 220); g.lineCap = "round"; g.lineWidth = 8;
  if (k === 0) { g.strokeStyle = "#e8443a"; g.strokeRect(90, 100, 110, 80); g.beginPath(); g.moveTo(80, 100); g.lineTo(145, 45); g.lineTo(210, 100); g.stroke(); g.strokeStyle = "#f2b020"; g.beginPath(); g.arc(255, 45, 22, 0, 7); g.stroke(); }
  else { ["#3a6ab8", "#e8604a", "#f2b020", "#4aa05a"].forEach((c, i) => { const x = 50 + i * 65, h = i < 2 ? 100 : 62; g.strokeStyle = c; g.beginPath(); g.arc(x, 190 - h, 18, 0, 7); g.moveTo(x, 208 - h); g.lineTo(x, 180); g.moveTo(x - 20, 218 - h + 14); g.lineTo(x + 20, 218 - h + 14); g.stroke(); }); }
  void r;
});
export const bottle = (b: Builder, G: THREE.Object3D, x: number, y: number, z: number, lying = 0, col = "#2f7a4a") => {
  const g = new THREE.Group(); g.position.set(x, y, z); G.add(g); const m = b.lam(`bt${col}`, { color: col, roughness: 0.15, metalness: 0.1 });
  b.cyl(g, m, 0, 0, 0, 0.04, 0.17, 12); b.cyl(g, m, 0, 0.17, 0, 0.04, 0.05, 12, 0.016); b.cyl(g, m, 0, 0.22, 0, 0.016, 0.07, 8); b.cyl(g, b.col("#f4e6c8"), 0, 0.05, 0, 0.0415, 0.07, 12);
  if (lying) { g.rotation.set(0, lying, Math.PI / 2, "YXZ"); g.position.y = y + 0.042; }
  return g;
};
const tea = (b: Builder, G: THREE.Object3D, x: number, y: number, z: number) => { b.cyl(G, b.col("#f4f1ea"), x, y, z, 0.06, 0.012, 14); b.cyl(G, b.lam("cay", { color: "#c8481e", roughness: 0.15 }), x, y + 0.012, z, 0.024, 0.075, 12, 0.032); };

export const buildEv = (b: Builder): Parts => {
  const G = new THREE.Group(), lights: THREE.Light[] = [], dyn: Record<string, THREE.Object3D> = {};
  b.root.add(G);
  const y = EV.y0, W = EV.win, D = EV.door;
  roomShell(b, G, { x0: EV.x0, x1: EV.x1, z0: EV.z0, z1: EV.z1 - 0.12, y0: y, y1: EV.y1 }, {
    floor: b.pbr("evFloor", "laminate_floor_02", { tint: "#d8a878", rep: 1, normal: 1.0 }), ceil: b.col("#f2e4d0"),
    back: b.pbr("evWall", "painted_plaster_wall", { tint: "#e8b070", rep: 1, normal: 0.9 }), side: b.pbr("evWallS", "painted_plaster_wall", { tint: "#dda062", rep: 1, normal: 0.9 }),
    front: b.pbr("evWallF", "painted_plaster_wall", { tint: "#e0a868", rep: 1, normal: 0.9 }), skirt: "#fbf0dc",
  }, { front: [W, D] }, 1.3);
  void meters;
  // window frame (white, two mullions + a transom), sill, the door frame
  const wh = b.col("#fbf4e6"), dk = b.col("#5a3022");
  for (const x of [W.x0, W.x0 + (W.x1 - W.x0) / 3, W.x0 + ((W.x1 - W.x0) * 2) / 3, W.x1]) b.box(G, wh, x - 0.03, x + 0.03, W.y0, W.y1, -0.1, -0.02);
  b.box(G, wh, W.x0, W.x1, W.y0 - 0.03, W.y0 + 0.03, -0.14, 0.1); b.box(G, wh, W.x0, W.x1, W.y1 - 0.06, W.y1, -0.1, -0.02); b.box(G, wh, W.x0, W.x1, W.y1 - 0.5, W.y1 - 0.46, -0.08, -0.03);
  for (const x of [D.x0, D.x1]) b.box(G, dk, x - 0.05, x + 0.05, y, D.y1, -0.14, 0.05); b.box(G, dk, D.x0, D.x1, D.y1 - 0.08, D.y1, -0.14, 0.05);
  const shut = fixed(new THREE.Group()), open = fixed(new THREE.Group()); G.add(shut, open); dyn.kapiKapali = shut; dyn.kapiAcik = open;
  const leaf = (p: THREE.Object3D) => { b.box(p, b.col("#c8443a"), 0, D.x1 - D.x0 - 0.1, 0, D.y1 - y - 0.08, -0.03, 0.03); b.box(p, b.col("#a8342e"), 0.2, 1.0, 0.25, 1.0, -0.04, 0.04); b.box(p, b.lam("evGlass", { color: "#f4c878", roughness: 0.2 }), 0.2, 1.0, 1.3, 2.1, -0.035, 0.035); b.box(p, b.col("#f2c860"), 1.05, 1.12, 1.05, 1.12, -0.08, 0.08); };
  const l1 = new THREE.Group(); l1.position.set(D.x0 + 0.05, y, -0.06); shut.add(l1); leaf(l1);
  const l2 = new THREE.Group(); l2.position.set(D.x1 - 0.05, y, -0.14); l2.rotation.y = Math.PI / 2 + 0.12; open.add(l2); leaf(l2);
  b.box(G, b.col("#6a5a4a"), D.x0 + 0.1, D.x1 - 0.1, y, y + 0.02, -0.8, -0.2);   // door mat
  // the window bench + cushions, sheer curtains, festoon
  const B = EV.bench; b.box(G, b.col("#b87848"), B.x0, B.x1, y, y + B.h - 0.06, B.z0, B.z1); b.box(G, b.col("#3f7a78"), B.x0, B.x1, y + B.h - 0.06, y + B.h, B.z0, B.z1);
  const cur = b.col("#c8584a"); for (const x of [W.x0 - 0.1, W.x1 + 0.1]) for (let k = 0; k < 4; k++) b.cyl(G, cur, x + (x < 0 ? 1 : -1) * (k * 0.09 - 0.1), y + 0.05, -0.28, 0.06, 2.75, 8);
  b.box(G, dk, W.x0 - 0.4, W.x1 + 0.35, y + 2.82, y + 2.86, -0.3, -0.26);
  festoon(b, G, [W.x0 - 0.1, W.y1 + 0.1, -0.2], [W.x1 + 0.1, W.y1 + 0.1, -0.2], 0.22, 11, "#ffd08a", 6, 0.035);
  // the rug (unmerged plane so its texture stays crisp)
  const rug = b.mesh(G, new THREE.CircleGeometry(1.25, 64), b.lam("evHali", { map: b.tex(haliTex()), roughness: 0.95 }), false, true); rug.rotation.x = -Math.PI / 2; rug.position.set(EV.rug[0], y + 0.012, EV.rug[1]);
  // back wall: sofa + pillows, throw, pictures, shelf, floor lamp
  b.kitAt(G, "loungeSofa", { w: 2.1 }, EV.sofa[0], y, EV.sofa[1], 0, { carpet: "#3f6a8a", carpetDarker: "#2f5270", carpetWhite: "#4a7a9a" });
  b.kitAt(G, "pillow", { w: 0.45 }, EV.sofa[0] - 0.6, y + 0.48, EV.sofa[1] + 0.05, 0.3, { carpet: "#f2c230" }); b.kitAt(G, "pillow", { w: 0.45 }, EV.sofa[0] + 0.65, y + 0.48, EV.sofa[1] + 0.05, -0.3, { carpet: "#e8604a" });
  ([[-3.3, 2.0, 0, 0.5, 0.66], [-2.65, 2.12, 1, 0.44, 0.58], [-2.05, 1.95, 2, 0.46, 0.6]] as const).forEach(([x, yy, k, w, h]) => b.picture(G, printTex(k + 1), x, y + yy, EV.z0 + 0.03, w, h));
  b.kitAt(G, "bookcaseOpen", { h: 1.95 }, -0.75, y, EV.z0 + 0.25, 0, { wood: "#a86a3e" }); for (let i = 0; i < 4; i++) b.kitAt(G, "books", { h: 0.24 }, -0.95 + (i % 2) * 0.38, y + 0.12 + i * 0.46, EV.z0 + 0.27, 0.1 * i);
  b.kitAt(G, "lampRoundFloor", { h: 1.7 }, -3.5, y, -3.7, 0.4); b.kitAt(G, "pottedPlant", { h: 1.25 }, 3.4, y, -0.6, 0.3); b.kitAt(G, "plantSmall2", { h: 0.34 }, -0.2, EV.win.y0 + 0.03, -0.2, 0);
  b.kitAt(G, "coatRackStanding", { h: 1.75 }, 2.75, y, -0.45, 0.4); b.kitAt(G, "sideTable", { h: 0.5 }, -3.5, y, -2.9, 0);
  // kitchen run along the back wall
  const kz1 = EV.z0 + 0.66, top = y + 0.92; const cab = b.col("#2f6a5c"), ct = b.pbr("evCt", "wood_table_001", { tint: "#e8c090", rep: 1 });
  b.box(G, cab, 0.15, 2.75, y + 0.08, top - 0.04, EV.z0, kz1); b.box(G, ct, 0.1, 2.8, top - 0.04, top, EV.z0, kz1 + 0.03);
  for (let i = 0; i < 4; i++) { b.box(G, b.col("#3a7c6c"), 0.2 + i * 0.64, 0.76 + i * 0.64, y + 0.16, top - 0.12, kz1, kz1 + 0.02); b.box(G, b.col("#f2c860"), 0.42 + i * 0.64, 0.56 + i * 0.64, top - 0.2, top - 0.175, kz1 + 0.02, kz1 + 0.045); }
  b.box(G, b.col("#f4ead8"), 0.1, 2.8, top, top + 0.55, EV.z0, EV.z0 + 0.02, false);
  b.box(G, b.col("#a86a3e"), 0.15, 1.35, y + 1.72, y + 1.76, EV.z0, EV.z0 + 0.26); for (let i = 0; i < 6; i++) b.cyl(G, b.col(["#e8604a", "#f2c230", "#f4f1ea", "#5aa0b8", "#f4f1ea", "#e8a04a"][i]), 0.28 + i * 0.19, y + 1.76, EV.z0 + 0.13, 0.05, 0.13, 12);
  b.kitAt(G, "kitchenFridgeLarge", { h: 1.95 }, 3.35, y, EV.z0 + 0.42, 0, { metalLight: "#f2e6d0", metal: "#e8d8bc" }); b.kitAt(G, "toaster", { h: 0.22 }, 2.45, top, EV.z0 + 0.35, 0.2); b.kitAt(G, "plantSmall1", { h: 0.26 }, 0.35, top, EV.z0 + 0.25, 0);
  const [sx, sz] = EV.stove; b.box(G, b.col("#2a2632"), sx - 0.32, sx + 0.32, top, top + 0.02, sz - 0.28, sz + 0.3);
  for (const dx of [-0.15, 0.15]) b.cyl(G, b.col("#4a4658"), sx + dx, top + 0.02, sz + 0.02, 0.1, 0.015, 18);
  b.cyl(G, b.lam("pot", { color: "#e8443a", roughness: 0.3 }), sx, top + 0.035, sz + 0.02, 0.15, 0.2, 22); b.cyl(G, b.col("#c8342e"), sx, top + 0.235, sz + 0.02, 0.158, 0.015, 22); for (const s of [-1, 1]) b.box(G, b.col("#2a2632"), sx + s * 0.15, sx + s * 0.21, top + 0.16, top + 0.185, sz, sz + 0.04);
  const ocak = fixed(new THREE.Group()); G.add(ocak); dyn.ocak = ocak; bulb(b, ocak, sx, top + 0.03, sz + 0.02, 0.09, "#ff5a2a", 5);
  // the round table + two chairs, a pendant lamp over it
  const [tx, tz] = EV.table; b.cyl(G, ct, tx, y + 0.7, tz, 0.5, 0.04, 30); b.cyl(G, dk, tx, y, tz, 0.045, 0.7, 10); b.cyl(G, dk, tx, y, tz, 0.26, 0.03, 18);
  chair(b, G, "chairCushion", 0.92, tx - 0.78, y, tz, tx, tz, { wood: "#a86a3e", carpet: "#e8a04a" }); chair(b, G, "chairCushion", 0.92, tx + 0.78, y, tz, tx, tz, { wood: "#a86a3e", carpet: "#e8a04a" });
  b.cyl(G, dk, tx, y + 2.25, tz, 0.008, 0.95, 6); const sh = b.mesh(G, new THREE.ConeGeometry(0.27, 0.22, 24, 1, true), b.lam("evShade", { color: "#e8604a", side: THREE.DoubleSide, emissive: "#ff9a4a", emissiveIntensity: 0.25 })); sh.position.set(tx, y + 2.2, tz); bulb(b, G, tx, y + 2.1, tz, 0.07, "#ffe0a0", 6);
  // ---- "aile": toys, tea, drawings ----
  const A = fixed(new THREE.Group()); G.add(A); dyn.aile = A;
  b.kitAt(A, "bear", { h: 0.42 }, -1.9, y, -3.3, 0.5); ["#e8443a", "#f2c230", "#3a8ad8", "#4aa05a", "#e8604a"].forEach((c, i) => { const o = b.box(A, b.col(c), -0.07, 0.07, 0, 0.14, -0.07, 0.07); o.position.set(0.75 + [0, 0.2, 0.1, 0.42, -0.2][i], y + (i === 2 ? 0.21 : 0.07), -1.5 + [0, 0.04, 0.02, 0.2, 0.22][i]); o.rotation.y = i * 0.6; });
  tea(b, A, tx - 0.2, y + 0.74, tz + 0.12); tea(b, A, tx + 0.22, y + 0.74, tz - 0.05); b.kitAt(A, "cake", { w: 0.3 }, tx, y + 0.74, tz - 0.22);
  b.picture(A, childTex(0), 3.35, y + 1.35, EV.z0 + 0.82, 0.34, 0.25); b.picture(A, childTex(1), -1.42, y + 1.75, EV.z0 + 0.03, 0.46, 0.34);
  // ---- "eski": bottles, a pizza box, moving boxes ----
  const E = fixed(new THREE.Group()); G.add(E); dyn.eski = E;
  bottle(b, E, 0.65, top, EV.z0 + 0.45); bottle(b, E, 1.9, top, EV.z0 + 0.5, 0, "#7a4a1e"); bottle(b, E, 2.05, top, EV.z0 + 0.38);
  bottle(b, E, -1.85, y, -3.35, 0.7); bottle(b, E, 0.75, y, -1.75, 2.1, "#7a4a1e"); bottle(b, E, 0.95, y, -3.9); bottle(b, E, 1.08, y, -3.78, 0, "#7a4a1e"); b.kitAt(E, "pizza-box", { w: 0.45 }, 0.9, y, -2.9, 0.5);
  b.kitAt(E, "cardboardBoxClosed", { w: 0.6 }, 3.2, y, -2.6, 0.2); b.kitAt(E, "cardboardBoxOpen", { w: 0.6 }, 3.15, y, -1.8, -0.2); b.kitAt(E, "cardboardBoxClosed", { w: 0.5 }, 3.2, y + 0.45, -2.6, -0.2);
  // ---- lights: "ev" = the warm home, "eski" = one lamp in a blue room ----
  tag(lights, G, "ev", point("#ffc880", 9, [tx, y + 1.95, tz], 6, 1.5), point("#ffd8a0", 8, [0.6, y + 2.7, -2.9], 7, 1.5), point("#ffb868", 4.5, [-2.8, y + 1.6, -3.9], 5, 1.6), spot("#ffb860", 34, [-1.5, y + 2.7, -1.1], [-1.2, 0, 5.2], 0.85, 0.8, 12, 1.5));
  tag(lights, G, "eski", point("#ffa858", 7.5, [tx, y + 1.95, tz], 5, 1.6), point("#6a78ff", 4.5, [-1.0, y + 1.9, -0.6], 6, 1.5), point("#ff9048", 3.6, [-3.3, y + 1.6, -3.6], 4.5, 1.6), point("#ffb070", 5.5, [0.9, y + 2.3, -2.4], 5, 1.5));
  tag(lights, G, "ocak", point("#ff6a2a", 5, [sx, top + 0.6, sz + 0.5], 3, 1.6));
  void SW; void NOINK;
  return { group: G, lights, dyn };
};
