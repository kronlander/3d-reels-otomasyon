// Shared canvas helpers for the world: seeded rng, cached `paint` canvases (pure drawings, one per key; every
// World wraps them in its OWN THREE.CanvasTexture), the font names, colour helpers. The signs themselves are in
// tex_vg.ts, neon lettering in tex2.ts.
import * as THREE from "three";

export const rng = (seed: number) => {
  let s = (Math.abs(Math.floor(seed)) * 9301 + 49297) % 233280 || 1;
  return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
};
const hashKey = (k: string) => { let h = 7; for (let i = 0; i < k.length; i++) h = (h * 31 + k.charCodeAt(i)) % 1000003; return h; };
type G = CanvasRenderingContext2D;
const canvases = new Map<string, HTMLCanvasElement>();
export const paint = (key: string, w: number, h: number, draw: (g: G, r: () => number, w: number, h: number) => void) => {
  let cv = canvases.get(key);
  if (!cv) {
    cv = document.createElement("canvas");
    cv.width = w; cv.height = h;
    draw(cv.getContext("2d")!, rng(hashKey(key)), w, h);
    canvases.set(key, cv);
  }
  return cv;
};
export const FONT = { sans: "Montserrat", hand: "DvHand" };

const c3 = new THREE.Color();
export const shadeHex = (hex: string, k: number) => "#" + c3.set(hex).multiplyScalar(k).getHexString();
export const mixHex = (a: string, b: string, t: number) => "#" + c3.set(a).lerp(new THREE.Color(b), t).getHexString();
