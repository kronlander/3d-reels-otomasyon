// The far scenery as REAL 3D:
//   - the city beyond the built street: ~2000 instanced building blocks (one InstancedMesh) in a street grid that
//     continues the main street to the horizon both ways; plaster in per-instance colours with a world-space window
//     grid (4 bay variants hashed per cell: shutters, balconies, wide windows), a darker shop band at street level,
//     window glow at sunset; pitched terracotta roofs on half of them (a second InstancedMesh), flat roofs + parapet
//     on the rest
//   - CC0 Kenney trees (instanced) along the far streets and in small parks
//   - a terrain mesh: the city floor, rising into rolling hills (vertex-coloured fields, tree dots as instanced crowns,
//     small white villages with red roofs as instanced boxes) several hundred metres to 1.5 km out
//   - fog gives the aerial perspective (looks.ts per light state); the HDRI is the sky (world.ts)
// Seeded, both slots build the same layout. Nothing casts or receives shadows (outside the sun's shadow box anyway).
import * as THREE from "three";
import { Builder } from "./build";
import { Kits } from "./kit";
import { farWinTex, farWinGlowTex } from "./tex_vg";
import { NOINK } from "./ink";
import { BOS_ALAN } from "../setler/olculer";

const hh = (i: number, s: number) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
/** the area the hand-built street occupies (no far blocks here) */
const NEAR = { x0: -75, x1: 72, z0: -45, z1: 28 };
/** the places built away from the street (the old bar, the little red bar, the Lisbon lane) keep clear too */
const AWAY = [BOS_ALAN];
const inNear = (x0: number, x1: number, z0: number, z1: number) => [NEAR, ...AWAY].some((N) => x1 > N.x0 && x0 < N.x1 && z1 > N.z0 && z0 < N.z1);
/** terrain height: flat city floor, rolling hills beyond ~600 m */
export const terrainY = (x: number, z: number) => {
  const r = Math.hypot(x, z * 1.15), k = Math.min(1, Math.max(0, (r - 520) / 520)), kk = k * k * (3 - 2 * k);
  const n = 0.55 * Math.sin(x * 0.0061 + 1.3) * Math.cos(z * 0.0053 + 0.4) + 0.3 * Math.sin(x * 0.017 + z * 0.011) + 0.15 * Math.sin(z * 0.031 - x * 0.007);
  // the gulf basin south of the quay (z > 60); the far-shore hills rise out of it
  const basin = 5 * (z > 58 ? Math.min(1, (z - 58) / 10) : 0);
  return kk * (55 + 70 * (0.5 + 0.5 * n)) - 0.05 - basin;
};

const winMaterial = (b: Builder) => {
  const map = b.tex(farWinTex()), glow = b.tex(farWinGlowTex(), false, true);
  map.wrapS = map.wrapT = THREE.ClampToEdgeWrapping;
  const m = new THREE.MeshStandardMaterial({ map, roughness: 0.9, metalness: 0, emissive: "#ffffff", emissiveMap: glow, emissiveIntensity: 0 });
  const u = { uGlow: { value: 0 } };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vgW; varying vec3 vgN;")
      .replace("#include <fog_vertex>", `#include <fog_vertex>
        vec4 vgP = vec4(transformed, 1.0);
        vec3 vgn = objectNormal;
        #ifdef USE_INSTANCING
          vgP = instanceMatrix * vgP; vgn = mat3(instanceMatrix) * vgn;
        #endif
        vgW = (modelMatrix * vgP).xyz; vgN = normalize(mat3(modelMatrix) * vgn);`);
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vgW; varying vec3 vgN; uniform float uGlow;\nfloat vgH(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }")
      .replace("#include <map_fragment>", `
        vec2 vgUv = vec2(abs(vgN.x) > 0.5 ? vgW.z : vgW.x, vgW.y - 3.4) / vec2(3.2, 3.0);
        vec2 vgCell = floor(vgUv);
        float vgV = floor(vgH(vgCell + floor(vgW.xz / 23.0)) * 4.0);
        vec2 vgQ = vec2(mod(vgV, 2.0), floor(vgV / 2.0)) * 0.5;
        vec2 vgT = vgQ + fract(vgUv) * 0.5;
        vec4 vgC = texture2D(map, vec2(vgT.x, 1.0 - vgT.y));
        float vgRoof = step(0.5, abs(vgN.y));
        float vgShop = step(vgW.y, 3.3);
        vec3 vgCol = mix(vgC.rgb, vec3(0.42, 0.36, 0.38), vgShop * 0.75);
        vgCol = mix(vgCol, vec3(0.55, 0.5, 0.52), vgRoof);
        diffuseColor.rgb *= vgCol;
        float vgLit = step(vgH(vgCell * 1.7 + 3.1), 0.28) * (1.0 - vgRoof) * (1.0 - vgShop) * uGlow;
        `)
      .replace("#include <emissivemap_fragment>", `
        vec4 vgE = texture2D(emissiveMap, vec2(vgT.x, 1.0 - vgT.y));
        totalEmissiveRadiance = vgE.rgb * vgLit * 1.4;`);
  };
  m.customProgramCacheKey = () => "vgFarWin1";
  return { m, u };
};

export type Far = { group: THREE.Group; update: (glow: number, night: boolean) => void };
export const buildFar = (b: Builder, kits: Kits): Far => {
  const G = new THREE.Group(); G.userData.nomerge = true; b.root.add(G);
  // ---- building blocks ----
  type Blk = { x: number; z: number; w: number; d: number; h: number; col: string; roof: boolean };
  const blks: Blk[] = [];
  const walls = ["#f0d2a8", "#e8b89a", "#f4e2c4", "#c9d8c0", "#e8c8b8", "#f2dcb0", "#d8c0d8", "#f6ead8", "#c8d4e4", "#e0b8a0"];
  let seed = 1;
  const add = (x0: number, x1: number, z0: number, z1: number, floors: number) => {
    const s = seed++;
    if (AWAY.some((N) => x1 > N.x0 && x0 < N.x1 && z1 > N.z0 && z0 < N.z1)) return;
    blks.push({ x: (x0 + x1) / 2, z: (z0 + z1) / 2, w: x1 - x0, d: z1 - z0, h: 3.4 + 3 * (floors - 1) + 0.6, col: walls[Math.floor(hh(s, 1) * walls.length)], roof: hh(s, 2) < 0.5 });
  };
  // the main street continued both ways (north side z -12..0, south side z 13..25)
  for (const dir of [-1, 1]) {
    let x = dir < 0 ? -75 : 72;
    while (Math.abs(x) < 470) {
      const w = 8 + hh(seed, 5) * 7, x1 = x + dir * w;
      if (Math.abs(x) % 90 > 78) { x = x1 + dir * 12; continue; }       // a cross street now and then
      add(Math.min(x, x1), Math.max(x, x1), -12, 0, 3 + Math.floor(hh(seed, 6) * 4));
      add(Math.min(x, x1), Math.max(x, x1), 13, 25, 3 + Math.floor(hh(seed, 7) * 4));
      x = x1;
    }
  }
  // the seafront row facing the gulf (two-three storeys, z 34..46) the whole length of the shore
  for (let x = -480; x < 480;) {
    const w = 9 + hh(seed, 5) * 6;
    if (Math.abs(x) % 70 > 62) { x += w + 8; continue; }                  // a side street to the sea now and then
    add(x, x + w, 34, 46, 2 + Math.floor(hh(seed, 8) * 2));
    x += w;
  }
  // the grid all round (40 m pitch, 2 x 2 buildings per block), thinning out with distance; nothing south of z 30
  // (the seafront + the sea)
  for (let gx = -480; gx < 480; gx += 40) for (let gz = -480; gz < 0; gz += 40) {
    if (gz > -18 && gz < 30 && Math.abs(gx) > 60) continue;                 // keep the main street corridor
    if (inNear(gx, gx + 40, gz, gz + 40)) continue;
    const r = Math.hypot(gx + 20, gz + 20), cell = gx * 1000 + gz;
    if (r > 300 && hh(cell, 3) < (r - 300) / 260) continue;
    if (hh(cell, 9) < 0.06) continue;                                       // a park
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
      const x0 = gx + 5 + i * 15, z0 = gz + 5 + j * 15, w = 12 + hh(cell + i, j + 11) * 3, d = 12 + hh(cell + j, i + 13) * 3;
      if (inNear(x0, x0 + w, z0, z0 + d)) continue;
      const tall = hh(cell + i * 7 + j, 17) < 0.06;
      add(x0, x0 + w, z0, z0 + d, tall ? 9 + Math.floor(hh(cell, 19) * 5) : 3 + Math.floor(hh(cell + i + j, 21) * 4));
    }
  }
  const box = new THREE.BoxGeometry(1, 1, 1); box.translate(0, 0.5, 0);
  const { m: wm, u } = winMaterial(b);
  const IM = new THREE.InstancedMesh(box, wm, blks.length);
  const roofs = blks.filter((k) => k.roof);
  const prism = (() => { // unit gable prism, ridge along x, base y 0..0, height 1
    const g = new THREE.BufferGeometry();
    const p = [-0.5, 0, 0.5, 0.5, 0, 0.5, 0.5, 1, 0, -0.5, 0, 0.5, 0.5, 1, 0, -0.5, 1, 0, 0.5, 0, -0.5, -0.5, 0, -0.5, -0.5, 1, 0, 0.5, 0, -0.5, -0.5, 1, 0, 0.5, 1, 0, -0.5, 0, -0.5, -0.5, 0, 0.5, -0.5, 1, 0, 0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 1, 0];
    g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g;
  })();
  const roofM = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.85 });
  const RM = new THREE.InstancedMesh(prism, roofM, roofs.length);
  const parM = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.9 });
  const flats = blks.filter((k) => !k.roof);
  const PM = new THREE.InstancedMesh(box, parM, flats.length * 2);
  const o = new THREE.Object3D(), c = new THREE.Color();
  blks.forEach((k, i) => {
    const y0 = terrainY(k.x, k.z);
    o.position.set(k.x, y0, k.z); o.rotation.set(0, 0, 0); o.scale.set(k.w, k.h, k.d); o.updateMatrix(); IM.setMatrixAt(i, o.matrix);
    IM.setColorAt(i, c.set(k.col));
  });
  roofs.forEach((k, i) => {
    o.position.set(k.x, terrainY(k.x, k.z) + k.h, k.z); o.scale.set(k.w + 0.6, 2.2 + 0.08 * k.d, k.d + 0.6); o.updateMatrix(); RM.setMatrixAt(i, o.matrix);
    RM.setColorAt(i, c.set(hh(i, 4) < 0.75 ? "#c8603e" : "#8a7a7a"));
  });
  flats.forEach((k, i) => { // parapet slab + a water tank / stair box per flat roof
    const y = terrainY(k.x, k.z) + k.h;
    o.position.set(k.x, y, k.z); o.scale.set(k.w, 0.45, k.d); o.updateMatrix(); PM.setMatrixAt(i * 2, o.matrix); PM.setColorAt(i * 2, c.set(k.col).multiplyScalar(0.92));
    o.position.set(k.x + (hh(i, 6) - 0.5) * k.w * 0.5, y, k.z + (hh(i, 7) - 0.5) * k.d * 0.5); o.scale.set(2.2, 2.0, 2.2); o.updateMatrix(); PM.setMatrixAt(i * 2 + 1, o.matrix); PM.setColorAt(i * 2 + 1, c.set("#d8d4dc"));
  });
  for (const m of [IM, RM, PM]) { m.castShadow = false; m.receiveShadow = false; m.frustumCulled = false; G.add(m); }
  // ---- CC0 Kenney trees along the far streets / parks (instanced, one InstancedMesh per tree mesh) ----
  const treeSpots: [number, number, number][] = [];
  for (let i = 0; i < 520; i++) {
    const x = (hh(i, 31) - 0.5) * 900, z = (hh(i, 37) - 0.5) * 900;
    if (inNear(x - 3, x + 3, z - 3, z + 3)) continue;
    if (blks.some((k) => Math.abs(k.x - x) < k.w / 2 + 2 && Math.abs(k.z - z) < k.d / 2 + 2)) continue;
    if (z > -2 && z < 15 && Math.abs(x) > 74) { if (z > 0.6 && z < 12.4) continue; }   // never on the road
    if (z > 26) continue;                                                                // the seafront + the sea
    treeSpots.push([x, z, 5 + hh(i, 41) * 4]);
  }
  for (let z = -1; z <= 14; z += 15) for (let x = -470; x < 470; x += 17) if (Math.abs(x) > 80 && !inNear(x - 4, x + 8, z - 3, z + 13)) treeSpots.push([x + hh(x, z) * 4, z === -1 ? 1.6 : 11.4, 5 + hh(x, 3) * 2]);
  const src = kits["tree_oak"] as THREE.Object3D | undefined;
  if (src) {
    const leaf = new THREE.MeshStandardMaterial({ color: "#5aa04a", roughness: 0.9 }), bark = new THREE.MeshStandardMaterial({ color: "#7a5236", roughness: 0.9 });
    src.updateMatrixWorld(true);
    const box3 = new THREE.Box3().setFromObject(src), sz = box3.getSize(new THREE.Vector3());
    src.traverse((n) => {
      const mesh = n as THREE.Mesh;
      if (!mesh.isMesh) return;
      const g = mesh.geometry.clone(); g.applyMatrix4(mesh.matrixWorld); g.translate(0, -box3.min.y, 0);
      const mats = (Array.isArray(mesh.material) ? mesh.material : [mesh.material]).map((mm) => ((mm as THREE.Material).name?.includes("leaf") ? leaf : bark));
      const T = new THREE.InstancedMesh(g, mats.length > 1 ? mats : mats[0], treeSpots.length);
      treeSpots.forEach(([x, z, h], i) => { const s = h / sz.y; o.position.set(x, terrainY(x, z), z); o.rotation.set(0, hh(i, 51) * 6, 0); o.scale.set(s, s, s); o.updateMatrix(); T.setMatrixAt(i, o.matrix); T.setColorAt(i, c.setHSL(0.27 + 0.06 * hh(i, 53), 0.45, 0.42 + 0.12 * hh(i, 57))); });
      T.frustumCulled = false; G.add(T);
    });
  }
  // ---- the main street's road + pavements continued to the horizon both ways ----
  const roadM = new THREE.MeshStandardMaterial({ color: "#6a6a74", roughness: 0.95 }), paveM = new THREE.MeshStandardMaterial({ color: "#b8aca0", roughness: 0.95 }), lineM = new THREE.MeshStandardMaterial({ color: "#e8e4dc", roughness: 0.9 });
  for (const s of [-1, 1]) {
    const x0 = s < 0 ? -480 : 90, x1 = s < 0 ? -90 : 480, L = x1 - x0, cx = (x0 + x1) / 2;
    const rd = new THREE.Mesh(new THREE.PlaneGeometry(L, 7), roadM); rd.rotation.x = -Math.PI / 2; rd.position.set(cx, 0.0, 6.5); G.add(rd);
    for (const [z, w] of [[1.5, 3], [11.5, 3]] as const) { const pv = new THREE.Mesh(new THREE.BoxGeometry(L, 0.15, w), paveM); pv.position.set(cx, 0.075, z); G.add(pv); }
    const ln = new THREE.Mesh(new THREE.PlaneGeometry(L, 0.16), lineM); ln.rotation.x = -Math.PI / 2; ln.position.set(cx, 0.012, 6.5); G.add(ln);
  }
  // ---- the gulf: one big sea plane south of the quay (z > 60), glossy, takes the HDRI; the far-shore hills rise out
  //      of it (terrainY > 0 beyond ~520 m) ----
  const seaM = new THREE.MeshStandardMaterial({ color: "#2f6a9a", roughness: 0.16, metalness: 0.15, envMapIntensity: 1.25 });
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(6000, 3000), seaM); sea.rotation.x = -Math.PI / 2; sea.position.set(0, -0.35, 60 + 1500); sea.frustumCulled = false; G.add(sea);
  // the seafront road (z 47..53) continued beyond the built Kordon both ways
  for (const s2 of [-1, 1]) {
    const x0 = s2 < 0 ? -2000 : 120, x1 = s2 < 0 ? -400 : 2000, L = x1 - x0;
    const rd = new THREE.Mesh(new THREE.PlaneGeometry(L, 13), roadM); rd.rotation.x = -Math.PI / 2; rd.position.set((x0 + x1) / 2, 0.01, 53.5); G.add(rd);
  }
  // ---- terrain: city floor + hills (vertex colours: fields, meadows, darker woods) ----
  const tg = new THREE.PlaneGeometry(5200, 5200, 220, 220); tg.rotateX(-Math.PI / 2);
  const pos = tg.attributes.position as THREE.BufferAttribute, cols: number[] = [];
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i), y = terrainY(x, z); pos.setY(i, y);
    const r = Math.hypot(x, z * 1.15);
    if (r < 470) { c.set("#9a948e"); }
    else {
      const f = Math.sin(x * 0.021 + Math.sin(z * 0.013) * 2) * Math.sin(z * 0.019 + 0.7);
      c.set(f > 0.55 ? "#c8c070" : f < -0.6 ? "#3f7a44" : "#6aaa52").lerp(new THREE.Color("#8ab868"), Math.min(1, y / 140) * 0.5);
    }
    cols.push(c.r, c.g, c.b);
  }
  tg.setAttribute("color", new THREE.Float32BufferAttribute(cols, 3)); tg.computeVertexNormals();
  const terrain = new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }));
  terrain.position.y = -0.04; terrain.frustumCulled = false; G.add(terrain);
  // tree crowns + villages on the hills
  const crown = new THREE.IcosahedronGeometry(1, 1);
  const CR = new THREE.InstancedMesh(crown, new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 1, flatShading: true }), 2600);
  let n = 0;
  for (let i = 0; i < 6000 && n < 2600; i++) {
    const a = hh(i, 61) * Math.PI * 2, r = 560 + hh(i, 67) * 1500, x = Math.cos(a) * r, z = Math.sin(a) * r / 1.15;
    const y = terrainY(x, z); if (y < 12) continue;
    const s = 4 + hh(i, 71) * 5;
    o.position.set(x, y + s * 0.6, z); o.rotation.set(0, 0, 0); o.scale.set(s, s * 1.15, s); o.updateMatrix(); CR.setMatrixAt(n, o.matrix);
    CR.setColorAt(n, c.setHSL(0.28 + 0.05 * hh(i, 73), 0.5, 0.26 + 0.1 * hh(i, 79))); n++;
  }
  CR.count = n; CR.frustumCulled = false; G.add(CR);
  const VH = new THREE.InstancedMesh(box, new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.9 }), 700);
  const VR = new THREE.InstancedMesh(prism, new THREE.MeshStandardMaterial({ color: "#c8603e", roughness: 0.9 }), 700);
  let v = 0;
  for (let vi = 0; vi < 28 && v < 690; vi++) {
    const a = hh(vi, 81) * Math.PI * 2, r = 700 + hh(vi, 83) * 900, cx = Math.cos(a) * r, cz = Math.sin(a) * r / 1.15;
    for (let k = 0; k < 24 && v < 690; k++) {
      const x = cx + (hh(vi * 50 + k, 85) - 0.5) * 70, z = cz + (hh(vi * 50 + k, 87) - 0.5) * 70, y = terrainY(x, z), w = 7 + hh(k, vi) * 5, h = 5 + hh(k + 3, vi) * 4;
      o.position.set(x, y - 0.5, z); o.rotation.set(0, hh(k, vi + 2) * 3, 0); o.scale.set(w, h, w * 0.8); o.updateMatrix(); VH.setMatrixAt(v, o.matrix); VH.setColorAt(v, c.set(hh(k, 5) < 0.7 ? "#f6efe4" : "#f0d8b0"));
      o.position.set(x, y - 0.5 + h, z); o.scale.set(w + 0.6, 2.4, w * 0.8 + 0.6); o.updateMatrix(); VR.setMatrixAt(v, o.matrix); v++;
    }
  }
  VH.count = v; VR.count = v; VH.frustumCulled = VR.frustumCulled = false; G.add(VH, VR);
  // ---- night: the lights of the far shore (streets climbing the hills, the shoreline), additive dots ----
  const lp: number[] = [];
  for (let i = 0; i < 9000 && lp.length < 3 * 2600; i++) {
    const x = (hh(i, 91) - 0.5) * 2600, z = 300 + hh(i, 93) * 1200, y = terrainY(x, z);
    if (y < 0.5 || y > 75) continue;
    if (hh(i, 97) > 0.55 + 0.4 * Math.max(0, 1 - y / 25)) continue;
    lp.push(x, y + 1.5, z);
  }
  const lg = new THREE.BufferGeometry(); lg.setAttribute("position", new THREE.Float32BufferAttribute(lp, 3));
  const dot = document.createElement("canvas"); dot.width = dot.height = 32;
  { const g = dot.getContext("2d")!, gr = g.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.3, "rgba(255,230,190,0.8)"); gr.addColorStop(1, "rgba(255,200,140,0)"); g.fillStyle = gr; g.fillRect(0, 0, 32, 32); }
  const lm = new THREE.PointsMaterial({ map: new THREE.CanvasTexture(dot), color: new THREE.Color("#ffd8a0").multiplyScalar(2.2), size: 5, sizeAttenuation: false, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  const lights = new THREE.Points(lg, lm); lights.frustumCulled = false; lights.visible = false; lights.layers.set(NOINK); G.add(lights);
  return { group: G, update: (glow, night) => { u.uGlow.value = glow; lights.visible = night; seaM.color.set(night ? "#0c1430" : "#2f6a9a"); seaM.envMapIntensity = night ? 0.6 : 1.25; } };
};
