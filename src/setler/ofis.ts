// Ofis (kendi setini kurmanın örneği): sokaktan uzakta, BOS_ALAN içinde kapalı bir oda. Kullanım: hikaye.ts
//   ozelSetler: [buildOfis]   ve sahnede OFIS ölçüleri. Yeni bir oda için bu dosyayı videonun klasörüne kopyala, eşyaları değiştir.
import * as THREE from "three";
import { Builder } from "../motor/build";
import { Parts, roomShell, point, tag, chair, bulb, door, neon } from "../motor/setkit";
import { paint } from "../motor/tex";
import { printTex, rr, txt } from "../motor/tex_vg";

export const OFIS = {
  x0: 196, x1: 204, z0: -6, z1: 0, y0: 0, y1: 3.1,                         // oda (zemin y = 0)
  masalar: [[198, -3.9], [200.4, -3.9], [202.8, -3.9]] as [number, number][],   // çalışma masaları (arka sıra)
  toplanti: [199.2, -1.6] as [number, number],                                // yuvarlak toplantı masası
  kahve: [203.5, -1.2] as [number, number], pencere: { x0: 197, x1: 203, y0: 0.95, y1: 2.6 },
};
const ekranTex = (k: number) => paint(`ofis_ekran_${k}`, 480, 300, (g, r, w, h) => {
  g.fillStyle = ["#1e2a4a", "#f4f6fa", "#2a1e3a"][k % 3]; g.fillRect(0, 0, w, h);
  if (k % 3 === 1) { const c = ["#3a8ad8", "#e8604a", "#f2c230", "#5ab070"]; for (let i = 0; i < 6; i++) { const b = 50 + r() * 150; g.fillStyle = c[i % 4]; g.fillRect(50 + i * 65, h - 40 - b, 42, b); } }
  else for (let i = 0; i < 9; i++) { g.fillStyle = ["#7ad0ff", "#ffd27a", "#b0f0b0", "#ffffff"][i % 4]; g.fillRect(30 + (i % 3) * 26, 28 + i * 28, 90 + r() * 230, 10); }
});
const tahtaTex = () => paint("ofis_tahta", 1000, 560, (g, r, w, h) => {
  g.fillStyle = "#fbfbf8"; g.fillRect(0, 0, w, h); g.lineWidth = 8; g.strokeStyle = "#2a6ad8"; g.lineCap = "round";
  txt(g, "PAZARTESİ PLANI", w / 2, 80, 70, "#d8302a", { maxW: w - 100 });
  g.beginPath(); g.moveTo(90, 470); g.lineTo(260, 380); g.lineTo(420, 420); g.lineTo(640, 250); g.lineTo(860, 180); g.stroke();
  for (let i = 0; i < 6; i++) { rr(g, 80 + i * 145, 150 + (i % 2) * 20, 100, 90, 6); g.fillStyle = ["#ffe868", "#ffb0c8", "#b0e8ff"][i % 3]; g.fill(); } void r;
});
export const buildOfis = (b: Builder): Parts => {
  const G = new THREE.Group(), lights: THREE.Light[] = [], O = OFIS, y = O.y0, dyn: Record<string, THREE.Object3D> = {}; b.root.add(G);
  const duvar = b.pbr("ofDuvar", "painted_plaster_wall", { tint: "#dfe8ec", rep: 1 });
  roomShell(b, G, O, { floor: b.pbr("ofZemin", "laminate_floor_02", { tint: "#e8d0b0", rep: 1 }), ceil: b.col("#f4f4f2"), back: duvar, side: b.pbr("ofYan", "painted_plaster_wall", { tint: "#8fb8b4", rep: 1 }) }, { back: [O.pencere] });
  // pencere: gök + karşı binalar (düz kartlar), doğrama, jaluzi
  const P = O.pencere, gok = b.mesh(G, new THREE.PlaneGeometry(16, 8), b.basic("ofGok", { color: "#a8d4f4" }), false, false); gok.position.set(200, 2.5, O.z0 - 5);
  for (let i = 0; i < 7; i++) b.box(G, b.basic(`ofBina${i % 3}`, { color: ["#e0b8a0", "#c8c0d8", "#e8d0a8"][i % 3] }), 194 + i * 1.8, 195.5 + i * 1.8, -2, 1.2 + (i * 37 % 10) * 0.16, O.z0 - 4.6, O.z0 - 4.2, false);
  for (let i = 0; i <= 4; i++) { const x = P.x0 + (i * (P.x1 - P.x0)) / 4; b.box(G, b.col("#fbfbfb"), x - 0.035, x + 0.035, P.y0, P.y1, O.z0 - 0.06, O.z0 + 0.04); }
  for (const yy of [P.y0, P.y1]) b.box(G, b.col("#fbfbfb"), P.x0 - 0.05, P.x1 + 0.05, yy - 0.04, yy + 0.04, O.z0 - 0.06, O.z0 + 0.1);
  for (let i = 0; i < 7; i++) b.box(G, b.col("#f0eee8"), P.x0, P.x1, P.y1 - 0.07 - i * 0.07, P.y1 - 0.055 - i * 0.07, O.z0 + 0.05, O.z0 + 0.1, false);
  // çalışma masaları: ekran, klavye, fincan, defter, sandalye
  O.masalar.forEach(([x, z], i) => {
    b.box(G, b.pbr("ofMasa", "wood_table_001", { tint: "#f0d8b8", rep: 1 }), x - 0.85, x + 0.85, y + 0.7, y + 0.74, z - 0.4, z + 0.4);
    for (const sx of [-0.8, 0.76]) b.box(G, b.col("#3a3a46"), x + sx, x + sx + 0.04, y, y + 0.7, z - 0.36, z + 0.36);
    b.box(G, b.col("#24242e"), x - 0.4, x + 0.4, y + 0.92, y + 1.42, z + 0.2, z + 0.24); b.box(G, b.col("#24242e"), x - 0.05, x + 0.05, y + 0.74, y + 0.95, z + 0.2, z + 0.24); b.box(G, b.col("#24242e"), x - 0.16, x + 0.16, y + 0.74, y + 0.755, z + 0.1, z + 0.32);
    b.picture(G, ekranTex(i), x, y + 1.17, z + 0.195, 0.74, 0.45, Math.PI, { unlit: true }); b.picture(G, ekranTex(i + 1), x, y + 1.17, z + 0.245, 0.74, 0.45, 0, { unlit: true });
    b.kitAt(G, "computerKeyboard", { w: 0.36 }, x - 0.02, y + 0.74, z - 0.12, Math.PI); b.kitAt(G, "mug", { h: 0.1 }, x + 0.55, y + 0.74, z - 0.1, i); b.box(G, b.col(["#e8604a", "#f2c230", "#3a8ad8"][i]), x - 0.7, x - 0.48, y + 0.74, y + 0.765, z - 0.2, z + 0.1);
    chair(b, G, "chairDesk", 1.0, x, y, z - 0.8, x, z, { carpet: ["#3a6a8a", "#c8584a", "#4a8a6a"][i] });
  });
  // toplantı köşesi, kahve dolabı, tahta, bitkiler, saat, tablolar, kapı
  const [tx, tz] = O.toplanti; b.kitAt(G, "tableRound", { w: 1.15 }, tx, y, tz, 0, { wood: "#e8c8a0" }); for (const [dx, dz] of [[-0.85, 0], [0.85, 0], [0, 0.8]]) chair(b, G, "chairCushion", 0.9, tx + dx, y, tz + dz, tx, tz, { carpet: "#e8a04a" });
  b.kitAt(G, "laptop", { w: 0.34 }, tx - 0.2, y + 0.74, tz, 0.4); b.kitAt(G, "cup-coffee", { h: 0.13 }, tx + 0.2, y + 0.74, tz + 0.1);
  const [kx, kz] = O.kahve; b.box(G, b.col("#3f6f6a"), kx - 0.35, O.x1, y, y + 0.9, kz - 0.8, kz + 0.8); b.box(G, b.col("#f4efe6"), kx - 0.4, O.x1, y + 0.9, y + 0.94, kz - 0.83, kz + 0.83);
  b.kitAt(G, "kitchenCoffeeMachine", { h: 0.42 }, kx + 0.05, y + 0.94, kz - 0.4, -Math.PI / 2); for (let i = 0; i < 4; i++) b.kitAt(G, "mug", { h: 0.1 }, kx - 0.1, y + 0.94, kz + 0.1 + i * 0.16, i);
  b.picture(G, tahtaTex(), O.x0 + 0.04, y + 1.7, -2.4, 2.0, 1.12, Math.PI / 2); b.box(G, b.col("#a8acb8"), O.x0, O.x0 + 0.06, y + 1.11, y + 1.14, -3.4, -1.4);
  b.picture(G, printTex(1), O.x1 - 0.03, y + 1.8, -3.6, 0.6, 0.8, -Math.PI / 2); b.picture(G, printTex(2), O.x1 - 0.03, y + 1.8, -4.5, 0.6, 0.8, -Math.PI / 2);
  b.kitAt(G, "pottedPlant", { h: 1.3 }, O.x0 + 0.5, y, O.z0 + 0.5); b.kitAt(G, "pottedPlant", { h: 1.1 }, O.x1 - 0.5, y, O.z0 + 0.5, 1); b.kitAt(G, "plantSmall1", { h: 0.3 }, 199.2, P.y0 + 0.04, O.z0 + 0.06); b.kitAt(G, "trashcan", { h: 0.45 }, 199.2, y, -4.2); b.kitAt(G, "bookcaseOpenLow", { h: 0.85 }, O.x0 + 0.3, y, -4.4, Math.PI / 2);
  b.kitAt(G, "cardboardBoxClosed", { w: 0.5 }, 203.4, y, -2.7, 0.3); door(b, G, 202.4, y, O.z1 - 0.04, Math.PI, "#c8584a");
  neon(b, G, paint("ofis_neon", 700, 200, (g, r, w, h) => { g.clearRect(0, 0, w, h); txt(g, "OFİS", w / 2, h / 2, 150, "#ffffff"); void r; }), O.x1 - 0.04, y + 2.45, -2.2, 1.2, 0.34, -Math.PI / 2, 1.3, true);
  // ışık: "ozel" etiketi her ışık durumunda yanar; tek baskın sıcak + pencereden soğuk dolgu
  for (const x of [198, 200.4, 202.8]) { b.cyl(G, b.col("#2a2a34"), x, y + 2.25, -2.7, 0.008, 0.85, 6); bulb(b, G, x, y + 2.2, -2.7, 0.1, "#ffe6b8", 4); }
  tag(lights, G, "ozel", point("#ffe2b8", 11, [199.4, y + 2.2, -2.6], 8, 1.5), point("#ffe2b8", 8, [202.4, y + 2.2, -2.4], 7, 1.5), point("#bcdcff", 6, [200, y + 2.0, -5.2], 6, 1.6));
  return { group: G, lights, dyn };
};
