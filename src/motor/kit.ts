// CC0 kits (public/kits/: Kenney Furniture Kit 2.0, Food Kit, Car Kit, Nature Kit trees/bushes; licence files next to
// the models).
// Loaded once (read-only GLTF scenes, shared geometry); every World clones them with its OWN Lambert materials, so
// the two canvases never share a material or uniform.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";

const FURN = ["bedSingle", "bedDouble", "cabinetBedDrawerTable", "cabinetBedDrawer", "lampRoundTable", "lampSquareTable", "lampSquareCeiling",
  "lampRoundFloor", "bookcaseOpen", "bookcaseOpenLow", "books", "plantSmall1", "plantSmall2", "plantSmall3", "pottedPlant", "pillow", "pillowBlue",
  "pillowLong", "bear", "desk", "chairDesk", "chair", "chairCushion", "chairRounded", "computerScreen", "computerKeyboard", "computerMouse",
  "laptop", "speaker", "speakerSmall", "trashcan", "cardboardBoxOpen", "cardboardBoxClosed", "coatRackStanding", "sideTable", "kitchenCoffeeMachine",
  "kitchenBlender", "stoolBar", "tableRound", "radio", "kitchenFridgeSmall", "toaster", "loungeChair", "benchCushion", "ceilingFan", "lampWall",
  "tableCoffee", "cabinetTelevision", "televisionModern", "loungeSofa", "stoolBarSquare", "kitchenBar", "kitchenBarEnd", "lampSquareFloor",
  "kitchenFridgeLarge", "kitchenMicrowave", "kitchenCabinet", "bench", "loungeChairRelax", "chairModernCushion", "deskCorner", "rugRound",
  "bookcaseClosedWide", "sideTableDrawers", "coatRack"];
const FOOD = ["cup-coffee", "cup-saucer", "cup", "mug", "cake", "cupcake", "donut-chocolate", "donut-sprinkles", "croissant", "muffin", "cookie",
  "burger", "burger-cheese", "fries", "soda-can", "can", "plate", "pie", "frappe", "glass", "sandwich", "waffle", "cookie-chocolate", "cake-birthday",
  "bowl", "pizza-box", "cocktail", "glass-wine", "wine-red", "wine-white", "soda-bottle", "soda-glass", "cookie", "cup-tea"];
const CAR = ["sedan", "hatchback-sports", "van", "taxi", "suv", "delivery", "cone", "sedan-sports"];
const NATURE = ["tree_oak", "tree_default", "tree_fat", "tree_detailed", "tree-high-round", "tree_cone", "plant_bush", "plant_bushLarge", "plant_bushDetailed", "hedge", "flower_redA", "flower_yellowA", "flower_purpleA"];

export type Kits = Record<string, THREE.Object3D>;
/** still images used as in-scene textures (loaded with the kits): Selin's rooftop photo (S4), a map frame */
export const IMG: Record<string, HTMLImageElement> = {};
export const loadImg = (key: string, file: string) => new Promise<void>((res) => { const im = new Image(); im.onload = () => { IMG[key] = im; res(); }; im.onerror = () => res(); im.src = staticFile(file); });
let kitsP: Promise<Kits> | null = null;
export const loadKits = () => {
  if (!kitsP) {
    const loader = new GLTFLoader();
    const one = (dir: string, n: string) => loader.loadAsync(staticFile(`kits/${dir}/${n}.glb`)).then((g) => [n, g.scene] as const).catch(() => [n, null] as const);
    kitsP = Promise.all([...FURN.map((n) => one("furniture", n)), ...FOOD.map((n) => one("food", n)), ...CAR.map((n) => one("car", n)), ...NATURE.map((n) => one("nature", n))])
      .then((list) => Object.fromEntries(list.filter((e) => e[1]).map(([n, s]) => [n, s!])) as Kits);
  }
  return kitsP;
};

/** renk verilmeyen bitki/çiçek malzemelerinin varsayılanı (modellerin kendi rengi turkuaz ve soluk) */
const DOGAL: Record<string, string> = { grass: "#5aa84a", leafsGreen: "#5aa04a", plant: "#4fa35a", woodBark: "#7a5236", colorRed: "#ff4a5e", colorYellow: "#ffd23a", colorPurple: "#b98aff" };
export type Size = { w?: number; h?: number; d?: number };
/** world-local kit instancer: Lambert copies of the kit materials (recoloured by material name), uniform scale to a
 *  target size, pivot at the bottom centre */
export class KitMaker {
  private mats = new Map<string, THREE.MeshStandardMaterial>();
  constructor(private kits: Kits, private onMat: (m: THREE.MeshStandardMaterial) => void) {}
  has(name: string) { return !!this.kits[name]; }
  make(name: string, size: Size, recolor: Record<string, string> = {}, emissive: Record<string, [string, number]> = {}) {
    const src = this.kits[name];
    const out = new THREE.Group();
    if (!src) return out;
    const o = src.clone(true);
    o.traverse((c) => {
      const m = c as THREE.Mesh;
      if (!m.isMesh) return;
      const conv = (sm: THREE.Material) => {
        const s = sm as THREE.MeshStandardMaterial;
        const col = recolor[s.name] ?? DOGAL[s.name], em = emissive[s.name] ?? (/^color(Red|Yellow|Purple)$/.test(s.name) ? ([col, 0.35] as [string, number]) : undefined);
        const key = `${s.uuid}|${col ?? ""}|${em ? em.join(",") : ""}`;
        let l = this.mats.get(key);
        if (!l) {
          l = new THREE.MeshStandardMaterial({ color: col ? new THREE.Color(col) : s.color.clone(), map: s.map ?? null, side: THREE.FrontSide, roughness: 0.78, metalness: 0 });
          if (em) { l.emissive.set(em[0]); l.emissiveIntensity = em[1]; }
          this.onMat(l);
          this.mats.set(key, l);
        }
        return l;
      };
      m.material = Array.isArray(m.material) ? m.material.map(conv) : conv(m.material);
      m.castShadow = true; m.receiveShadow = true;
    });
    const box = new THREE.Box3().setFromObject(o), sz = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
    const k = size.h ? size.h / sz.y : size.w ? size.w / sz.x : size.d ? size.d / sz.z : 1;
    o.position.set(-c.x, -box.min.y, -c.z);
    const inner = new THREE.Group(); inner.add(o); inner.scale.setScalar(k);
    out.add(inner);
    out.userData.size = sz.clone().multiplyScalar(k);
    return out;
  }
}
