// Bir tuvalin tam dünyası: sokak + seçilen setler + uzak şehir, ışık düzeni, gökyüzü, gölge, oyuncu kartları.
// guncelle(çekim, kare, kamera) her şeyi (çekim, kare)'nin saf fonksiyonu olarak kurar; iki tuval hiçbir şey paylaşmaz.
import * as THREE from "three";
import { getInputProps } from "remotion";
import { Builder, mergeStatic } from "./build";
import { Kits } from "./kit";
import { Assets } from "./assets";
import { Parts } from "./setkit";
import { buildFar, Far } from "./far";
import { Pool, Actor, Fx, makeGeos } from "./kart";
import { NOINK } from "./ink";
import { RIG } from "./isik";
import { dressDecals } from "./decals";
import { nightSkyTex } from "./tex_vg";
import { V3, hh, Video, Dunya, runCam } from "./core";
import { buildSokak } from "../setler/sokak";
import { buildDukkan } from "../setler/dukkan";
import { buildKafe } from "../setler/kafe";
import { buildEv } from "../setler/ev";

type Env = Record<"day" | "sunset" | "night", THREE.Texture | null>;
/** hata ayıklama (kare.mjs --props): {"dbgCam":{pos,look,fov}} serbest kamera, {"nocast":true} karaktersiz */
const dbg = () => getInputProps() as { dbgCam?: { pos: V3; look: V3; fov: number }; nocast?: boolean };

export class World {
  root: THREE.Group;
  private lights: THREE.Light[]; private dyn: Dunya;
  private hemi = new THREE.HemisphereLight("#fff", "#888", 1); private sun = new THREE.DirectionalLight("#ffffff", 0);
  private fog = new THREE.Fog("#000000", 10, 100); private envs: Env; private hdr: Env; private far: Far;
  private pool = new Pool(); private actors: Actor[] = []; private fxs: Fx[] = []; private geos = makeGeos();
  private right = new THREE.Vector3(); private up = new THREE.Vector3();

  constructor(private V: Video, kits: Kits, assets: Assets, gl: THREE.WebGLRenderer) {
    const b = new Builder(kits, assets), S = V.setler; this.root = b.root;
    const parts: Parts[] = [buildSokak(b, S)];
    if (S.orta === "dukkan") parts.push(buildDukkan(b, S.tabelalar));
    if (S.orta === "ev") parts.push(buildEv(b));
    if (S.kafe) parts.push(buildKafe(b));
    for (const k of V.ozelSetler ?? []) parts.push(k(b));
    this.lights = parts.flatMap((p) => p.lights); this.dyn = Object.assign({}, ...parts.map((p) => p.dyn));
    this.sun.castShadow = true; this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.03; this.sun.shadow.camera.layers.enable(NOINK);
    this.root.add(this.hemi, this.sun, this.sun.target);
    this.far = buildFar(b, kits); dressDecals(b);
    b.allMats.forEach((m) => { m.fog = true; });
    mergeStatic(this.root);
    const pm = new THREE.PMREMGenerator(gl), env = (t: THREE.DataTexture | null) => (t ? pm.fromEquirectangular(t).texture : null);
    const sunset = env(assets.hdr.sunset); this.envs = { day: env(assets.hdr.day), sunset, night: sunset }; pm.dispose();
    const night = new THREE.CanvasTexture(nightSkyTex()); night.mapping = THREE.EquirectangularReflectionMapping; night.colorSpace = THREE.SRGBColorSpace;
    this.hdr = { day: assets.hdr.day, sunset: assets.hdr.sunset, night };
  }
  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root, this.geos.body, this.geos.blank)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root, this.geos.card, this.geos.blank)); return this.fxs[i]; }

  guncelle(take: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const V = this.V, D = this.dyn, state = V.isik[take] ?? "gunduz", rig = RIG[state], P = dbg(), T = V.cekimler.find((t) => t.n === take)!;
    const kam = (ff: number) => runCam(V.kameralar[take], ff), c = P.dbgCam ? { roll: 0, ...P.dbgCam } : kam(f);
    cam.position.set(...c.pos);
    const d = new THREE.Vector3(...c.look).sub(cam.position);
    if (Math.abs(d.y) / (d.length() || 1) > 0.97) cam.up.set(0, 0, -1); else cam.up.set(0, 1, 0);
    cam.lookAt(...c.look); cam.rotateZ(c.roll); cam.fov = c.fov; cam.near = 0.03; cam.far = 3200; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); cam.layers.enable(NOINK);

    // ---- set parçaları: varsayılanlar, sonra videonun kendi `dunya` fonksiyonu ----
    const durum = V.dukkanDurum?.(take, f) ?? [0, 1, 2].map(() => ({ kepenk: 0, isik: true }));
    if (V.setler.orta === "dukkan") for (let i = 0; i < 3; i++) {
      const k = Math.max(0.001, durum[i].kepenk), sh = D[`kepenk${i}`], plane = sh.children[0] as THREE.Mesh, bar = sh.children[1];
      D[`sis${i}`].rotation.y = f * 0.035 + i; D[`isik${i}`].visible = durum[i].isik;
      plane.scale.y = k; plane.visible = k > 0.01; bar.position.y = -2.7 * k + 0.01;
      (plane.userData.mat as THREE.MeshStandardMaterial).map!.repeat.set(1.6, (2.7 * k) / 0.5);
      if (i === 1) D.kapali.visible = k > 0.97;
    }
    if (V.setler.orta === "ev") { D.aile.visible = true; D.eski.visible = false; D.kapiAcik.visible = false; D.kapiKapali.visible = true; D.ocak.visible = false; }
    D.durak.visible = D.otobus.visible = false;
    const gun = state === "gunduz" || state === "gunbatimi", c0 = kam(T.a), c1 = kam(T.b - 1);
    const mesgul = (z: number) => [c0, c1].some((x) => x.pos[1] < 4 && x.pos[2] > 3 && Math.abs(x.pos[2] - z) < 3.6);   // kameranın durduğu şeritten araba geçmez
    D.cars.children.forEach((car, i) => {
      const bati = i % 2 === 0, v = (bati ? -1 : 1) * (0.16 + 0.05 * hh(i, 3)), x = ((((hh(i, 1) * 180 + v * f) % 180) + 180) % 180) - 90;
      car.visible = gun && !mesgul(bati ? 5.0 : 8.1); car.position.set(x, 0, bati ? 5.0 : 8.1); car.rotation.y = bati ? -Math.PI / 2 : Math.PI / 2;
    });
    V.dunya?.(take, f, D);

    // ---- ışık ----
    for (const l of this.lights) {
      const t = l.userData.tag as string, m = /^(shop|cold|red|pool)(\d)$/.exec(t);
      l.visible = m ? rig.tags.includes(m[1]) && durum[+m[2]].isik && durum[+m[2]].kepenk < 0.95 : t === "ozel" ? true : t === "ocak" ? !!D.ocak?.visible : rig.tags.includes(t);
      l.intensity = (l.userData.guc ??= l.intensity) * (m && state === "gunduz" ? 0.3 : 1);   // gündüz dükkan lambası güneşi bastırmasın
    }
    this.hemi.color.set(rig.sky); this.hemi.groundColor.set(rig.ground); this.hemi.intensity = rig.hemi;
    const S = rig.sun, G = V.golge?.(take) ?? { target: [c.look[0], 0, c.look[2]] as V3, half: 9 }, sd = new THREE.Vector3(...S.dir).normalize(), sc = this.sun.shadow.camera;
    this.sun.color.set(S.col); this.sun.intensity = S.I; this.sun.target.position.set(...G.target); this.sun.position.set(...G.target).addScaledVector(sd, -60);
    if (sc.right !== G.half || this.sun.shadow.mapSize.x !== S.map) {
      sc.left = sc.bottom = -G.half; sc.right = sc.top = G.half; sc.near = 1; sc.far = 140; sc.updateProjectionMatrix(); this.sun.shadow.mapSize.set(S.map, S.map);
      if (this.sun.shadow.map) { this.sun.shadow.map.dispose(); (this.sun.shadow as { map: THREE.WebGLRenderTarget | null }).map = null; }
    }
    this.sun.shadow.radius = S.radius;
    scene.environment = this.envs[rig.env]; scene.environmentIntensity = rig.envI; scene.environmentRotation.set(0, rig.bgYaw, 0);
    scene.background = this.hdr[rig.env]; scene.backgroundIntensity = rig.bgI; scene.backgroundRotation.set(0, rig.bgYaw, 0);
    this.fog.color.set(rig.fog); this.fog.near = rig.near; this.fog.far = rig.far; scene.fog = this.fog;
    this.far.update(rig.winGlow, state !== "gunduz");

    // ---- oyuncular + efektler ----
    this.right.setFromMatrixColumn(cam.matrixWorld, 0); this.up.setFromMatrixColumn(cam.matrixWorld, 1);
    const st = V.sahne(take, f, { pos: cam.position, right: this.right, up: this.up });
    if (P.nocast) { st.places = []; st.fx = []; }
    st.places.forEach((p, i) => {
      const a = this.actor(i), [w, h, k] = p.size ?? [600, 1000, 1], s = p.scale ?? 1;
      a.r = this.pool.req(p.key, w, h, k, p.draw); a.mesh.visible = a.mesh.castShadow = true; a.mesh.position.set(p.x, p.y, p.z); a.mesh.scale.set(p.mirror ? -s : s, s, s);
      if (p.flat !== undefined) a.mesh.rotation.set(-Math.PI / 2, p.flat, 0, "YXZ"); else a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), 0, "YXZ");
      a.u.uTint.value.set(...(p.tint ?? st.tint)); a.u.uDir.value = Math.cos(st.light) >= 0 ? 1 : -1;
    });
    for (let i = st.places.length; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    st.fx.forEach((p, i) => {
      const e = this.fx(i); e.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw); e.use(p); e.mesh.visible = true; e.mesh.position.set(p.x, p.y, p.z);
      if (p.kadrajda) {
        const r = e.mesh.position.clone().sub(cam.position), u = r.dot(new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion)), yy = Math.tan((cam.fov * Math.PI) / 360) * u, xx = (yy * 1080) / 1920;
        const sx = r.dot(this.right), sy = r.dot(this.up), lx = Math.max(0, xx * 0.94 - p.w / 2), ly = Math.max(0, yy * 0.9 - p.h / 2);
        e.mesh.position.addScaledVector(this.right, Math.max(-lx, Math.min(lx, sx)) - sx).addScaledVector(this.up, Math.max(-ly, Math.min(ly, sy)) - sy);
      }
      if (p.flat) e.mesh.rotation.set(-Math.PI / 2, 0, p.rot ?? 0, "XYZ"); else if (p.yaw !== undefined) e.mesh.rotation.set(0, p.yaw, p.rot ?? 0, "YXZ"); else { e.mesh.quaternion.copy(cam.quaternion); e.mesh.rotateZ(p.rot ?? 0); }
      e.mesh.scale.set(p.w, p.h, 1);
    });
    for (let i = st.fx.length; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush(); st.places.forEach((_, i) => this.actors[i].bind()); st.fx.forEach((_, i) => this.fxs[i].bind());
    const o = V.odak(take, f), fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion);
    return { focus: Math.max(0.2, new THREE.Vector3(...(o.focus ?? c.look)).sub(cam.position).dot(fwd)), cInf: o.cInf, state };
  }
}
