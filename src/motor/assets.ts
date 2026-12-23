// shared read-only assets (loaded once, used by both slots): CC0 Poly Haven HDRIs (image-based ambient light
// + the visible sky: a partly-cloudy day sky and a sunset sky, 2k) and 1k PBR texture sets (public/kits/polyhaven/,
// LICENSE.txt there). Textures are shared objects: three uploads them once per renderer; every material that needs its
// own repeat takes a clone (same image). No AI-painted images: the far scenery is real 3D (far.ts).
import * as THREE from "three";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { staticFile } from "remotion";

export const PBR_SETS = ["laminate_floor_02", "wood_floor_worn", "painted_plaster_wall", "red_brick_03", "asphalt_02", "wood_table_001", "dark_wooden_planks",
  "white_stucco", "clay_roof_tiles", "herringbone_pavement", "damaged_plaster", "wood_planks_grey", "concrete_floor"] as const;
export type PbrName = (typeof PBR_SETS)[number];
export type PbrSet = { map: THREE.Texture; normal: THREE.Texture; rough: THREE.Texture };
export type Assets = { hdr: { day: THREE.DataTexture | null; sunset: THREE.DataTexture | null; room: THREE.DataTexture | null }; pbr: Partial<Record<PbrName, PbrSet>> };

let P: Promise<Assets> | null = null;
export const loadAssets = () => {
  if (P) return P;
  const tl = new THREE.TextureLoader(), hl = new HDRLoader();
  const tex = (file: string, srgb: boolean) => tl.loadAsync(staticFile(`kits/polyhaven/${file}`)).then((t) => {
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;
  });
  const hdr = (file: string) => hl.loadAsync(staticFile(`kits/polyhaven/${file}`)).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t as THREE.DataTexture; }).catch(() => null);
  P = Promise.all([
    hdr("kloofendal_48d_partly_cloudy_puresky_2k.hdr"), hdr("belfast_sunset_puresky_2k.hdr"), hdr("small_empty_room_1_1k.hdr"),
    Promise.all(PBR_SETS.map((n) => Promise.all([tex(`${n}_diff_1k.jpg`, true), tex(`${n}_nor_1k.jpg`, false), tex(`${n}_rough_1k.jpg`, false)])
      .then(([map, normal, rough]) => [n, { map, normal, rough }] as const).catch(() => [n, null] as const))),
  ]).then(([day, sunset, room, sets]) => ({
    hdr: { day, sunset, room },
    pbr: Object.fromEntries(sets.filter((s) => s[1])) as Partial<Record<PbrName, PbrSet>>,
  }));
  return P;
};
