// copy of the cast engine (+ bob / curly hair, hoodie, tie, beret, back view, new hand props).
// Our own flat 2D cartoon cast (riflemen, officer, townsfolk, kid, parent) + 2D effects, drawn on a canvas.
// Construction v2 (characters.md, our own cast): superellipse heads (pointed crown 1.75 / full jaw 2.3, chin taper,
// seeded side bulge + tilt), bean torsos, single-stroke limbs with ink-dot hands, a thick-thin plum outline weighted
// away from the light, soft painted crescents, deadpan lidded eyes, no blush, no catchlights.
// Design space 600 x 1000 units (soles at y = 975); the canvas transform scales it.
export const INK = "#241726";
export const SKIN = "#ffe2c2";
const WHITE = "#ffffff";
const MOUTH = "#5a1e28";
const TONGUE = "#e86e78";
type C3 = [number, number, number];
const SH_SKIN: C3 = [0.96, 0.86, 0.84]; // measured shadow/lit ratio on skin heads
const SH_CLOTH: C3 = [0.64, 0.66, 0.74]; // torsos: lit side -> far side ~0.65
const SH_FELT: C3 = [0.62, 0.62, 0.7];

export type Build = "adult" | "stout" | "kid";
export type Outfit = {
  jacket: string; pants: string; boots: string; hat?: string | null; belt?: string | null; buttons?: string; rifle?: boolean;
  sash?: string; sword?: boolean; moustache?: string; skin?: string; head?: number; cap?: string; hair?: string; dress?: string;
  build?: Build;
  /** t-shirt (no buttons, crew neck), big round glasses, bow tie, vest over the shirt, pajama stripes,
   *  blindfold over the eyes, long hair (hat "hair"), beard */
  tee?: boolean; glasses?: boolean; bow?: string; vest?: string; stripes?: string; blindfold?: string; long?: boolean; beard?: string;
  /** a burger box on the lap (drawn behind the hands) */
  lap?: "burger";
  /** barista apron colour (bib apron with the cafe badge) */
  apron?: string;
  /** chin-length bob (hat "hair"), curly hair, hoodie (hood colour), tie, sleeve guards, a lanyard badge,
   *  a beret on top of the hair, a braid over the shoulder */
  bob?: boolean; curly?: boolean; hood?: string; tie?: string; cuffs?: string; lanyard?: string; beret?: string; braid?: boolean;
  /** straight fringe over the forehead, headphones round the neck (colour), a bandana tied over the hair
   *  (colour) + a top bun, an open jacket over an inner layer (inner colour), apron badge words + colour */
  fringe?: boolean; headphones?: string; bandana?: string; bun?: boolean; inner?: string; apronText?: [string, string]; apronInk?: string;
  /** long wavy hair, big sunglasses (frame colour; FrontOpts.shadesK puts them on the head .. on the eyes), a
   *  small crossbody bag, a canvas tote on the shoulder, coloured hair clips, eyelashes, nail colour (shown on the
   *  "nails" prop), the word on the "mug" prop */
  wavy?: boolean; shades?: string; bag?: string; tote?: string; clips?: string[]; lashes?: boolean; nails?: string; mugText?: string;
  /** a huge waist-length mane (with `long` + `wavy`), white letters on a sweatshirt chest */
  mane?: boolean; chest?: string;
  /** a long white fur coat (colour) with tufted edges, a big fur collar and wide fluffy
   *  sleeves; wide-leg trousers; tousled spikes on top of short hair */
  fur?: string; wide?: boolean; messy?: boolean;
  /** a fortune-teller's wrapped turban (colour) with a jewel + a feather, over the hair */
  turban?: string;
  /** a long ponytail tied high at the back, hanging behind one shoulder (Ayça) */
  pony?: boolean;
  /** a striped knitted scarf round the neck [base, stripe] with a hanging end; the tote painted with blue
   *  azulejo tiles */
  scarf?: [string, string]; azulejo?: boolean;
  /** a military buzz cut (hat "hair": a thin stubble cap hugging the scalp, no fringe), the tote drawn as a
   *  camouflage duffel (olive / khaki / brown blotches) */
  buzz?: boolean; camo?: boolean;
  /** a backpack (colour); big over-ear headphones worn ON the head (band over the crown, cups
   *  over the ears; colour) */
  backpack?: string; cans?: string;
  /** a chunky chain necklace (colour), chunky white sneakers, cargo pockets on wide pants */
  chain?: string; chunky?: boolean; cargo?: boolean;
  /** a short bar apron tied at the waist (colour), a pencil behind the ear, a bar towel over the left
   *  shoulder (colour), coloured wristbands on both wrists, a leather jacket (glossy highlights + zip; use with `inner`),
   *  hair curlers (colour) round the crown (the neighbour), a dressing gown (colour; belt + lapels over `dress`) */
  /** a wild mop of spiky hair (with hat "hair"), the headphone cable hanging from the right cup to the pocket
   *  (colour), curved horns (colour; the devil), an arrow tail (colour) */
  mop?: boolean; cable?: string; horns?: string; tail?: string;
  waist?: string; stache?: string; shortBeard?: boolean; pencil?: boolean; rag?: string; bands?: string[]; leather?: boolean; curlers?: string; gown?: string;
};
type P2 = [number, number];

const rad = (d: number) => (d * Math.PI) / 180;
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));
export const mul = (c: string, m: C3) => {
  const n = parseInt(c.slice(1), 16);
  const ch = (v: number, k: number) => Math.min(255, Math.round(v * k)).toString(16).padStart(2, "0");
  return `#${ch((n >> 16) & 255, m[0])}${ch((n >> 8) & 255, m[1])}${ch(n & 255, m[2])}`;
};
export const shade = (c: string, k: number) => mul(c, [k, k, k]);
export const mix = (a: string, b: string, t: number) => {
  const A = parseInt(a.slice(1), 16), B = parseInt(b.slice(1), 16);
  const ch = (s: number) => Math.round(((A >> s) & 255) * (1 - t) + ((B >> s) & 255) * t).toString(16).padStart(2, "0");
  return `#${ch(16)}${ch(8)}${ch(0)}`;
};
/** deterministic per-character random in [0, 1) */
const rnd = (seed: number, k: number) => { const x = Math.sin(seed * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const rotPts = (pts: P2[], a: number, cx: number, cy: number): P2[] =>
  pts.map(([x, y]) => [cx + (x - cx) * Math.cos(a) - (y - cy) * Math.sin(a), cy + (x - cx) * Math.sin(a) + (y - cy) * Math.cos(a)]);
const rotAbout = (q: P2, a: number, c: P2): P2 => rotPts([q], a, c[0], c[1])[0];
const lerp2 = (a: P2, b: P2, t: number): P2 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
/** smooth curve from a through (near) k to b, as a polyline */
const curve = (a: P2, k: P2, b: P2, n = 10): P2[] => {
  const c: P2 = [2 * k[0] - (a[0] + b[0]) / 2, 2 * k[1] - (a[1] + b[1]) / 2], out: P2[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, s = 1 - t;
    out.push([s * s * a[0] + 2 * s * t * c[0] + t * t * b[0], s * s * a[1] + 2 * s * t * c[1] + t * t * b[1]]);
  }
  return out;
};

export const RIFLEMAN: Outfit = { jacket: "#357650", pants: "#3d4440", boots: INK, hat: "shako", belt: "#f1efe6", buttons: "#d9dde0", rifle: true };
export const OFFICER: Outfit = { ...RIFLEMAN, hat: "shako_tall", buttons: "#e8c45a", sash: "#c0353a", sword: true, moustache: "#4a3020", rifle: false, belt: null, build: "stout" };
export const KID: Outfit = { jacket: "#f08a2c", pants: "#3b5b9a", boots: "#f4f1ea", hat: "cap", cap: "#e2453c", build: "kid" };
export const PARENT: Outfit = { jacket: "#7b5ac9", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#5a3b2a" };
export const SKINS = [SKIN, "#f5c9a0", "#ecd0b6", "#c99067"];

export const soldier = (v = 0, extra: Partial<Outfit> = {}): Outfit => {
  const o: Outfit = { ...RIFLEMAN, skin: SKINS[v % 4] };
  if (v % 4 === 1) o.moustache = "#4a3426";
  if (v % 4 === 3) o.moustache = "#2a201a";
  return { ...o, ...extra };
};

export const townsfolk = (v = 0): Outfit => {
  const coats = ["#3f6fb5", "#8c3b4a", "#5d7a3a", "#b5653f", "#2f5f6a", "#7b5ac9"];
  const o: Outfit = { jacket: coats[v % 6], pants: "#3b3f52", boots: "#4a3426", skin: SKINS[v % 4] };
  return v % 2 ? { ...o, hat: "bonnet", dress: ["#d9a441", "#c25a7a", "#5a8fc2"][v % 3] } : { ...o, hat: "tophat" };
};

export class Pen {
  g: CanvasRenderingContext2D;
  ol = 12;
  /** global outline weight multiplier (shape outlines, ink rings, limb rims); features keep their width */
  inkK = 1;
  /** [angle, cx, cy] rotation about (cx, cy), optional post-translation [.., dx, dy] */
  rot: number[] | null = null;
  constructor(g: CanvasRenderingContext2D) { this.g = g; }
  P(x: number, y: number): P2 {
    if (!this.rot) return [x, y];
    const r = this.rot, a = r[0], cx = r[1], cy = r[2], dx = r.length > 3 ? r[3] : 0, dy = r.length > 4 ? r[4] : 0, c = Math.cos(a), s = Math.sin(a);
    return [cx + (x - cx) * c - (y - cy) * s + dx, cy + (x - cx) * s + (y - cy) * c + dy];
  }
  path(pts: P2[], close: boolean) {
    const g = this.g;
    g.beginPath();
    pts.forEach((p, i) => { const [x, y] = this.P(p[0], p[1]); if (i) g.lineTo(x, y); else g.moveTo(x, y); });
    if (close) g.closePath();
  }
  /** filled shape with an ink outline; fill=null draws the outline only */
  poly(pts: P2[], fill: string | null, ol?: number) {
    const g = this.g, w = ol ?? this.ol;
    this.path(pts, true);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (w) { g.lineWidth = w * this.inkK; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke(); }
  }
  ell(cx: number, cy: number, rx: number, ry: number, fill: string | null, ol?: number, a0 = 0, a1 = 360, rot = 0) {
    this.poly(ellPts(cx, cy, rx, ry, a0, a1, rot), fill, ol);
  }
  /** thick round-capped limb with an ink rim (effects, rope) */
  line(pts: P2[], fill: string, w: number, ink = true) {
    const g = this.g;
    g.lineCap = "round"; g.lineJoin = "round";
    if (ink) { this.path(pts, false); g.strokeStyle = INK; g.lineWidth = w + 2 * this.ol * 0.9 * this.inkK; g.stroke(); }
    this.path(pts, false); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
  }
  stroke(pts: P2[], w: number, fill = INK) {
    const g = this.g;
    g.lineCap = "round"; g.lineJoin = "round";
    this.path(pts, false); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
  }
  arc(cx: number, cy: number, rx: number, ry: number, a0: number, a1: number, w: number, fill = INK) {
    const pts: P2[] = [];
    for (let i = 0; i <= 24; i++) pts.push([cx + rx * Math.cos(rad(a0 + ((a1 - a0) * i) / 24)), cy + ry * Math.sin(rad(a0 + ((a1 - a0) * i) / 24))]);
    this.stroke(pts, w, fill);
  }
  dot(cx: number, cy: number, r: number, fill = INK) {
    const [x, y] = this.P(cx, cy);
    this.g.beginPath(); this.g.arc(x, y, r, 0, Math.PI * 2); this.g.fillStyle = fill; this.g.fill();
  }
  /** draw with a closed shape as clip */
  clip(pts: P2[], fn: () => void) { const g = this.g; g.save(); this.path(pts, true); g.clip(); fn(); g.restore(); }
  /** flat fill + soft crescent on the side away from the light (light = canvas angle the light comes FROM).
   *  Radial ramp centred `shift` R toward the light: flat out to ~0.6 R on the far side, full shadow by ~0.8 R. */
  shadedFill(pts: P2[], base: string, shadow: string, light: number, R: number, shift = 0.45, r0 = 1.05, r1 = 1.25) {
    const g = this.g, n = pts.length;
    let cx = 0, cy = 0;
    for (const [x, y] of pts) { cx += x / n; cy += y / n; }
    const [gx, gy] = this.P(cx + Math.cos(light) * shift * R, cy + Math.sin(light) * shift * R);
    const gr = g.createRadialGradient(gx, gy, 0, gx, gy, r1 * R);
    gr.addColorStop(0, base); gr.addColorStop(r0 / r1, base); gr.addColorStop(1, shadow);
    this.path(pts, true); g.fillStyle = gr; g.fill();
  }
  /** broad gradient across a shape along the light: lit edge = base, far edge = shadow (torsos, coats) */
  gradFill(pts: P2[], base: string, shadow: string, light: number, flat = 0.22) {
    const g = this.g, dx = Math.cos(light), dy = Math.sin(light), n = pts.length;
    let cx = 0, cy = 0, lo = Infinity, hi = -Infinity;
    for (const [x, y] of pts) { cx += x / n; cy += y / n; const d = x * dx + y * dy; lo = Math.min(lo, d); hi = Math.max(hi, d); }
    const dc = cx * dx + cy * dy;
    const [ax, ay] = this.P(cx + dx * (hi - dc), cy + dy * (hi - dc)), [bx, by] = this.P(cx + dx * (lo - dc), cy + dy * (lo - dc));
    const gr = g.createLinearGradient(ax, ay, bx, by);
    gr.addColorStop(0, base); gr.addColorStop(flat, base); gr.addColorStop(1, shadow);
    this.path(pts, true); g.fillStyle = gr; g.fill();
  }
  /** thick-thin ink ring: w(θ) = w0 (1 + k cos(θ − thick)), θ from the contour centroid (canvas angles) */
  inkRing(pts: P2[], w0: number, thick: number, k = 0.45, col = INK) {
    w0 *= this.inkK;
    const n = pts.length;
    let cx = 0, cy = 0;
    for (const [x, y] of pts) { cx += x / n; cy += y / n; }
    const out: P2[] = [], inn: P2[] = [];
    pts.forEach((q, i) => {
      const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
      let nx = b[1] - a[1], ny = a[0] - b[0]; // outward normal for clockwise-on-screen contours
      const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
      const h = 0.5 * w0 * (1 + k * Math.cos(Math.atan2(q[1] - cy, q[0] - cx) - thick));
      out.push([q[0] + nx * h, q[1] + ny * h]); inn.push([q[0] - nx * h, q[1] - ny * h]);
    });
    const g = this.g;
    const trace = (r: P2[]) => { r.forEach(([x0, y0], i) => { const [x, y] = this.P(x0, y0); if (i) g.lineTo(x, y); else g.moveTo(x, y); }); g.closePath(); };
    g.beginPath(); trace(out); trace(inn.reverse());
    g.fillStyle = col; g.fill("evenodd");
  }
  /** flat strap with a thin ink rim (cross belts, sash, rifle, handles) */
  band(pts: P2[], fill: string, w: number, rim: number, cap: CanvasLineCap = "butt") {
    const g = this.g; g.lineCap = cap; g.lineJoin = "round";
    this.path(pts, false); g.strokeStyle = INK; g.lineWidth = w + 2 * rim * this.inkK; g.stroke();
    this.path(pts, false); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
    g.lineCap = "round";
  }
}

const ellPts = (cx: number, cy: number, rx: number, ry: number, a0 = 0, a1 = 360, rot = 0, n = 48): P2[] => {
  const r = rad(rot), pts: P2[] = [];
  for (let i = 0; i <= n; i++) {
    const a = rad(a0 + ((a1 - a0) * i) / n), x = rx * Math.cos(a), y = ry * Math.sin(a);
    pts.push([cx + x * Math.cos(r) - y * Math.sin(r), cy + x * Math.sin(r) + y * Math.cos(r)]);
  }
  return pts;
};

const rrect = (x0: number, y0: number, x1: number, y1: number, r: number, n = 8): P2[] => {
  const pts: P2[] = [];
  for (const [cx, cy, a] of [[x1 - r, y0 + r, -90], [x1 - r, y1 - r, 0], [x0 + r, y1 - r, 90], [x0 + r, y0 + r, 180]])
    for (let i = 0; i <= n; i++) pts.push([cx + r * Math.cos(rad(a + (90 * i) / n)), cy + r * Math.sin(rad(a + (90 * i) / n))]);
  return pts;
};

/** tapered stroke, thick end at a: brows, moustache halves */
const taper = (p: Pen, a: P2, b: P2, wa: number, wb: number, col = INK) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l;
  p.poly([[a[0] + nx * wa / 2, a[1] + ny * wa / 2], [b[0] + nx * wb / 2, b[1] + ny * wb / 2],
    [b[0] - nx * wb / 2, b[1] - ny * wb / 2], [a[0] - nx * wa / 2, a[1] - ny * wa / 2]], col, 0);
  p.dot(a[0], a[1], wa / 2, col); p.dot(b[0], b[1], wb / 2, col);
};

// ---------------- contours ----------------
export type Blob = { a: number; b: number; nTop: number; nBot: number; egg: number; asym: number; rot: number; noise: number; seed: number };

/** superellipse "bean": separate crown / jaw exponents, egg taper (neg = narrower chin), one-side bulge, soft noise.
 *  Points run right -> down -> left -> up (clockwise on screen). */
export const blobPts = (cx: number, cy: number, B: Blob, n = 72): P2[] => {
  const ph = [rnd(B.seed, 11), rnd(B.seed, 12), rnd(B.seed, 13)].map((v) => v * Math.PI * 2);
  const pts: P2[] = [];
  for (let i = 0; i < n; i++) {
    const t = (i / n) * Math.PI * 2, c = Math.cos(t), s = Math.sin(t), e = 2 / (s < 0 ? B.nTop : B.nBot);
    let X = Math.sign(c) * Math.abs(c) ** e;
    const Y = Math.sign(s) * Math.abs(s) ** e;
    X *= (1 + B.egg * Y) * (1 + B.asym * Math.sign(X));
    const r = 1 + B.noise * (Math.cos(2 * t + ph[0]) + 0.7 * Math.cos(3 * t + ph[1]) + 0.5 * Math.cos(4 * t + ph[2]));
    const x = B.a * X * r, y = B.b * Y * r;
    pts.push([cx + x * Math.cos(B.rot) - y * Math.sin(B.rot), cy + x * Math.sin(B.rot) + y * Math.cos(B.rot)]);
  }
  return pts;
};

/** measured head: H/W 0.94, slightly pointed crown (1.75), fuller jaw (2.3), chin taper -0.12, 8 % bulge to the facing side */
export const headBlob = (seed: number, a = 118, facing = 0): Blob => ({
  a, b: a * (0.94 + 0.08 * (rnd(seed, 1) - 0.5)),
  nTop: 1.75 + 0.3 * (rnd(seed, 2) - 0.5), nBot: 2.3 + 0.3 * (rnd(seed, 3) - 0.5),
  egg: -0.12 + 0.06 * (rnd(seed, 4) - 0.5),
  asym: (0.06 + 0.04 * rnd(seed, 5)) * (facing || (rnd(seed, 6) < 0.5 ? -1 : 1)),
  rot: rad(8 * (rnd(seed, 7) - 0.5)), noise: 0.008, seed,
});

/** thickest outline direction: away from the light, pulled toward the ground (64 deg measured for upper-left light) */
export const thickAngle = (light: number) => Math.atan2(-Math.sin(light) + 0.8, -Math.cos(light));
const DEF_LIGHT = rad(-120);

// ---------------- faces ----------------
export type Expr = "neutral" | "stern" | "grin" | "laugh" | "whistle" | "nervous" | "shock" | "relief" | "relief_open" | "dazed"
  | "pained" | "smile" | "smile_closed" | "lick" | "talk" | "smug" | "grumpy" | "yawn" | "wink" | "diva" | "sad" | "cry"
  // eye roll (pupils up), awe (big sparkling eyes, mouth open), snob (half-shut eyes, raised brows, smirk)
  | "eyeroll" | "awe" | "snob";
type EyeK = "dot" | "small" | "lid" | "slit" | "happy" | "dash" | "squeeze" | "shock" | "shockHalf" | "spiral" | "roll" | "star";
type MouthK = "dash" | "frown" | "smirk" | "smile" | "smileWide" | "grin" | "laugh" | "o" | "O" | "wave" | "teeth" | "lick" | "talk" | "wail";
/** eyes [back, front], brows [inner, outer] offsets in u (+ = down), mouth kind */
const FACE: Record<Expr, { eye: [EyeK, EyeK]; brow: [number, number]; mouth: MouthK }> = {
  neutral: { eye: ["lid", "lid"], brow: [0, -1], mouth: "dash" },
  stern: { eye: ["lid", "lid"], brow: [3, -2], mouth: "frown" },
  grin: { eye: ["happy", "happy"], brow: [-3, -3], mouth: "grin" },
  laugh: { eye: ["squeeze", "squeeze"], brow: [-4, -4], mouth: "laugh" },
  whistle: { eye: ["dash", "dash"], brow: [-2, -4], mouth: "o" },
  nervous: { eye: ["small", "small"], brow: [-3, 2], mouth: "wave" },
  shock: { eye: ["shock", "shock"], brow: [-7, -6], mouth: "O" },
  relief: { eye: ["happy", "happy"], brow: [-2, 1], mouth: "smileWide" },
  relief_open: { eye: ["happy", "happy"], brow: [-2, 1], mouth: "grin" },
  dazed: { eye: ["spiral", "spiral"], brow: [-3, 2], mouth: "wave" },
  pained: { eye: ["squeeze", "lid"], brow: [-3, 2], mouth: "teeth" },
  smile: { eye: ["dot", "dot"], brow: [0, -1], mouth: "smirk" },
  smile_closed: { eye: ["happy", "happy"], brow: [0, -1], mouth: "smile" },
  lick: { eye: ["dot", "dot"], brow: [0, -1], mouth: "lick" },
  talk: { eye: ["dot", "dot"], brow: [-1, -2], mouth: "talk" },
  smug: { eye: ["lid", "lid"], brow: [2, -3], mouth: "smirk" },
  grumpy: { eye: ["lid", "lid"], brow: [6, -1], mouth: "frown" },
  yawn: { eye: ["squeeze", "squeeze"], brow: [-2, 3], mouth: "O" },
  wink: { eye: ["dot", "happy"], brow: [-2, -3], mouth: "smirk" },
  diva: { eye: ["lid", "lid"], brow: [-3, -5], mouth: "smile" },
  sad: { eye: ["small", "small"], brow: [-4, 4], mouth: "frown" },
  cry: { eye: ["squeeze", "squeeze"], brow: [-6, 5], mouth: "wail" },
  eyeroll: { eye: ["roll", "roll"], brow: [-3, 0], mouth: "dash" },
  awe: { eye: ["star", "star"], brow: [-7, -6], mouth: "O" },
  snob: { eye: ["slit", "slit"], brow: [-4, -7], mouth: "smirk" },
};
const halfLid = (k: EyeK): EyeK => (k === "dot" || k === "small" ? "lid" : k === "lid" ? "slit" : k === "shock" || k === "star" ? "shockHalf" : k);
const eyeKind = (k: EyeK, lid: number): EyeK =>
  lid >= 1 && k !== "happy" && k !== "squeeze" && k !== "spiral" ? "dash" : lid > 0 ? halfLid(k) : k;
const lidOf = (b: boolean | number | undefined) => (b === true ? 1 : Number(b) || 0);

const eye = (p: Pen, kind: EyeK, x: number, ey: number, u: number, side: number, look: number, skin: string) => {
  const lx = x + look * 3 * u, lw = 3.8 * u;
  switch (kind) {
    case "dot": p.ell(lx, ey, 3.8 * u, 5.5 * u, INK, 0); break;
    case "small": p.ell(lx, ey, 3 * u, 4.4 * u, INK, 0); break;
    case "lid": p.ell(lx, ey - u, 7 * u, 6 * u, INK, 0, 0, 180); p.stroke([[x - 9 * u, ey - u], [x + 9 * u, ey - u]], lw); break;
    case "slit": p.ell(lx, ey, 7 * u, 2.6 * u, INK, 0, 0, 180); p.stroke([[x - 9 * u, ey], [x + 9 * u, ey]], lw); break;
    case "happy": p.arc(x, ey + 3 * u, 8 * u, 6 * u, 200, 340, lw); break;
    case "dash": p.stroke([[x - 8.5 * u, ey], [x + 8.5 * u, ey]], lw); break;
    case "roll": // white eye, pupil pushed up under the top rim
      p.ell(x, ey, 8.5 * u, 7.5 * u, WHITE, 2.6 * u); p.dot(x + look * 1.5 * u, ey - 3.6 * u, 3.4 * u); break;
    case "star": // big wide eye, big pupil, two sparkling highlights
      p.ell(x, ey, 11 * u, 12 * u, WHITE, 2.6 * u); p.dot(lx - side * u, ey + 1.5 * u, 7.2 * u);
      p.dot(lx - side * u - 2.8 * u, ey - 1.6 * u, 2.6 * u, WHITE); p.dot(lx - side * u + 2.6 * u, ey + 4.2 * u, 1.3 * u, WHITE); break;
    case "squeeze": p.stroke([[x + 6 * u * side, ey - 5 * u], [x - 6 * u * side, ey], [x + 6 * u * side, ey + 5 * u]], lw); break;
    case "shock": case "shockHalf":
      p.ell(x, ey, 11 * u, 11 * u, WHITE, 2.6 * u); p.dot(lx - side * 1.5 * u, ey + 1.5 * u, 3 * u);
      if (kind === "shockHalf") { p.ell(x, ey, 11 * u, 11 * u, skin, 0, 180, 360); p.stroke([[x - 11 * u, ey], [x + 11 * u, ey]], 2.6 * u); }
      break;
    default: {
      const s: P2[] = [];
      for (let t = 1; t < 15; t++) s.push([x + Math.cos(t * 0.9) * t * 0.55 * u, ey + Math.sin(t * 0.9) * t * 0.55 * u]);
      p.stroke(s, 2.4 * u);
    }
  }
};

/** open "D" mouth with a white teeth band (+ tongue) */
const dmouth = (p: Pen, mx: number, y: number, rx: number, ry: number, u: number, tongue = false) => {
  p.ell(mx, y, rx, ry, MOUTH, 0, 0, 180);
  p.clip([[mx - rx, y], [mx + rx, y], [mx + rx, y + 3 * u], [mx - rx, y + 3 * u]], () => p.ell(mx, y, rx, ry, WHITE, 0, 0, 180));
  if (tongue) p.ell(mx + 2 * u, y + 0.62 * ry, 0.4 * rx, 0.28 * ry, TONGUE, 0);
  p.ell(mx, y, rx, ry, null, 3 * u, 0, 180);
};

const mouth = (p: Pen, kind: MouthK, mx: number, my: number, u: number, k = 1) => {
  const mw = 4 * u;
  switch (kind) {
    case "dash": p.stroke([[mx - 5.5 * u * k, my], [mx + 5.5 * u * k, my - 0.8 * u]], mw); break;
    case "frown": p.arc(mx, my + 3 * u, 6.5 * u * k, 3.5 * u, 200, 340, mw); break;
    case "smirk": p.arc(mx + u, my - 3 * u, 7 * u * k, 4 * u, 10, 150, mw); break;
    case "smile": p.arc(mx, my - 3 * u, 8 * u * k, 4.5 * u, 20, 160, mw); break;
    case "smileWide": p.arc(mx, my - 4 * u, 11 * u * k, 6 * u, 15, 165, mw); break;
    case "grin": dmouth(p, mx, my - u, 12 * u * k, 8 * u, u); break;
    case "laugh": dmouth(p, mx, my, 16 * u * k, 11 * u, u, true); break;
    case "o": p.ell(mx + 4 * u, my, 3.5 * u, 4 * u, MOUTH, 2.8 * u); break;
    case "O": p.ell(mx, my + 2 * u, 9 * u * k, 11 * u, MOUTH, 3.2 * u); break;
    case "wave": { const s: P2[] = []; for (let i = 0; i <= 12; i++) s.push([mx - 9 * u * k + i * 1.5 * u * k, my + 1.5 * u * Math.sin(i * 1.3)]); p.stroke(s, 3 * u); break; }
    case "teeth":
      p.poly([[mx - 12 * u * k, my - 4 * u], [mx + 12 * u * k, my - 4 * u], [mx + 11 * u * k, my + 4 * u], [mx - 11 * u * k, my + 4 * u]], WHITE, 3 * u);
      for (const j of [-1, 0, 1]) p.stroke([[mx + j * 6 * u * k, my - 4 * u], [mx + j * 6 * u * k, my + 4 * u]], 1.5 * u);
      break;
    case "lick": p.arc(mx, my - 3 * u, 8 * u * k, 4.5 * u, 20, 160, mw); p.ell(mx + 6 * u * k, my + 3 * u, 3.6 * u, 4.6 * u, TONGUE, 2.4 * u); break;
    case "talk": p.ell(mx, my, 7 * u * k, 6 * u, MOUTH, 3 * u); break;
    case "wail": { // the crying wail - wide open, teeth band on top, tongue below, corners pulled down
      p.ell(mx, my + 3 * u, 15 * u * k, 11 * u, MOUTH, 0);
      p.clip(ellPts(mx, my + 3 * u, 15 * u * k, 11 * u), () => { p.ell(mx, my - 7 * u, 16 * u * k, 5 * u, WHITE, 0); p.ell(mx + 2 * u, my + 11 * u, 8 * u * k, 5 * u, TONGUE, 0); });
      p.ell(mx, my + 3 * u, 15 * u * k, 11 * u, null, 3 * u);
      break;
    }
  }
};

/** face v2 (front / 3-4). u = 1 % of the head path width W. Eyes 26u apart on the centre line, brows 20u up, mouth 20u
 *  down, everything slid toward the facing side. No blush, no catchlights. */
const faceFront = (p: Pen, cx: number, cy: number, W: number, expr: Expr, facing: number, look: number, lid: number, brim: boolean,
  skin: string, moustache?: string, stout = false, talk = false, X: { browK?: number; talkK?: number; tears?: number; tearPh?: number } = {}) => {
  const u = W / 100, F = FACE[expr], fx = cx + 7 * u * facing;
  const ex = (F.eye[0] === "shock" ? 12 : 13) * u, ey = cy;
  for (const side of [-1, 1]) {
    const x = fx + side * ex;
    const kind = eyeKind(F.eye[(facing ? side === facing : side > 0) ? 1 : 0], lid);
    eye(p, kind, x, ey, u, side, look, skin);
    const [dI, dO] = F.brow, by = ey - (brim ? 17 : 20) * u - (X.browK ?? 0) * u;
    if (kind === "shock" || kind === "shockHalf" || kind === "star") p.arc(x, by - 6 * u, 9 * u, 3 * u, 200, 340, 4 * u);
    else taper(p, [x - side * 8.5 * u, by + dI * u], [x + side * 8.5 * u, by + dO * u], 5 * u, 2.5 * u);
  }
  const mx = cx + 8 * u * facing, my = cy + 20 * u;
  const tk = X.talkK ?? 0;
  if (tk > 0.03) { // lip flaps: openness per syllable; wide vowels widen, the tongue shows when wide open
    const ry = (1.6 + 8.4 * tk) * u, rx = (6.5 + 2.5 * tk) * u;
    p.ell(mx, my + 0.3 * ry, rx, ry, MOUTH, 0);
    if (tk > 0.45) p.clip(ellPts(mx, my + 0.3 * ry, rx, ry), () => { p.ell(mx + u, my + 1.1 * ry, rx * 0.6, ry * 0.45, TONGUE, 0); p.ell(mx, my - 0.75 * ry, rx * 1.1, ry * 0.35, WHITE, 0); });
    p.ell(mx, my + 0.3 * ry, rx, ry, null, 3 * u);
  } else mouth(p, talk ? "talk" : F.mouth, mx, my, u);
  const tr = X.tears ?? 0;
  if (tr > 0.02) for (const side of [-1, 1]) { // tear streams pouring from the squeezed eyes down the cheeks
    const x0 = fx + side * ex, len = (18 + 48 * tr) * u, ph = X.tearPh ?? 0, pts: P2[] = [];
    for (let i = 0; i <= 10; i++) { const t = i / 10; pts.push([x0 + side * (2 + 5 * t) * u + Math.sin(t * 7 + ph * 0.6 + side) * 1.6 * u, cy + 5 * u + len * t]); }
    p.stroke(pts, 8 * u * p.inkK + 3 * u, INK); p.stroke(pts, 6.5 * u, "#8fd0ff"); p.stroke(pts.slice(1, 6), 1.8 * u, "#e8f8ff");
    for (let k = 0; k < 2; k++) { const t = ((ph * 0.09 + k * 0.5) % 1), q = pts[Math.min(10, Math.floor(t * 10))]; p.ell(q[0], q[1] + 3 * u, 4.2 * u, 5.2 * u, "#bfe6ff", 1.4 * u); }
  }
  if (moustache) for (const s of [-1, 1])
    taper(p, [mx + s * 1.5 * u, cy + 12.5 * u], [mx + s * (stout ? 19 : 15) * u, cy + (stout ? 10.5 : 15) * u], stout ? 5.5 * u : 4.5 * u, 1.6 * u, moustache);
  if (expr === "nervous") p.ell(cx + 40 * u * (facing || 1), cy - 22 * u, 3 * u, 5 * u, "#9fd4ff", 2 * u);
};
/** extras on a front face: big round glasses, beard, blindfold band (drawn over the eyes) */
const faceExtras = (p: Pen, o: Outfit, cx: number, cy: number, W: number, facing: number, expr: Expr = "neutral", shadesK = 0, lid = 0) => {
  const u = W / 100, fx = cx + 7 * u * facing, ex = 13 * u;
  const sk = clamp(shadesK, 0, 1);
  if (o.clips) o.clips.forEach((c, i) => { // little hair clips on the fringe line, one side
    const s = facing >= 0 ? -1 : 1, x = cx + s * (20 + i * 11) * u, y = cy - 30 * u + i * 3 * u;
    p.poly(rotPts(rrect(x - 7 * u, y - 2.6 * u, x + 7 * u, y + 2.6 * u, 2.4 * u), rad(-25 * s + i * 12 * s), x, y), c, 1.8 * u);
  });
  if (o.lashes && !(o.shades && sk > 0.6)) { // two flicks at the outer top of each open eye
    const F = FACE[expr], open = (k: EyeK) => k !== "squeeze" && k !== "dash" && k !== "spiral" && lid < 1;
    for (const side of [-1, 1]) {
      const k = F.eye[(facing ? side === facing : side > 0) ? 1 : 0];
      if (!open(k)) continue;
      const x = fx + side * (F.eye[0] === "shock" ? 12 : 13) * u, r = k === "shock" ? 11 : k === "happy" ? 8 : 6.5, y = cy - (k === "happy" ? 2 : r * 0.6) * u;
      p.stroke([[x + side * (r - 1) * u, y], [x + side * (r + 5) * u, y - 5 * u]], 2.4 * u);
      p.stroke([[x + side * (r - 3) * u, y - 2.5 * u], [x + side * (r + 1) * u, y - 8 * u]], 2.2 * u);
    }
  }
  if (o.shades) { // big sunglasses: pushed up on the hair (k 0) .. on the nose (k 1)
    const y = cy - 40 * u * (1 - sk) + 1.5 * u * sk, ry = (8 + 6 * sk) * u, rx = 16.5 * u;
    for (const side of [-1, 1]) {
      const x = fx + side * 15.5 * u;
      p.ell(x, y, rx, ry, "#2a1b33", 3.4 * u);
      p.stroke([[x - 9 * u, y + ry * 0.2], [x - 3 * u, y - ry * 0.55]], 2.2 * u, "rgba(255,255,255,0.55)");
      p.stroke([[x + side * rx, y - 2 * u], [x + side * (rx + 7 * u), y - 4 * u]], 3 * u, o.shades);
    }
    p.arc(fx, y - 1 * u, 4.5 * u, 3 * u, 200, 340, 3 * u, o.shades);
    for (const side of [-1, 1]) p.ell(fx + side * 15.5 * u, y, rx, ry, null, 3 * u, 0, 360);
  }
  if (o.stache) { // a thick, dark, droopy moustache under the nose, readable from afar
    const mx = cx + 6 * u * facing, my = cy + 14 * u;
    const pts: P2[] = [[mx, my - 6 * u], [mx + 14 * u, my - 7 * u], [mx + 26 * u, my - 2 * u], [mx + 30 * u, my + 9 * u], [mx + 22 * u, my + 6 * u], [mx + 10 * u, my + 3 * u], [mx, my + 4 * u],
      [mx - 10 * u, my + 3 * u], [mx - 22 * u, my + 6 * u], [mx - 30 * u, my + 9 * u], [mx - 26 * u, my - 2 * u], [mx - 14 * u, my - 7 * u]];
    p.poly(pts, o.stache, 2.6 * u);
  }
  if (o.beard && o.shortBeard) { // a short beard = a thin crescent along the jaw, the chin + mouth stay clear
    const bx = cx + 6 * u * facing, outer = ellPts(bx, cy + 14 * u, 36 * u, 30 * u, 0, 180), inner = ellPts(bx, cy + 16 * u, 30 * u, 19 * u, 0, 180).reverse();
    p.poly([...outer, ...inner], o.beard, 2.2 * u);
  } else if (o.beard) {
    const pts = ellPts(cx + 6 * u * facing, cy + 24 * u, 30 * u, 20 * u, 0, 180);
    p.poly(pts, o.beard, 3 * u);
    p.arc(cx + 8 * u * facing, cy + 24 * u, 7 * u, 3 * u, 200, 340, 3 * u, "#f3e6dc");
  }
  if (o.blindfold) {
    const y0 = cy - 9 * u, y1 = cy + 8 * u, x0 = cx - 51 * u, x1 = cx + 51 * u;
    p.poly([[x0, y0 + 2 * u], [x1, y0], [x1, y1], [x0, y1 + 2 * u]], o.blindfold, 3 * u);
    p.stroke([[x0 + 4 * u, y0 + 9 * u], [x1 - 4 * u, y0 + 7 * u]], 1.5 * u, shade(o.blindfold, 0.75));
    const s = facing || 1;
    p.poly([[cx - s * 50 * u, cy - 2 * u], [cx - s * 66 * u, cy + 12 * u], [cx - s * 60 * u, cy + 16 * u], [cx - s * 48 * u, cy + 5 * u]], o.blindfold, 2.5 * u);
  } else if (o.glasses) {
    for (const side of [-1, 1]) p.ell(fx + side * ex, cy, 15 * u, 15 * u, null, 3.6 * u);
    p.arc(fx, cy - 1 * u, ex - 15 * u + 2 * u, 3 * u, 200, 340, 3 * u);
    p.stroke([[fx - ex - 15 * u, cy - 2 * u], [fx - ex - 24 * u, cy - 5 * u]], 3 * u);
    p.stroke([[fx + ex + 15 * u, cy - 2 * u], [fx + ex + 24 * u, cy - 5 * u]], 3 * u);
  }
};

/** profile face (facing screen-right): one eye, brow, nose tick, mouth near the front edge; no skin bump nose, no ear */
const faceSide = (p: Pen, hx: number, hy: number, W: number, expr: Expr, lid: number, brim: boolean, skin: string, moustache?: string, stout = false) => {
  const u = W / 100, F = FACE[expr], ex = hx + 27 * u, ey = hy;
  const kind = eyeKind(F.eye[1], lid);
  eye(p, kind, ex, ey, u, 1, 0.6, skin);
  const by = ey - (brim ? 17 : 20) * u, [dI, dO] = F.brow;
  if (kind === "shock" || kind === "shockHalf") p.arc(ex, by - 6 * u, 9 * u, 3 * u, 200, 340, 4 * u);
  else taper(p, [ex + 8 * u, by + dI * u], [ex - 7 * u, by - u + dO * u], 5 * u, 2.5 * u);
  p.stroke([[hx + 44 * u, hy + 4 * u], [hx + 47.5 * u, hy + 9 * u], [hx + 43 * u, hy + 10 * u]], 3 * u);
  mouth(p, F.mouth, hx + 33 * u, hy + 21 * u, u, 0.62);
  if (moustache) taper(p, [hx + 41 * u, hy + 13.5 * u], [hx + 25 * u, hy + (stout ? 11.5 : 16) * u], stout ? 5.5 * u : 4.5 * u, 1.6 * u, moustache);
  if (expr === "nervous") p.ell(hx - 30 * u, hy - 24 * u, 3 * u, 5 * u, "#9fd4ff", 2 * u);
};
const sideExtras = (p: Pen, o: Outfit, hx: number, hy: number, W: number) => {
  const u = W / 100, ex = hx + 27 * u;
  if (o.blindfold) {
    p.poly([[hx - 52 * u, hy - 10 * u], [hx + 50 * u, hy - 9 * u], [hx + 50 * u, hy + 8 * u], [hx - 52 * u, hy + 9 * u]], o.blindfold, 3 * u);
    p.poly([[hx - 50 * u, hy - 2 * u], [hx - 72 * u, hy + 14 * u], [hx - 64 * u, hy + 20 * u], [hx - 46 * u, hy + 6 * u]], o.blindfold, 2.5 * u);
  } else if (o.glasses) {
    p.ell(ex, hy, 13 * u, 15 * u, null, 3.6 * u);
    p.stroke([[ex - 13 * u, hy - 2 * u], [hx - 18 * u, hy - 4 * u]], 3 * u);
  }
};

// ---------------- hats ----------------
const BONNET = "#e9cf8f", BONNET_BRIM = "#d6b46a";
/** parts of a hat that sit behind the head (bonnet) */
const hatBehind = (p: Pen, o: Outfit, H: Blob, cx: number, hc: number, light: number, thick: number, ow: number, side: boolean, swing = 0) => {
  if (o.pony && o.hair) { // high ponytail swinging out behind the right shoulder + a hair tie
    const u0 = H.a / 50, px = cx + (side ? -0.95 : 0.78) * H.a + swing * 10 * u0, py = hc + 0.55 * H.b;
    const pp = blobPts(px, py, { ...H, a: H.a * 0.34, b: H.b * 1.15, asym: 0.1, egg: 0.25, nTop: 2.4, nBot: 2.0, seed: H.seed + 17 });
    p.shadedFill(pp, o.hair, mul(o.hair, SH_FELT), light, H.a * 0.4);
    p.inkRing(pp, ow * 0.8, thick);
    const tie = blobPts(px - (side ? -0.1 : 0.12) * H.a, hc - 0.45 * H.b, { ...H, a: H.a * 0.13, b: H.b * 0.12, asym: 0, egg: 0, seed: H.seed + 19 });
    p.shadedFill(tie, "#e8344a", mul("#e8344a", SH_FELT), light, H.a * 0.15);
    p.inkRing(tie, ow * 0.6, thick);
  }
  if (o.bun) { // top knot sitting on the crown
    const bp = blobPts(cx + (side ? -8 : 4) * (H.a / 50), hc - H.b * 1.02, { ...H, a: H.a * 0.36, b: H.b * 0.3, asym: 0, egg: 0, seed: H.seed + 11 });
    p.shadedFill(bp, o.hair!, mul(o.hair!, SH_FELT), light, H.a * 0.4);
    p.inkRing(bp, ow * 0.8, thick);
  }
  if (o.hat === "hair" && (o.long || o.bob)) {
    const hb = o.bob
      ? blobPts(cx - (side ? 12 : 0) * (H.a / 50), hc + 0.1 * H.b, { ...H, a: H.a * (side ? 1.02 : 1.14), b: H.b * 1.06, asym: 0, egg: 0.02, nBot: 4.5, seed: H.seed + 5 })
      : o.mane
        ? blobPts(cx - (side ? 18 : 0) * (H.a / 50), hc + 0.95 * H.b, { ...H, a: H.a * (side ? 1.22 : 1.5), b: H.b * 2.0, asym: 0, egg: 0.16, nBot: 2.6, seed: H.seed + 5 })
        : blobPts(cx - (side ? 14 : 0) * (H.a / 50), hc + 0.32 * H.b, { ...H, a: H.a * (side ? 1.0 : 1.12), b: H.b * 1.3, asym: 0, egg: 0.1, nBot: 3.2, seed: H.seed + 5 });
    if (!o.bob && (o.wavy || swing)) { // waves down the sides + the swing of a hair flip (shear below the ears)
      const u0 = H.a / 50;
      for (const q of hb) {
        const d = (q[1] - (hc + 0.15 * H.b)) / H.b;
        if (d <= 0) continue;
        q[0] += swing * d * 30 * u0;
        if (o.wavy) q[0] += Math.sign(q[0] - cx) * (o.mane ? 7 : 4.5) * u0 * Math.sin(d * (o.mane ? 6 : 9)) * Math.min(1, d * 2);
      }
    }
    p.shadedFill(hb, o.hair!, mul(o.hair!, SH_FELT), light, H.a * 1.1);
    p.inkRing(hb, ow * 0.85, thick);
    if (o.mane) for (const s of [-1, 1]) { // glossy streaks down the mane
      const g: P2[] = []; for (let i = 0; i <= 8; i++) { const t = i / 8; g.push([cx + s * (1.05 * H.a + 0.15 * H.a * Math.sin(t * 5)), hc + (0.2 + 2.2 * t) * H.b]); }
      p.stroke(g, 2.6 * (H.a / 50), mix(o.hair!, "#ffffff", 0.5));
    }
    if (o.wavy && !o.bob) for (const s of [-1, 1]) { // a couple of curl strokes inside the long hair
      for (const yy of o.mane ? [0.9, 1.7, 2.4] : [0.9]) {
        const x = cx + s * (o.mane ? 1.18 : 0.95) * H.a + swing * 12 * (H.a / 50) * yy, y = hc + yy * H.b;
        p.arc(x, y, 7 * (H.a / 50), 9 * (H.a / 50), s > 0 ? 100 : -80, s > 0 ? 260 : 80, 1.8 * (H.a / 50));
      }
    }
    return;
  }
  if (o.hat !== "bonnet") return;
  const bb = blobPts(cx - (side ? 12 : 0) * (H.a / 50), hc - 0.07 * 2 * H.b, { ...H, a: H.a * 1.17, b: H.b * 1.13, asym: 0, egg: 0.04, seed: H.seed + 3 });
  p.shadedFill(bb, BONNET, mul(BONNET, SH_CLOTH), light, H.a * 1.17);
  p.inkRing(bb, ow * 0.85, thick);
};

const hatOn = (p: Pen, o: Outfit, hp: P2[], H: Blob, cx: number, hc: number, light: number, seed: number, facing: number, side: boolean) => {
  const W = 2 * H.a, HH = 2 * H.b, u = W / 100, crown = hc - H.b, ow = 0.85 * 5 * u;
  const a = H.rot + rad(4 * (rnd(seed, 20) - 0.5)); // tilt with the head, +-2 deg extra
  const R = (pts: P2[]) => rotPts(pts, a, cx, hc);
  const sag = (yb: number, wb: number): P2[] => {
    const base: P2[] = [];
    for (let i = 0; i <= 12; i++) { const t = i / 12; base.push([cx + wb * (2 * t - 1), yb + 3 * u * (1 - (2 * t - 1) ** 2)]); }
    return base;
  };
  if (o.hat === "chef") { // a tall white chef's toque: dark hair peeking at the temples, a band, a puffy top
    const yb = crown + 0.3 * HH, wb = 0.43 * W, bandH = 0.13 * HH, wt = 0.5 * W, top = yb - bandH - 0.62 * HH;
    const hair = o.hair ?? "#3a2a20";
    for (const s of [-1, 1]) p.poly(R([[cx + s * 0.36 * W, yb - 2 * u], [cx + s * 0.47 * W, yb + 0.02 * HH], [cx + s * 0.45 * W, yb + 0.16 * HH], [cx + s * 0.38 * W, yb + 0.12 * HH]]), hair, ow * 0.7);
    const puff: P2[] = [];
    const n = 26;
    for (let i = 0; i <= n; i++) { // a cloud outline: three lobes across the top
      const t = i / n, x = cx - wt + 2 * wt * t, lobe = Math.abs(Math.sin(t * Math.PI * 3)) ** 0.6;
      puff.push([x, top + 0.1 * HH * (1 - lobe) + 0.18 * HH * (2 * t - 1) ** 4]);
    }
    const body = R([[cx - wb, yb - bandH], ...puff, [cx + wb, yb - bandH]]);
    p.shadedFill(body, "#ffffff", "#d6d8e8", light, wt, 0.4);
    p.poly(body, null, ow);
    for (const s of [-1, 1]) p.stroke(R([[cx + s * 0.18 * W, yb - bandH - 2 * u], [cx + s * 0.24 * W, top + 0.22 * HH]]), 1.6 * u, "#c8cadc");
    const band = R([[cx - wb, yb], [cx + wb, yb], [cx + wb, yb - bandH], [cx - wb, yb - bandH]]);
    p.shadedFill(band, "#f6f6fa", "#d0d2e2", light, wb, 0.4);
    p.poly(band, null, ow);
    void facing; void side; void seed;
  } else if (o.hat === "shako" || o.hat === "shako_tall") {
    const tall = o.hat === "shako_tall", yb = crown + 0.25 * HH, ht = (tall ? 0.66 : 0.56) * HH, wb = 46 * u, wt = 52 * u;
    const body = R([...sag(yb, wb).reverse(), [cx - wt, yb - ht], [cx + wt, yb - ht]]);
    p.shadedFill(body, "#3a3d47", "#24262d", light, wt, 0.4);
    if (tall) p.clip(body, () => p.band(R([[cx - wt - 5 * u, yb - ht + 0.07 * HH], [cx + wt + 5 * u, yb - ht + 0.07 * HH]]), "#e8c45a", 0.06 * HH, 1.5 * u));
    p.poly(body, null, ow);
    const deg = (a * 180) / Math.PI;
    if (side) {
      p.poly(R([[cx + 36 * u, yb - 1 * u], [cx + 60 * u, yb + 8 * u], [cx + 34 * u, yb + 6 * u]]), "#16171b", 2.5 * u);
      const [tx, ty] = R([[cx + 24 * u, yb - ht - 6 * u]])[0];
      p.ell(tx, ty, 7 * u, 7 * u, "#2b7a4b", 2.5 * u);
    } else {
      const [px, py] = R([[cx + 3 * u * facing, yb + 3 * u]])[0];
      p.ell(px, py, 34 * u, 0.045 * HH, "#16171b", 2.5 * u, 0, 180, deg); // peak
      const [bx, by] = R([[cx, yb - 0.45 * ht]])[0];
      p.ell(bx, by, 7 * u, 6 * u, tall ? "#e8c45a" : "#c9ccd2", 2 * u, 0, 360, deg); // badge plate
      p.arc(bx, by, 3.5 * u, 2.8 * u, 200, 500, 1.6 * u);
      const [tx, ty] = R([[cx, yb - ht - 6 * u]])[0];
      p.ell(tx, ty, 7 * u, 7 * u, "#2b7a4b", 2.5 * u); // green tuft
    }
  } else if (o.hat === "fedora") { // a grey felt fedora: pinched crown, dark band, wide brim
    const yb = crown + 0.27 * HH, col = o.cap ?? "#6a6a72", deg = (a * 180) / Math.PI;
    const body = R([[cx - 0.36 * W, yb], [cx + 0.36 * W, yb], [cx + 0.31 * W, yb - 0.34 * HH], [cx + 0.12 * W, yb - 0.4 * HH], [cx, yb - 0.34 * HH], [cx - 0.12 * W, yb - 0.4 * HH], [cx - 0.31 * W, yb - 0.34 * HH]]);
    p.shadedFill(body, col, mul(col, SH_FELT), light, 0.36 * W, 0.4);
    p.poly(body, null, ow);
    p.band(R([[cx - 0.35 * W, yb - 0.06 * HH], [cx + 0.35 * W, yb - 0.06 * HH]]), "#2a2430", 0.08 * HH, ow * 0.6);
    const [bx, by] = R([[cx, yb + 1 * u]])[0];
    p.ell(bx, by, 0.62 * W, 0.075 * HH, shade(col, 0.88), ow, 0, 360, deg);
    p.shadedFill(body, col, mul(col, SH_FELT), light, 0.36 * W, 0.4); p.poly(body, null, ow);
    p.band(R([[cx - 0.35 * W, yb - 0.06 * HH], [cx + 0.35 * W, yb - 0.06 * HH]]), "#2a2430", 0.08 * HH, ow * 0.6);
  } else if (o.hat === "bucket") { // soft bucket hat: short crown + a down-sloping brim all round
    const yb = crown + 0.3 * HH, col = o.cap!, deg = (a * 180) / Math.PI;
    const body = R([[cx - 0.37 * W, yb], [cx + 0.37 * W, yb], [cx + 0.3 * W, yb - 0.3 * HH], [cx + 0.2 * W, yb - 0.36 * HH], [cx - 0.2 * W, yb - 0.36 * HH], [cx - 0.3 * W, yb - 0.3 * HH]]);
    p.shadedFill(body, col, mul(col, SH_FELT), light, 0.37 * W, 0.4);
    p.poly(body, null, ow);
    p.poly(R([[cx - 0.55 * W, yb + 0.1 * HH], [cx + 0.55 * W, yb + 0.1 * HH], [cx + 0.4 * W, yb - 0.03 * HH], [cx - 0.4 * W, yb - 0.03 * HH]]), shade(col, 0.82), ow);
    p.stroke(R([[cx - 0.36 * W, yb - 0.06 * HH], [cx + 0.36 * W, yb - 0.06 * HH]]), 3 * u, shade(col, 0.6));
    void deg;
  } else if (o.hat === "cap" || o.hat === "hair" || o.hat === "beanie") {
    const cut = crown + (o.hat === "cap" ? 0.3 : o.hat === "beanie" ? 0.38 : o.buzz ? 0.22 : o.fringe ? 0.47 : 0.42) * HH;
    const keep = (x: number, y: number) => y < cut || (side && o.hat === "hair" && x < cx - 6 * u && y < hc + 0.42 * H.b);
    // start the arc at the first kept point after a dropped one, so the kept run is contiguous and the cut closes it
    const n = hp.length, startIdx = Math.max(0, hp.findIndex(([x, y], i) => keep(x, y) && !keep(hp[(i + n - 1) % n][0], hp[(i + n - 1) % n][1])));
    const arc = [...hp.slice(startIdx), ...hp.slice(0, startIdx)].filter(([x, y]) => keep(x, y))
      .map(([x, y]) => [cx + (x - cx) * 1.03, hc + (y - hc) * 1.03] as P2);
    if (arc.length < 3) return;
    if (o.hat === "hair" && !o.buzz) { // scalloped lower edge (a spiky straight fringe for `fringe`)
      const [x0, y0] = arc[arc.length - 1], [x1, y1] = arc[0], n = o.fringe ? 10 : 6, dep = o.fringe ? 9 * u : 4 * u;
      for (let i = 1; i < n; i++) arc.push([x0 + ((x1 - x0) * i) / n, y0 + ((y1 - y0) * i) / n + (i % 2 ? dep : 0)]);
    }
    const col = o.hat === "hair" ? o.hair! : o.cap!;
    if (o.curly && o.hat === "hair") { // a ring of curls along the crown: inked bumps, the cap fill covers their inner halves
      for (let i = 0; i < arc.length - 6; i += 5) { const [x, y] = arc[i]; p.ell(cx + (x - cx) * 1.05, hc + (y - hc) * 1.05, 11 * u, 10 * u, col, ow * 0.8); }
      p.shadedFill(arc, col, mul(col, SH_FELT), light, H.a, 0.35);
      for (let i = 2; i < arc.length - 8; i += 7) { const [x, y] = arc[i]; p.arc(cx + (x - cx) * 0.8, hc + (y - hc) * 0.8, 6 * u, 5 * u, 200, 340, 1.6 * u); }
    } else {
      if (o.mop && o.hat === "hair") for (let i = 0; i < 9; i++) { // a crown of uneven spikes
        const a = rad(198 + i * 18), r0 = H.a * 0.9, r1 = H.a * (1.2 + 0.1 * ((i * 5) % 3)), ry = H.b / H.a, da = 0.2, lean = 0.09 * ((i % 2) * 2 - 1);
        p.poly(R([[cx + Math.cos(a - da) * r0, hc + Math.sin(a - da) * r0 * ry], [cx + Math.cos(a + lean) * r1, hc + Math.sin(a + lean) * r1 * ry], [cx + Math.cos(a + da) * r0, hc + Math.sin(a + da) * r0 * ry]]), col, ow * 0.8);
      }
      if (o.messy && o.hat === "hair") for (let i = -2; i <= 2; i++) { // tousled spikes on top (behind the cap fill)
        if (i === 0) continue;
        const bx = cx + i * 14 * u, tip: P2 = [bx + i * 4 * u + 3 * u, crown - 3 * u - ((i + 2) % 2) * 4 * u];
        p.poly(R([[bx - 9 * u, crown + 10 * u], tip, [bx + 9 * u, crown + 10 * u]]), col, ow * 0.8);
      }
      p.shadedFill(arc, col, mul(col, SH_FELT), light, H.a, 0.35);
      if (o.buzz) { // stubble: a fine stipple of darker dots over the thin cap
        const xs = arc.map(([x]) => x), ys = arc.map(([, y]) => y), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
        const inside = (x: number, y: number) => { let c = false; for (let i = 0, j = arc.length - 1; i < arc.length; j = i++) { const [xi, yi] = arc[i], [xj, yj] = arc[j]; if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c; } return c; };
        for (let k = 0; k < 120; k++) { const x = x0 + (x1 - x0) * ((k * 0.618034) % 1), y = y0 + (y1 - y0) * ((k * 0.7548777 + 0.13) % 1); if (inside(x, y)) p.dot(x, y, 0.8 * u, shade(col, 0.72)); }
      }
      p.poly(arc, null, o.buzz ? ow * 0.75 : ow);
    }
    if (o.hat === "hair" && !o.curly && !o.buzz) {
      const s = side ? -1 : facing || 1;
      p.stroke([[cx + s * 10 * u, cut - 30 * u], [cx + s * 2 * u, cut - 12 * u]], 1.2 * u);
    }
    if (o.hat === "beanie") { // folded rib band at the bottom + ribs
      const [x0, y0] = arc[arc.length - 1], [x1, y1] = arc[0];
      p.band([[x0 + 3 * u, y0 - 8 * u], [x1 - 3 * u, y1 - 8 * u]], shade(o.cap!, 0.82), 14 * u, ow * 0.8);
      for (let i = -3; i <= 3; i++) p.stroke([[cx + i * 9 * u, crown + 10 * u], [cx + i * 10 * u, y0 - 18 * u]], 1.4 * u, shade(o.cap!, 0.7));
    }
    if (o.bandana) { // a bandana band over the hair, the knot sticking out on one side
      const s = side ? -1 : 1, by = crown + 0.2 * HH;
      p.band(R([[cx - 0.47 * W, by + 0.05 * HH], [cx, by - 0.02 * HH], [cx + 0.47 * W, by + 0.05 * HH]]), o.bandana, 13 * u, ow * 0.8);
      for (const d of [-14, 0, 14]) p.dot(...R([[cx + d * u, by]])[0], 1.8 * u, "#fff4e8");
      p.poly(R([[cx + s * 0.44 * W, by + 0.02 * HH], [cx + s * 0.6 * W, by - 0.06 * HH], [cx + s * 0.62 * W, by + 0.08 * HH]]), o.bandana, ow * 0.7);
      p.poly(R([[cx + s * 0.44 * W, by + 0.04 * HH], [cx + s * 0.58 * W, by + 0.16 * HH], [cx + s * 0.5 * W, by + 0.2 * HH]]), shade(o.bandana, 0.85), ow * 0.7);
    }
    if (o.beret) { // flat beret pulled to one side, little stalk
      const deg = (a * 180) / Math.PI, [bx, by] = R([[cx + (side ? -6 : 8) * u, crown + 6 * u]])[0];
      p.ell(bx, by, 0.5 * W, 0.15 * HH, o.beret, ow, 0, 360, deg - 6);
      p.ell(bx - 4 * u, by - 4 * u, 0.3 * W, 0.06 * HH, shade(o.beret, 1.15), 0, 0, 360, deg - 6);
      const [tx, ty] = R([[cx + (side ? -6 : 8) * u, crown - 2 * u]])[0];
      p.stroke([[tx, ty], [tx + 2 * u, ty - 8 * u]], 3 * u);
    }
    if (o.turban) { // big wrapped dome over the crown, wrap folds, a jewel with a feather at the front
      const deg = (a * 180) / Math.PI, col = o.turban, [tx, ty] = R([[cx, crown + 0.06 * HH]])[0];
      p.ell(tx, ty, 0.6 * W, 0.4 * HH, col, ow, 0, 360, deg);
      for (let k = 0; k < 4; k++) p.arc(tx, ty + (k - 1.5) * 0.07 * HH, 0.56 * W - k * 3 * u, 0.2 * HH, 200 - k * 6, 340 + k * 6, 2.2 * u, shade(col, 0.7));
      p.ell(tx - 0.18 * W, ty - 0.16 * HH, 0.18 * W, 0.08 * HH, shade(col, 1.18), 0, 0, 360, deg - 20);
      const [jx, jy] = R([[cx, crown + 0.2 * HH]])[0];
      p.stroke([[jx, jy - 4 * u], [jx + 6 * u, jy - 34 * u], [jx + 14 * u, jy - 52 * u]], 7 * u, "#f4f1ea");
      p.stroke([[jx, jy - 4 * u], [jx + 6 * u, jy - 34 * u], [jx + 14 * u, jy - 52 * u]], 1.6 * u, shade("#f4f1ea", 0.75));
      p.ell(jx, jy, 7 * u, 8 * u, "#e8344a", 1.8 * u, 0, 360, deg); p.ell(jx - 2 * u, jy - 3 * u, 2.4 * u, 2.4 * u, "#ffd0d8", 0, 0, 360, 0);
    }
    if (o.hat === "cap") {
      const deg = (a * 180) / Math.PI;
      if (side) p.poly(R([[cx + 40 * u, cut - 2 * u], [cx + 74 * u, cut + 4 * u], [cx + 40 * u, cut + 6 * u]]), shade(col, 0.8), ow);
      else {
        const s = facing || (rnd(seed, 21) < 0.5 ? -1 : 1), [px, py] = R([[cx + s * 4 * u, cut + 1.5 * u]])[0];
        p.ell(px, py, 32 * u, 0.06 * HH, shade(col, 0.8), ow, 0, 180, deg);
      }
    }
  } else if (o.hat === "tophat") {
    const yb = crown + 0.22 * HH, ht = 0.8 * HH, wb = 0.31 * W, wt = 0.33 * W, col = "#2e2a36";
    const body = R([...sag(yb, wb).reverse(), [cx - wt, yb - ht], [cx + wt, yb - ht]]);
    p.shadedFill(body, col, mul(col, SH_FELT), light, wt, 0.4);
    p.clip(body, () => p.band(R([[cx - wt - 4 * u, yb - 0.13 * HH], [cx + wt + 4 * u, yb - 0.13 * HH]]), shade(o.jacket, 0.9), 0.14 * HH, 0.8 * u));
    p.poly(body, null, ow);
    const [bx, by] = R([[cx, yb + 1 * u]])[0];
    p.ell(bx, by, 0.45 * W, 0.05 * HH, "#1d1b22", ow, 0, 360, (a * 180) / Math.PI);
  } else if (o.hat === "bonnet") {
    const [bx, by] = R([[cx + (side ? 6 * u : 0), crown + 0.16 * HH]])[0];
    p.arc(bx, by, 0.5 * W, 0.2 * HH, 200, 340, 7 * u, BONNET_BRIM);
    p.arc(bx, by, 0.5 * W + 3.5 * u, 0.2 * HH + 3.5 * u, 200, 340, 1.2 * u);
    const cy = hc + H.b * 0.98;
    p.stroke([[cx - 14 * u, cy - 4 * u], [cx, cy + 2 * u], [cx + 14 * u, cy - 4 * u]], 2 * u, BONNET_BRIM);
  }
};

// ---------------- bodies ----------------
export type Arms = [P2[], P2[]];
/** held prop; for the hammer the number is the strike 0 (raised) .. 1 (struck) */
export type Prop = null | "icecream" | "shako" | ["hammer", number] | "phone" | "type" | "ear" | "shrug" | "sign" | "tray" | "cloth" | "lap" | "cup" | "write"
  // chips bag + chip to the mouth, phone held out at full arm length (side), director's frame with both
  // hands, full-arm point (side), clap (k = hands apart), envelope raised high, fork to the mouth (k = 0 plate .. 1
  // mouth), four-cup carrier at the chest, rubber stamp (k = 0 raised .. 1 down), a hand reaching across a table (side)
  | "chips" | "offer" | "frame" | "point" | "clap" | "envelope" | "fork" | "carry" | "stamp" | "hold"
  // chin in the hand (side), microphone at the mouth, guitar across the body (k = strum), both arms up
  // dancing (k = sway phase 0..1), selfie phone raised high (side), a mug at the mouth (cup path)
  | "chin" | "mic" | "guitar" | "dance" | "selfie" | "mug"
  // both hands on the hips, a drink at the chest/mouth (k) + hand on hip, a hand at the sunglasses + hand on
  // hip, a hair flip (hand behind the head) + hand on hip, hands up showing the nails (k > 0.5 both), the phone held out
  // (offer arm, k) with a polish bottle in the other hand (FrontOpts.bottle)
  | "hip" | "drink" | "shades" | "flip" | "nails" | "polish"
  // walking with the phone in one hand at the chest (side), the other arm swinging (phase)
  | "phone1"
  // arms crossed over the chest, a document folder held at the chest (FrontOpts.doc text, beads in the other
  // hand with FrontOpts.beads), chalk in the hand writing at shoulder height (k = stroke phase), a cable plugged in at the
  // hip (Can plugging the phone into the speaker: phone in the left hand, plug in the right)
  | "cross" | "folder" | "chalk" | "plug";
const NEWP = ["cross", "folder", "chalk", "plug", "chips", "offer", "frame", "point", "clap", "envelope", "fork", "carry", "stamp", "hold", "chin", "mic", "guitar", "dance", "selfie",
  "hip", "drink", "shades", "flip", "nails", "polish", "phone1"];

const BUILD: Record<Build, { a: number; torso: number; legs: number; tw: number }> = {
  adult: { a: 118, torso: 1.1, legs: 1.4, tw: 0.8 },
  stout: { a: 118, torso: 1.15, legs: 1.32, tw: 0.92 },
  kid: { a: 112, torso: 0.85, legs: 1.0, tw: 0.72 },
};

export type FrontOpts = {
  phase?: number; expr?: Expr; mode?: "march" | "stroll" | "stand" | "sit" | "fall" | "chair"; look?: number; blink?: boolean | number; lift?: number;
  prop?: Prop; tilt?: number; headTilt?: number; wave?: number; talk?: boolean;
  /** which side a directional prop goes to (canvas -1 left / 1 right), its progress 0..1, back view */
  side?: -1 | 1; k?: number; back?: boolean;
  /** sunglasses 0 on the head .. 1 on the eyes; long hair swing -1..1; the free arm on the hip instead of the
   *  lap; which drink ("drink" prop); a polish bottle raised in the free hand 0..1 ("polish" prop) */
  shadesK?: number; hairSwing?: number; hip?: boolean; drink?: "matcha" | "cocktail" | "coffee" | "simit" | "sise" | "cay";
  /** the "envelope" prop holds a Lisbon postcard instead (yellow tram on blue tiles) */
  card?: "postcard"; bottle?: number;
  /** the "mic" prop is a wooden spoon; a folded napkin crown 0 (held up in both hands) .. 1 (on the head) */
  spoon?: boolean; crown?: number;
  /** canvas angle the key light comes FROM (painted crescent + thick outline side) */
  light?: number; facing?: -1 | 0 | 1; seed?: number;
  /** motion: breath -1..1 (chest + shoulders rise), squash -0.15..0.15 (layout squash/stretch of head + torso,
   *  anticipation / overshoot), nod (head drop in u), browK (brow lift in u), gest = [arm0, arm1] hand beats (-1..1),
   *  talkK (mouth openness 0..1, overrides `talk`), tears 0..1 (streams down the cheeks) + tearPh (their flow phase),
   *  swingAmp (walk arm swing, 1 = big), furSway (coat hem lag, -1..1), knee (march: high-knee lift multiplier) */
  breath?: number; squash?: number; nod?: number; browK?: number; gest?: [number, number]; talkK?: number; tears?: number; tearPh?: number;
  swingAmp?: number; furSway?: number; knee?: number;
  /** the words on the "folder" prop's document (1-2 lines split by |), prayer beads in the free hand */
  doc?: string; beads?: boolean;
};

const footStroke = (p: Pen, a: P2, b: P2, w: number, col: string) => {
  if (col !== INK) p.stroke([a, b], w + 3, INK);
  p.stroke([a, b], w, col);
};

const cansOn = (p: Pen, o: Outfit, Hd: { a: number; b: number }, hc: number, u: number) => {
  if (!o.cans) return;
  const rx = Hd.a * 1.05, ry = Hd.b * 1.04;
  p.arc(300, hc, rx, ry, 200, 340, 11 * u, INK); p.arc(300, hc, rx, ry, 200, 340, 6.5 * u, o.cans);
  for (const sd of [-1, 1]) { p.ell(300 + sd * Hd.a * 0.97, hc + 0.08 * Hd.b, 15 * u, 24 * u, o.cans, 3 * u); p.ell(300 + sd * Hd.a * 0.97, hc + 0.08 * Hd.b, 6 * u, 12 * u, shade(o.cans, 0.7), 0); }
};
const hornsOn = (p: Pen, o: Outfit, Hd: { a: number; b: number }, hc: number, u: number) => {
  if (!o.horns) return;
  for (const s of [-1, 1]) {
    const bx = 300 + s * 0.52 * Hd.a, by = hc - 0.72 * Hd.b;
    const A: P2[] = curve([bx - s * 13 * u, by + 2 * u], [bx + s * 2 * u, by - 46 * u], [bx - s * 12 * u, by - 70 * u]), B: P2[] = curve([bx - s * 12 * u, by - 70 * u], [bx + s * 36 * u, by - 50 * u], [bx + s * 17 * u, by + 8 * u]);
    p.poly([...A, ...B], o.horns, 3.2 * u);
  }
};
export const bodyFront = (p: Pen, o: Outfit, opts: FrontOpts) => {
  const { phase = 0, expr = "neutral", mode = "march", look = 0, blink = false, lift = 60, prop = null, tilt = 0, headTilt = 0, wave, talk = false,
    light = DEF_LIGHT, facing = 0, seed = 1 } = opts;
  const Bd = BUILD[o.build ?? "adult"], skin = o.skin ?? SKIN, two = Math.PI * 2, lid = lidOf(blink);
  const H = headBlob(seed, Bd.a, facing), W = 2 * H.a, HH = 2 * H.b, u = W / 100;
  const tall = (1 + Bd.torso + Bd.legs) * HH, sole = 975;
  // body bob 5 % (march) / 3 % (stroll) of the height, lowest at contact (phase 0 and 0.5)
  const bob = mode === "march" ? 0.025 * tall * Math.cos(2 * two * phase) : mode === "stroll" ? 0.015 * tall * Math.cos(2 * two * phase) : 0;
  const torsoBot = mode === "sit" ? sole - 0.2 * HH : mode === "chair" ? sole - 0.95 * HH : sole - Bd.legs * HH + bob;
  // layout squash/stretch (head + torso, anchored at the hips) and breathing (chest + shoulders + head rise)
  const sq = clamp(opts.squash ?? 0, -0.2, 0.2), br = opts.breath ?? 0;
  const chin = torsoBot - Bd.torso * HH * (1 + 0.3 * sq) - 0.014 * HH * br;
  const Hd: Blob = sq ? { ...H, a: H.a * (1 - 0.5 * sq), b: H.b * (1 + sq) } : H;
  const hc = chin - Hd.b, crown = hc - Hd.b, hipY = torsoBot - 0.12 * HH;
  const thick = thickAngle(light), ow = 5 * u;
  const legCol = mix(o.pants, INK, 0.55), armCol = mix(o.jacket, INK, 0.5), footCol = o.boots;
  const legW = 5.8 * u, footW = (o.chunky ? 10.5 : 7.5) * u;
  const shoe = (x: number, y: number) => { if (o.chunky) { p.ell(x, y + 1 * u, 14 * u, 7 * u, footCol, 2.6 * u); p.stroke([[x - 12 * u, y + 4.5 * u], [x + 12 * u, y + 4.5 * u]], 2.2 * u, "#c8c4cc"); } else p.ell(x, y, 9 * u, 4.5 * u, footCol, 2.4 * u); };
  // ---- legs + feet (not rotated) ----
  p.rot = null;
  if (o.tail) { // the devil's tail, curling out behind the hip with an arrow tip
    const bx = 300, by = hipY, s = facing > 0 ? -1 : 1, tip: P2 = [bx + s * 112 * u, by - 34 * u];
    const tp = curve([bx, by], [bx + s * 110 * u, by + 60 * u], tip);
    p.stroke(tp, 9 * u, INK); p.stroke(tp, 5.4 * u, o.tail);
    p.poly([[tip[0] - 13 * u, tip[1] + 2 * u], [tip[0] + s * 4 * u, tip[1] - 26 * u], [tip[0] + 13 * u, tip[1] + 2 * u]], o.tail, 2.6 * u);
  }
  if (mode === "chair") {
    for (const side of [-1, 1]) {
      const h: P2 = [300 + side * 16 * u, hipY], k: P2 = [300 + side * 27 * u, hipY + 0.16 * HH], f: P2 = [300 + side * 29 * u, sole - 4 * u];
      if (o.wide) { p.stroke([h, k, f], legW * 2 + 3 * u, INK); p.stroke([h, k, f], legW * 2, o.pants); } else p.stroke([h, k, f], legW, legCol);
      footStroke(p, [f[0] - side * 3 * u, f[1]], [f[0] + side * 13 * u, f[1] + 0.5 * u], footW, footCol);
    }
  } else if (mode === "sit") {
    for (const side of [-1, 1]) {
      const h: P2 = [300 + side * 15 * u, hipY], k: P2 = [300 + side * 36 * u, hipY + 0.2 * HH], f: P2 = [300 + side * 44 * u, sole - 8 * u];
      p.stroke(curve(h, k, f), legW, legCol);
      footStroke(p, [f[0] - side * 2 * u, f[1]], [f[0] + side * 12 * u, f[1] - 5 * u], footW, footCol);
    }
  } else if (mode === "fall") {
    const legs: [P2, P2, P2][] = [
      [[300 - 15 * u, hipY], [300 - 46 * u, hipY + 0.5 * HH], [300 - 70 * u, hipY + 0.72 * HH]],
      [[300 + 15 * u, hipY], [300 + 50 * u, hipY + 0.45 * HH], [300 + 76 * u, hipY + 0.22 * HH]],
    ];
    legs.forEach(([h, k, f], i) => {
      p.stroke(curve(h, k, f), legW, legCol);
      footStroke(p, f, [f[0] + (i ? 14 : -14) * u, f[1] + (i ? -6 : 4) * u], footW, footCol);
    });
  } else if (o.dress) {
    for (const side of [-1, 1]) {
      const fx = 300 + side * 12 * u, fy = sole - 4 * u;
      p.stroke([[fx, sole - 0.4 * HH], [fx + side * u, fy]], legW, legCol);
      footStroke(p, [fx - side * 3 * u, fy], [fx + side * 12 * u, fy + u], footW, footCol);
    }
  } else {
    if (o.wide && (mode === "march" || mode === "stroll")) { // walking in wide flares - two legs, the lifted one bends at the knee
      const tw = 0.36 * W, bw = 0.3 * W, y0 = hipY - 0.04 * HH, y1 = sole + 1 * u, L = (mode === "march" ? lift * 1.15 * (opts.knee ?? 1) : lift * 0.5);
      const legs = ([[-1, 0], [1, 0.5]] as const).map(([sd, ph]) => ({ sd, up: Math.max(0, Math.sin(two * (phase + ph))) * L }));
      legs.sort((a, b) => b.up - a.up);   // the lifted leg is drawn first (behind the planted one)
      for (const { sd, up } of legs) {
        const hemY = y1 - up, hemX = 300 + sd * (0.15 * W + up * 0.05), kneeY = (y0 + hemY) / 2 - up * 0.5, kneeX = 300 + sd * (0.12 * W + up * 0.3);
        const hw = bw * 0.5, top0 = 300, top1 = 300 + sd * tw / 2;
        shoe(hemX + sd * 2 * u, hemY - 1 * u);
        const jp: P2[] = [[top0, y0], [top1, y0], [kneeX + sd * 0.09 * W, kneeY], [hemX + sd * hw, hemY], [hemX - sd * hw, hemY], [kneeX - sd * 0.07 * W, kneeY]];
        const jc = curve(jp[1], jp[2], jp[3], 6), jd = curve(jp[4], jp[5], [top0, y0], 6);
        const pts: P2[] = [jp[0], ...jc, ...jd];
        p.gradFill(pts, o.pants, mul(o.pants, [0.78, 0.8, 0.88]), light);
        p.poly(pts, null, 4.4 * u);
        p.stroke(curve([top1 - sd * 6 * u, y0 + 0.12 * HH], [kneeX + sd * 0.05 * W, kneeY], [hemX + sd * (hw - 8 * u), hemY - 4 * u], 6), 1.4 * u, mix(o.pants, "#ffffff", 0.35));
        if (o.cargo) { const px = kneeX + sd * 0.07 * W, py = kneeY - 0.02 * HH; p.poly(rrect(px - 8 * u, py - 9 * u, px + 8 * u, py + 9 * u, 2 * u), mul(o.pants, [0.86, 0.86, 0.9]), 1.8 * u); p.stroke([[px - 8 * u, py - 4 * u], [px + 8 * u, py - 4 * u]], 1.4 * u, INK); }
      }
    } else if (o.wide) { // wide flared jeans as one shape (legs touching), centre seam, hems over the shoes
      const tw = 0.36 * W, bw = 0.3 * W, y0 = hipY - 0.04 * HH, y1 = sole + 1 * u;
      for (const sd of [-1, 1]) shoe(300 + sd * 0.17 * W, sole - 1 * u);
      const jp: P2[] = [[300 - tw / 2, y0], [300 + tw / 2, y0], [300 + bw, y1], [300 + 2 * u, y1 - 2 * u], [300 - 2 * u, y1 - 2 * u], [300 - bw, y1]];
      p.gradFill(jp, o.pants, mul(o.pants, [0.78, 0.8, 0.88]), light);
      p.poly(jp, null, 4.4 * u);
      p.stroke([[300, y0 + 0.28 * HH], [300, y1 - 3 * u]], 2.2 * u, mul(o.pants, [0.62, 0.64, 0.75]));
      for (const sd of [-1, 1]) p.stroke([[300 + sd * (tw / 2 - 6 * u), y0 + 0.12 * HH], [300 + sd * (bw - 8 * u), y1 - 4 * u]], 1.4 * u, mix(o.pants, "#ffffff", 0.35));
      if (o.cargo) for (const sd of [-1, 1]) { const px = 300 + sd * 0.27 * W, py = y0 + 0.5 * (y1 - y0); p.poly(rrect(px - 8 * u, py - 9 * u, px + 8 * u, py + 9 * u, 2 * u), mul(o.pants, [0.86, 0.86, 0.9]), 1.8 * u); p.stroke([[px - 8 * u, py - 4 * u], [px + 8 * u, py - 4 * u]], 1.4 * u, INK); }
    } else {
    const L = mode === "march" ? lift * 1.25 * (opts.knee ?? 1) : mode === "stroll" ? lift * 0.55 : 0;
    for (const [side, ph] of [[-1, 0], [1, 0.5]] as const) {
      const up = Math.max(0, Math.sin(two * (phase + ph))) * L;
      const hx = 300 + side * 15 * u, fx = 300 + side * 22 * u + (mode === "march" ? side * up * 0.06 : 0), fy = sole - 4 * u - up;
      // the march lifts the knee high (knee point rises + kicks out), the shin hangs under it
      const k: P2 = mode === "march" ? [(hx + fx) / 2 + side * (2 * u + up * 0.32), (hipY + fy) / 2 - up * 0.62] : [(hx + fx) / 2 + side * (1.5 * u + up * 0.16), (hipY + fy) / 2 - up * 0.08];
      p.stroke(curve([hx, hipY], k, [fx, fy]), legW, legCol);
      footStroke(p, [fx - side * 3 * u, fy], [fx + side * 13 * u, fy + 0.5 * u], footW, footCol);
    }
    }
  }
  // ---- upper body: rotates about the hips (tilt + a small weight-shift sway on every step) ----
  const sway = mode === "march" ? 1.6 * Math.sin(two * phase) : mode === "stroll" ? 1.0 * Math.sin(two * phase) : 0;
  const A = tilt + sway, nd = (opts.nod ?? 0) * u;
  p.rot = A ? [rad(A), 300, hipY] : null;
  if (o.mane && !opts.back) { // the waist-length mane hangs BEHIND the torso (drawn before it, with the head's rotation)
    const Ah0 = A + headTilt, [mx, my] = rotAbout([300, chin], rad(A), [300, hipY]);
    p.rot = Ah0 || nd ? [rad(Ah0), 300, chin, mx - 300, my - chin + nd * 0.7] : null;
    hatBehind(p, o, Hd, 300, hc, light, thick, ow, false, opts.hairSwing ?? 0);
    p.rot = A ? [rad(A), 300, hipY] : null;
  }
  const dress = !!o.dress && mode !== "sit" && mode !== "fall";
  const T: Blob = { a: ((Bd.tw / 2) * W) / 1.06, b: 0.5 * (torsoBot - (chin - 0.25 * HH)), nTop: 2.2, nBot: 2.6, egg: o.build === "stout" ? 0.17 : 0.12,
    asym: 0.04 * facing, rot: 0, noise: 0.006, seed: seed + 7 };
  const tcx = 300 + 3 * u * facing, tcy = torsoBot - T.b, tp = blobPts(tcx, tcy, T);
  const sh = (side: number): P2 => [tcx + side * 0.85 * T.a, chin + 0.12 * HH];
  const hang = (side: number, fwd: number): [P2, P2, P2] => {
    const S = sh(side), ex = tcx + side * (1.12 * T.a + 4 * u), A2 = opts.swingAmp ?? 0;
    // big walk swing - forward = hand rises toward the belly, back = hand flares out behind
    const hx = ex + side * 3 * u - side * (6 + 16 * A2) * u * Math.max(0, fwd) + side * (4 + 10 * A2) * u * Math.max(0, -fwd);
    const hy = chin + 1.04 * HH - Math.abs(fwd) * 9 * u - A2 * (fwd > 0 ? 0.26 : 0.1) * HH * Math.abs(fwd);
    return [S, [ex + side * A2 * 7 * u * Math.max(0, -fwd), S[1] + 0.48 * HH - A2 * 0.08 * HH * Math.max(0, fwd)], [hx, hy]];
  };
  const sw = mode === "march" || mode === "stroll" ? Math.sin(two * phase) : 0;
  // rifle at the order: butt by the right hip, held by the hanging right hand, muzzle past the crown
  const R0: P2 = [300 + 47 * u, torsoBot + 0.12 * HH], R1: P2 = [300 + 64 * u, crown - 0.32 * HH];
  const rifle = !!o.rifle && (mode === "march" || mode === "stand" || mode === "stroll");
  type Arm = { pts: [P2, P2, P2]; front: boolean };
  const arms: Arm[] = [];
  if (mode === "sit" && prop !== "phone") for (const side of [-1, 1]) arms.push({ pts: [sh(side), [tcx + side * (1.1 * T.a + 6 * u), sh(side)[1] + 0.4 * HH], [tcx + side * (1.2 * T.a + 10 * u), torsoBot + 0.04 * HH]], front: false });
  else if (mode === "fall") for (const side of [-1, 1]) arms.push({ pts: [sh(side), [tcx + side * (1.15 * T.a + 12 * u), sh(side)[1] - 0.25 * HH], [tcx + side * (1.3 * T.a + 24 * u), sh(side)[1] - 0.68 * HH]], front: false });
  else if (typeof prop === "string" && NEWP.includes(prop)) {
    const sd = opts.side ?? 1, k = clamp(opts.k ?? 0, 0, 1);
    const lap0 = (s: number): Arm => ({ pts: [sh(s), [tcx + s * (1.1 * T.a + 5 * u), sh(s)[1] + 0.45 * HH], [tcx + s * 0.5 * T.a, torsoBot - 0.02 * HH]], front: true });
    /** hand on the hip, elbow out wide (the diva stance) */
    const hipArm = (s: number): Arm => ({ pts: [sh(s), [tcx + s * (1.38 * T.a + 20 * u), sh(s)[1] + 0.27 * HH], [tcx + s * 0.95 * T.a, torsoBot - 0.2 * HH]], front: true });
    const lap = (s: number): Arm => (opts.hip ? hipArm(s) : lap0(s));
    if (prop === "chips") {
      arms.push({ pts: [sh(-1), [tcx - (1.1 * T.a + 5 * u), sh(-1)[1] + 0.42 * HH], [tcx - 0.28 * T.a, torsoBot - 0.12 * HH]], front: true });
      arms.push({ pts: [sh(1), [tcx + 1.15 * T.a + 8 * u, sh(1)[1] + 0.32 * HH], [tcx + 0.3 * T.a, chin + 0.04 * HH]], front: true });
    } else if (prop === "offer") {
      arms.push(lap(-sd));
      const S = sh(sd);
      const hy = S[1] - 0.04 * HH - 0.62 * HH * k, hx = tcx + sd * (1.2 * T.a + 68 * u);
      arms.push({ pts: [S, [(S[0] + hx) / 2, (S[1] + hy) / 2 + 2 * u], [hx, hy]], front: false });
    } else if (prop === "frame") {
      arms.push({ pts: [sh(-1), [tcx - (1.3 * T.a + 16 * u), sh(-1)[1] + 0.12 * HH], [300 - 0.95 * H.a - 14 * u, chin + 0.06 * HH]], front: true });
      arms.push({ pts: [sh(1), [tcx + 1.35 * T.a + 22 * u, sh(1)[1] - 0.25 * HH], [300 + 0.95 * H.a + 14 * u, crown - 0.02 * HH]], front: false });
    } else if (prop === "point") { // full straight arm, out and down
      arms.push(lap(-sd));
      const S = sh(sd), hx = tcx + sd * (1.25 * T.a + 62 * u), hy = S[1] + (0.12 + 0.3 * k) * HH;
      arms.push({ pts: [S, [(S[0] + hx) / 2, (S[1] + hy) / 2], [hx, hy]], front: true });
    } else if (prop === "clap") {
      for (const s of [-1, 1]) arms.push({ pts: [sh(s), [tcx + s * (1.1 * T.a + 6 * u), sh(s)[1] + 0.36 * HH], [tcx + s * (5 * u + 30 * u * k), chin + 0.26 * HH]], front: true });
    } else if (prop === "envelope") {
      arms.push({ pts: [sh(-sd), [tcx - sd * (1.1 * T.a + 6 * u), sh(-sd)[1] + 0.45 * HH], [tcx - sd * (1.0 * T.a + 4 * u), torsoBot - 0.05 * HH]], front: false });
      const S = sh(sd);
      arms.push({ pts: [S, [tcx + sd * (1.25 * T.a + 16 * u), S[1] - 0.3 * HH], [tcx + sd * (0.95 * T.a + 12 * u), crown - 0.18 * HH]], front: false });
    } else if (prop === "fork") {
      arms.push(lap(-1));
      const S = sh(1), plate: P2 = [tcx + 0.55 * T.a, torsoBot - 0.08 * HH], mouthP: P2 = [tcx + 0.2 * T.a, chin + 0.02 * HH];
      const Hd = lerp2(plate, mouthP, k);
      arms.push({ pts: [S, [tcx + 1.15 * T.a + 8 * u, S[1] + 0.32 * HH], Hd], front: true });
    } else if (prop === "carry") {
      for (const s of [-1, 1]) arms.push({ pts: [sh(s), [tcx + s * (1.1 * T.a + 6 * u), sh(s)[1] + 0.38 * HH], [tcx + s * 0.62 * T.a, chin + 0.5 * HH]], front: true });
    } else if (prop === "stamp") {
      arms.push(lap(-sd));
      const S = sh(sd), up: P2 = [tcx + sd * (1.0 * T.a + 20 * u), crown + 0.1 * HH], down: P2 = [tcx + sd * 0.55 * T.a, torsoBot - 0.5 * HH];
      const Hd = lerp2(up, down, k);
      arms.push({ pts: [S, [tcx + sd * (1.3 * T.a + 16 * u), lerp2(up, down, k)[1] + 0.25 * HH], Hd], front: true });
    } else if (prop === "chin") { // elbow on the knee / armrest, fist under the chin
      arms.push(lap(-sd));
      const S = sh(sd);
      arms.push({ pts: [S, [tcx + sd * (1.05 * T.a + 6 * u), torsoBot - 0.18 * HH], [tcx + sd * 0.18 * T.a, chin + 0.03 * HH]], front: true });
    } else if (prop === "mic") { // mic hand at the mouth, the free arm flung out
      const S = sh(-sd);
      arms.push({ pts: [S, [tcx - sd * (1.3 * T.a + 18 * u), S[1] - 0.05 * HH], [tcx - sd * (1.5 * T.a + 34 * u), S[1] - 0.45 * HH - 0.1 * HH * k]], front: false });
      const S2 = sh(sd);
      arms.push({ pts: [S2, [tcx + sd * (1.1 * T.a + 8 * u), S2[1] + 0.34 * HH], [tcx + sd * 0.32 * T.a, chin + 0.06 * HH]], front: true });
    } else if (prop === "guitar") { // fretting hand out on the neck (left), strumming hand at the body (right)
      const S = sh(-1), S2 = sh(1);
      arms.push({ pts: [S, [tcx - (1.15 * T.a + 10 * u), S[1] + 0.28 * HH], [tcx - (1.25 * T.a + 30 * u), chin + 0.32 * HH]], front: true });
      arms.push({ pts: [S2, [tcx + 1.15 * T.a + 8 * u, S2[1] + 0.36 * HH], [tcx + 0.3 * T.a, torsoBot - 0.3 * HH + 6 * u * k]], front: true });
    } else if (prop === "dance") { // both arms thrown up, swaying
      const sway = (k - 0.5) * 2;
      for (const s of [-1, 1]) {
        const S = sh(s);
        arms.push({ pts: [S, [tcx + s * (1.3 * T.a + 16 * u) + sway * 8 * u, S[1] - 0.32 * HH], [tcx + s * (0.95 * T.a + 22 * u) + sway * 22 * u, crown - 0.22 * HH]], front: false });
      }
    } else if (prop === "selfie") { // phone held up high to one side, screen to the face
      arms.push(lap(-sd));
      const S = sh(sd);
      arms.push({ pts: [S, [tcx + sd * (1.3 * T.a + 22 * u), S[1] - 0.12 * HH], [tcx + sd * (1.2 * T.a + 40 * u), crown - 0.04 * HH]], front: false });
    } else if (prop === "hold") {
      arms.push(lap(-sd));
      const S = sh(sd);
      arms.push({ pts: [S, [tcx + sd * (1.1 * T.a + 12 * u), S[1] + 0.34 * HH], [tcx + sd * (1.25 * T.a + 42 * u), torsoBot - 0.16 * HH]], front: true });
    } else if (prop === "hip") {
      arms.push(hipArm(-1), hipArm(1));
    } else if (prop === "cross") { // forearms folded across the chest: each hand tucked at the opposite elbow
      for (const s of [-1, 1]) arms.push({ pts: [sh(s), [tcx + s * (1.12 * T.a + 6 * u), sh(s)[1] + 0.42 * HH], [tcx - s * (0.72 * T.a), chin + (s < 0 ? 0.4 : 0.47) * HH]], front: true });
    } else if (prop === "folder") { // the folder held flat against the chest (both hands at its lower corners) or one-handed with beads
      if (opts.beads) {
        const S2 = sh(-sd);
        arms.push({ pts: [S2, [tcx - sd * (1.12 * T.a + 6 * u), S2[1] + 0.45 * HH], [tcx - sd * (1.02 * T.a + 6 * u), torsoBot - 0.06 * HH]], front: true });
        const S = sh(sd);
        arms.push({ pts: [S, [tcx + sd * (1.15 * T.a + 8 * u), S[1] + 0.4 * HH], [tcx + sd * 0.38 * T.a, chin + 0.62 * HH]], front: true });
      } else for (const s of [-1, 1]) arms.push({ pts: [sh(s), [tcx + s * (1.1 * T.a + 6 * u), sh(s)[1] + 0.4 * HH], [tcx + s * 0.46 * T.a, chin + 0.64 * HH]], front: true });
    } else if (prop === "chalk") { // writing on a board at shoulder height to one side, the free hand on the hip
      arms.push(hipArm(-sd));
      const S = sh(sd), wig = Math.sin(k * Math.PI * 6) * 5 * u;
      arms.push({ pts: [S, [tcx + sd * (1.3 * T.a + 22 * u), S[1] + 0.32 * HH], [tcx + sd * (1.6 * T.a + 72 * u) + wig, S[1] + 0.34 * HH + wig * 0.6]], front: true });
    } else if (prop === "plug") { // the phone in the left hand at the chest, the right hand low pushing a plug in
      const S = sh(-1), S2 = sh(1);
      arms.push({ pts: [S, [tcx - (1.12 * T.a + 6 * u), S[1] + 0.38 * HH], [tcx - 0.2 * T.a, chin + 0.36 * HH]], front: true });
      arms.push({ pts: [S2, [tcx + 1.2 * T.a + 12 * u, S2[1] + 0.42 * HH], [tcx + (1.3 * T.a + 30 * u), torsoBot - 0.08 * HH + 6 * u * k]], front: true });
    } else if (prop === "phone1") {
      arms.push({ pts: hang(-sd, sd * Math.sin(two * phase)), front: false });
      const S = sh(sd), Hd2: P2 = [tcx + sd * 0.42 * T.a, chin + (0.36 - 0.1 * k) * HH];
      arms.push({ pts: [S, [tcx + sd * (1.15 * T.a + 8 * u), S[1] + 0.4 * HH], Hd2], front: true });
    } else if (prop === "drink") { // drink hand from the chest (k 0) to the mouth (k 1)
      arms.push(hipArm(-sd));
      const S = sh(sd), Hd = lerp2([tcx + sd * 0.62 * T.a, chin + 0.4 * HH], [tcx + sd * 0.34 * T.a, chin + 0.03 * HH], k);
      arms.push({ pts: [S, [tcx + sd * (1.18 * T.a + 10 * u), S[1] + 0.36 * HH - 0.08 * HH * k], Hd], front: true });
    } else if (prop === "shades") { // fingers on the sunglasses frame (wherever shadesK has them)
      arms.push(hipArm(-sd));
      const S = sh(sd), gy = hc - 0.8 * H.b + 0.8 * H.b * clamp(opts.shadesK ?? 0, 0, 1);
      arms.push({ pts: [S, [tcx + sd * (1.28 * T.a + 18 * u), S[1] + 0.06 * HH], [300 + sd * 0.86 * H.a, gy + 2 * u]], front: true });
    } else if (prop === "flip") { // hand thrown up behind the head, flicking the hair out
      arms.push(hipArm(-sd));
      const S = sh(sd);
      arms.push({ pts: [S, [tcx + sd * (1.4 * T.a + 22 * u), S[1] - 0.28 * HH], [300 + sd * 0.82 * H.a, hc - 0.55 * H.b]], front: false });
    } else if (prop === "nails") { // the backs of the hands up beside the face, fingers spread (the new nails)
      for (const s of k > 0.5 ? [-1, 1] : [sd]) arms.push({ pts: [sh(s), [tcx + s * (1.2 * T.a + 12 * u), sh(s)[1] + 0.32 * HH], [300 + s * (1.0 * H.a + 16 * u), chin - 0.12 * HH]], front: true });
      if (k <= 0.5) arms.push(hipArm(-sd));
    } else if (prop === "polish") { // the offer arm with the phone (cast places the phone card) + a bottle in the free hand
      const bt = opts.bottle;
      if (bt === undefined) arms.push(hipArm(-sd));
      else {
        const S2 = sh(-sd), Hd = lerp2([tcx - sd * 0.75 * T.a, chin + 0.42 * HH], [tcx - sd * 0.62 * T.a, chin + 0.02 * HH], clamp(bt, 0, 1));
        arms.push({ pts: [S2, [tcx - sd * (1.2 * T.a + 12 * u), S2[1] + 0.34 * HH], Hd], front: true });
      }
      const S = sh(sd), hy = S[1] - 0.04 * HH - 0.62 * HH * k, hx = tcx + sd * (1.2 * T.a + 68 * u);
      arms.push({ pts: [S, [(S[0] + hx) / 2, (S[1] + hy) / 2 + 2 * u], [hx, hy]], front: false });
    }
  }
  else if (prop === "write") { // a paper cup in the left hand, a marker in the right one writing a name on it
    const wig = Math.sin(phase * Math.PI * 2) * 4 * u;
    // cup held out to his right (screen left) at chest height so the apron badge stays visible; marker hand crosses over
    arms.push({ pts: [sh(-1), [tcx - (1.2 * T.a + 12 * u), sh(-1)[1] + 0.3 * HH], [tcx - (1.25 * T.a + 16 * u), chin + 0.3 * HH]], front: true });
    arms.push({ pts: [sh(1), [tcx + 0.2 * T.a, sh(1)[1] + 0.42 * HH], [tcx - (1.0 * T.a + 6 * u) + wig, chin + 0.24 * HH + wig * 0.5]], front: true });
  }
  else if (prop === "phone" || prop === "type" || prop === "ear" || prop === "shrug" || prop === "sign" || (prop === "lap" && wave === undefined)) {
    for (const side of [-1, 1]) {
      const S = sh(side);
      if (prop === "phone") arms.push({ pts: [S, [tcx + side * (1.05 * T.a + 4 * u), S[1] + (0.36 - 0.22 * (opts.k ?? 0)) * HH], [tcx + side * 10 * u, chin + (0.42 - 0.3 * (opts.k ?? 0)) * HH]], front: true });
      else if (prop === "type" || prop === "ear") arms.push({ pts: [S, [tcx + side * (1.08 * T.a + 5 * u), S[1] + 0.42 * HH], [tcx + side * 0.62 * T.a, torsoBot - 0.12 * HH]], front: true });
      else if (prop === "lap") arms.push({ pts: [S, [tcx + side * (1.1 * T.a + 5 * u), S[1] + 0.45 * HH], [tcx + side * 0.5 * T.a, torsoBot - 0.02 * HH]], front: true });
      else if (prop === "shrug") arms.push({ pts: [S, [tcx + side * (1.25 * T.a + 12 * u), S[1] + 0.3 * HH], [tcx + side * (1.5 * T.a + 24 * u), S[1] - 0.06 * HH]], front: false });
      else if (opts.crown !== undefined) { // both hands grip the napkin crown's sides and carry it down onto the head
        const kc = clamp(opts.crown, 0, 1), cyc = crown + 22 * u - (1 - kc) * 40 * u - 8 * u;
        arms.push({ pts: [S, [tcx + side * (1.25 * T.a + 14 * u), S[1] - 0.28 * HH], [300 + side * 0.31 * W, cyc]], front: true });
      }
      else arms.push({ pts: [S, [tcx + side * (1.2 * T.a + 12 * u), S[1] - 0.3 * HH], [tcx + side * (0.8 * T.a + 10 * u), crown - 0.04 * HH]], front: false });
    }
  } else {
    if (mode === "chair") arms.push({ pts: [sh(-1), [tcx - (1.1 * T.a + 5 * u), sh(-1)[1] + 0.45 * HH], [tcx - 0.5 * T.a, torsoBot - 0.02 * HH]], front: true });
    else arms.push({ pts: prop === "shako" ? hang(-1, 0) : hang(-1, -sw), front: false });
    if (rifle) {
      const G = lerp2(R0, R1, 0.1);
      arms.push({ pts: [sh(1), [tcx + 1.12 * T.a + 5 * u, sh(1)[1] + 0.45 * HH], G], front: false });
    } else if (wave !== undefined) {
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.1 * T.a + 10 * u + 3 * u * wave, S[1] - 0.22 * HH], [tcx + 1.18 * T.a + 16 * u + 12 * u * wave, S[1] - 0.6 * HH]], front: false });
    } else if (prop === "icecream") {
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.05 * T.a + 4 * u, S[1] + 0.45 * HH], [tcx + 0.5 * T.a, S[1] + 0.4 * HH]], front: true });
    } else if (prop === "tray") {
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.2 * T.a + 12 * u, S[1] + 0.25 * HH], [tcx + 1.35 * T.a + 16 * u, S[1] - 0.18 * HH]], front: false });
    } else if (prop === "cup" || prop === "mug") {
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.15 * T.a + 8 * u, S[1] + 0.32 * HH], [tcx + 0.42 * T.a, chin + 0.02 * HH]], front: true });
    } else if (prop === "cloth") {
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.2 * T.a + 12 * u, S[1] - 0.05 * HH], [tcx + 0.95 * T.a + 18 * u, hc - 0.2 * H.b]], front: false });
    } else if (Array.isArray(prop)) {
      const S = sh(1), k = clamp(prop[1], 0, 1);
      const E = lerp2([tcx + 1.1 * T.a + 10 * u, S[1] - 0.15 * HH], [tcx + 1.2 * T.a + 10 * u, S[1] + 0.3 * HH], k);
      const Hd = lerp2([tcx + 1.15 * T.a + 14 * u, S[1] - 0.55 * HH], [tcx + 1.45 * T.a + 22 * u, S[1] + 0.35 * HH], k);
      arms.push({ pts: [S, E, Hd], front: true });
    } else if (mode === "chair") arms.push({ pts: [sh(1), [tcx + 1.1 * T.a + 5 * u, sh(1)[1] + 0.45 * HH], [tcx + 0.5 * T.a, torsoBot - 0.02 * HH]], front: true });
    else arms.push({ pts: hang(1, sw), front: false });
  }
  // hand beats on talk accents (arm 0 / arm 1): the hand flicks up + out, the elbow follows half way
  if (opts.gest) opts.gest.forEach((gk, i) => {
    const a = arms[i];
    if (!a || !gk) return;
    const s2 = a.pts[2][0] >= tcx ? 1 : -1;
    a.pts[2] = [a.pts[2][0] + s2 * 7 * u * gk, a.pts[2][1] - 0.13 * HH * gk];
    a.pts[1] = [a.pts[1][0] + s2 * 5 * u * gk, a.pts[1][1] - 0.05 * HH * gk];
  });
  /** an OPEN cream fur coat over a plain white tee. Two big shaggy flaps hang
   *  from oversized shoulders (irregular tufts of random length on every edge, warm cream shadow, fur-strand strokes),
   *  a huge shaggy collar up to the chin, the tee down the middle; honey locks over it; a small shiny chain bag */
  const shag = (pts: P2[], k: number, closed = true) => { // jagged fur outline: a random-length tuft tip between points
    const out: P2[] = [], n = pts.length;
    for (let i = 0; i < n; i++) {
      const [x0, y0] = pts[i], [x1, y1] = pts[(i + 1) % n];
      out.push([x0, y0]);
      if (!closed && i === n - 1) break;
      const dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, nx = dy / l, ny = -dx / l;
      const r1 = rnd(seed * 7 + k, i), r2 = rnd(seed * 11 + k, i + 50);
      const len = (2 + 7 * r1 * r1) * u, t = 0.3 + 0.4 * r2;
      out.push([x0 + dx * t + nx * len + dx / l * (r2 - 0.5) * 5 * u, y0 + dy * t + ny * len + dy / l * (r1 - 0.5) * 5 * u]);
    }
    return out;
  };
  const furCoat = () => {
    const col = o.fur!, cream = "#cdb894", warm = mul(col, [0.86, 0.8, 0.72]), strand = mul(col, [0.9, 0.86, 0.8]);
    // the pure white tee (torso) down the middle + neckline, light grey shadow
    p.gradFill(tp, "#ffffff", "#e2e2e8", light);
    p.inkRing(tp, ow * 0.9, thick);
    p.arc(tcx + 2 * u * facing, chin - 0.01 * HH, 0.3 * T.a, 0.08 * HH, 15, 165, 2.6 * u);
    const top = chin - 0.05 * HH, bot = mode === "chair" ? torsoBot + 0.32 * HH : mode === "sit" ? torsoBot + 0.15 * HH : torsoBot + 0.62 * (sole - torsoBot);
    const outer = (t: number) => (t < 0.16 ? 1.45 * T.a + (1.95 - 1.45) * T.a * (t / 0.16) : 1.95 * T.a + 0.4 * T.a * ((t - 0.16) / 0.84));
    const inner = (t: number) => 0.46 * T.a + 0.4 * T.a * t;
    for (const sd of [-1, 1]) {
      const N = 22, pts: P2[] = [];
      for (let i = 0; i <= N; i++) { const t = i / N; pts.push([tcx + sd * outer(t), top + (bot - top) * t + (t === 0 ? 0.06 * HH : 0)]); }
      for (let i = 1; i < 8; i++) pts.push([tcx + sd * (outer(1) - (outer(1) - inner(1)) * i / 8), bot + (i % 2 ? 2 * u : -1 * u)]);
      for (let i = N; i >= 0; i--) { const t = i / N; pts.push([tcx + sd * inner(t), top + (bot - top) * t]); }
      const fs = opts.furSway ?? 0;   // the coat hem lags behind the body (shear growing toward the hem)
      if (fs) for (const q of pts) { const t = clamp((q[1] - top) / (bot - top), 0, 1); q[0] += fs * t * t * 18 * u; }
      const sp = shag(sd > 0 ? pts : [...pts].reverse(), sd > 0 ? 1 : 2);
      p.gradFill(sp, col, warm, light);
      p.poly(sp, null, ow * 0.8);
      // fur strands: short curved strokes in two soft tones, a warm shadow down the inner edge
      for (let j = 0; j < 16; j++) {
        const t = 0.08 + 0.86 * rnd(seed * 3 + sd, j), w = inner(t) + (outer(t) - inner(t)) * (0.15 + 0.7 * rnd(seed * 5 + sd, j));
        const x = tcx + sd * w, y = top + (bot - top) * t, a0 = 200 + 120 * rnd(seed + sd, j);
        p.arc(x, y, 4 * u + 3 * u * rnd(seed, j), 3 * u, a0, a0 + 70, 1.5 * u, j % 2 ? cream : strand);
      }
      p.stroke([[tcx + sd * (inner(0.05) + 5 * u), top + 0.12 * HH], [tcx + sd * (inner(0.95) + 6 * u), bot - 6 * u]], 3 * u, cream);
      const ie: P2[] = []; for (let i = 0; i <= 8; i++) { const t = i / 8; ie.push([tcx + sd * (inner(t) + 1.5 * u), top + 0.04 * HH + (bot - top - 0.04 * HH) * t]); }
      p.stroke(ie, 5 * u, INK); // the opening edge: a thick dark line so the open front reads from afar
    }
    // huge shaggy collar round the neck, up to the chin (the head is drawn over its middle)
    const cpts: P2[] = [];
    for (let i = 0; i <= 30; i++) { const a = Math.PI * (1 + i / 30); cpts.push([tcx + Math.cos(a) * 1.75 * T.a, chin + 0.06 * HH + Math.sin(a) * 0.2 * HH]); }
    for (let i = 0; i <= 16; i++) { const t = i / 16; cpts.push([tcx + 1.75 * T.a - 3.5 * T.a * t, chin + 0.06 * HH + 0.16 * HH * Math.sin(Math.PI * t) + 0.04 * HH]); }
    const cs = shag(cpts, 3);
    p.gradFill(cs, col, cream, light); p.poly(cs, null, ow * 0.8);
    for (let j = 0; j < 8; j++) { const x = tcx + (rnd(seed * 13, j) - 0.5) * 2.4 * T.a, y = chin + 0.02 * HH + rnd(seed * 17, j) * 0.12 * HH; p.arc(x, y, 5 * u, 3 * u, 200, 320, 1.5 * u, cream); }
    if (o.mane) for (const sd of [-1, 1]) { // glossy honey locks spilling over the coat
      const lk: P2[] = []; for (let i = 0; i <= 8; i++) { const t = i / 8; lk.push([300 + sd * (0.9 * H.a + 6 * u * t) + sd * Math.sin(t * 9) * 3 * u, hc + 0.4 * H.b + (chin + 0.42 * HH - hc - 0.4 * H.b) * t]); }
      p.stroke(lk, 20 * u, INK); p.stroke(lk, 16 * u, o.hair!); p.stroke(lk.slice(1, 6), 3 * u, mix(o.hair!, "#ffffff", 0.55));
    }
    if (o.bag && mode !== "chair" && mode !== "sit" && !opts.back) { // small shiny chain bag at the hip (gold chain from the shoulder)
      const s = -(opts.side ?? 1), bx = tcx + s * 1.05 * T.a, by = torsoBot - 0.02 * HH;
      const ch = curve([tcx - s * 0.5 * T.a, chin + 0.05 * HH], [tcx + s * 0.2 * T.a, chin + 0.6 * HH], [bx, by - 14 * u], 14);
      for (const q of ch) p.ell(q[0], q[1], 2.2 * u, 2.2 * u, "#f2c040", 1 * u);
      p.poly(rrect(bx - 17 * u, by - 14 * u, bx + 17 * u, by + 10 * u, 6 * u), o.bag, 3 * u);
      p.stroke([[bx - 17 * u, by - 4 * u], [bx + 17 * u, by - 4 * u]], 1.6 * u, mul(o.bag, [0.75, 0.75, 0.75]));
      p.stroke([[bx - 11 * u, by - 10 * u], [bx - 3 * u, by - 10 * u]], 2.4 * u, "#ffffff");
      p.ell(bx, by - 4 * u, 3 * u, 3 * u, "#f2c040", 1.2 * u);
    }
  };
  const drawArm = (a: Arm) => {
    const c = curve(a.pts[0], a.pts[1], a.pts[2]);
    if (o.fur && !opts.back) { // wide fluffy fur sleeve to just above the hand, a puffed cuff
      const sl = c.slice(0, 9);
      p.stroke(c.slice(6), 5.2 * u, INK);
      p.stroke(sl, 24 * u, INK); p.stroke(sl, 20 * u, o.fur);
      for (let j = 1; j < 8; j += 2) { const [x, y] = sl[j], r = rnd(seed * 19, j); p.stroke([[x - 9 * u, y + (r - 0.5) * 6 * u], [x - 12 * u - 4 * u * r, y - 3 * u]], 1.4 * u, INK); p.arc(x, y, 5 * u, 3 * u, 200, 320, 1.4 * u, mul(o.fur, [0.88, 0.84, 0.78])); }
      const [qx, qy] = sl[sl.length - 1], cuff: P2[] = [];
      for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; cuff.push([qx + Math.cos(a) * 12 * u, qy + Math.sin(a) * 10 * u]); }
      const cfs = shag(cuff, 9 + Math.round(qx));
      p.gradFill(cfs, o.fur, mul(o.fur, [0.88, 0.82, 0.76]), light); p.poly(cfs, null, ow * 0.75);
      p.dot(a.pts[2][0], a.pts[2][1], 5.5 * u);
      return;
    }
    p.stroke(c, 5.2 * u, armCol);
    if (o.cuffs) { p.stroke(c.slice(6, 10), 9 * u, INK); p.stroke(c.slice(6, 10), 7 * u, o.cuffs); }
    if (o.bands) o.bands.forEach((bc, j) => { const q = c[Math.max(0, c.length - 2 - j)], q2 = c[c.length - 1]; p.stroke([q, [q[0] + (q2[0] - q[0]) * 0.35, q[1] + (q2[1] - q[1]) * 0.35]], 8 * u, INK); p.stroke([q, [q[0] + (q2[0] - q[0]) * 0.35, q[1] + (q2[1] - q[1]) * 0.35]], 6 * u, bc); });
    p.dot(a.pts[2][0], a.pts[2][1], 5.5 * u);
  };
  // behind the body: rifle, sword, arms
  if (rifle) {
    p.band([R0, R1], "#7a4b2a", 5 * u, 1.5 * u, "round");
    p.band([lerp2(R0, R1, 0.6), R1], "#8d949c", 2.4 * u, 1.2 * u, "round");
  }
  if (o.sword && mode !== "sit") {
    const s0: P2 = [tcx - 0.75 * T.a, torsoBot - 0.2 * HH];
    p.band([s0, [s0[0] - Math.sin(rad(25)) * 0.8 * HH, s0[1] + Math.cos(rad(25)) * 0.8 * HH]], "#c9ccd2", 3 * u, 1.2 * u, "round");
  }
  for (const a of arms) if (!a.front) drawArm(a);
  // torso / dress: shaded fill -> clothing clipped to it -> thick-thin ink ring
  if (dress) {
    const D: Blob = { a: 0.5 * W * 0.98, b: 0.5 * ((sole - 0.35 * HH) - (chin - 0.2 * HH)), nTop: 2.0, nBot: 3.0, egg: 0.35, asym: 0.03 * facing, rot: 0, noise: 0.006, seed: seed + 9 };
    const dp = blobPts(300, sole - 0.35 * HH - D.b, D);
    p.gradFill(dp, o.dress!, mul(o.dress!, SH_CLOTH), light);
    p.inkRing(dp, ow, thick);
    const Sw: Blob = { a: 0.37 * W, b: 0.3 * HH, nTop: 2.2, nBot: 2.4, egg: 0.1, asym: 0, rot: 0, noise: 0.006, seed: seed + 8 };
    const sp = blobPts(300, chin + 0.12 * HH, Sw);
    p.gradFill(sp, o.jacket, mul(o.jacket, SH_CLOTH), light);
    p.inkRing(sp, ow * 0.9, thick);
  } else {
    if (o.fur && !opts.back) furCoat(); else p.gradFill(tp, o.jacket, mul(o.jacket, SH_CLOTH), light);
    if (opts.back) { // back view: plain back, a hood lump for hoodies
      p.inkRing(tp, ow, thick);
      if (o.hood) { const hp0 = blobPts(tcx, chin + 0.14 * HH, { a: 0.62 * T.a, b: 0.2 * HH, nTop: 2.2, nBot: 2.0, egg: 0.1, asym: 0, rot: 0, noise: 0.01, seed: seed + 3 }); p.shadedFill(hp0, o.hood, mul(o.hood, SH_CLOTH), light, T.a); p.inkRing(hp0, ow * 0.8, thick); }
    } else
    p.clip(tp, () => {
      if (o.fur) return;
      if (o.inner) { // open jacket: the inner layer (hoodie / tee) shows down the middle, lapel lines
        p.poly([[tcx - 0.42 * T.a, chin - 0.1 * HH], [tcx + 0.42 * T.a, chin - 0.1 * HH], [tcx + 0.3 * T.a, torsoBot + 0.1 * HH], [tcx - 0.3 * T.a, torsoBot + 0.1 * HH]], o.inner, 0);
        for (const sd of [-1, 1]) p.stroke([[tcx + sd * 0.42 * T.a, chin - 0.06 * HH], [tcx + sd * 0.3 * T.a, torsoBot + 0.1 * HH]], 3 * u);
        for (const sd of [-1, 1]) p.poly([[tcx + sd * 0.42 * T.a, chin - 0.08 * HH], [tcx + sd * 0.78 * T.a, chin - 0.04 * HH], [tcx + sd * 0.5 * T.a, chin + 0.2 * HH]], shade(o.jacket, 0.85), 2.2 * u);
        for (const sd of [-1, 1]) p.stroke([[tcx + sd * 0.7 * T.a, chin + 0.35 * HH], [tcx + sd * 0.95 * T.a, chin + 0.35 * HH]], 2 * u, shade(o.jacket, 0.7));
      }
      if (o.tie) { // white collar points + tie
        for (const sd of [-1, 1]) p.poly([[tcx, chin + 0.06 * HH], [tcx + sd * 0.3 * T.a, chin - 0.06 * HH], [tcx + sd * 0.22 * T.a, chin + 0.12 * HH]], "#f4f4f2", 1.8 * u);
        p.poly([[tcx - 4 * u, chin + 0.05 * HH], [tcx + 4 * u, chin + 0.05 * HH], [tcx + 7 * u, chin + 0.62 * HH], [tcx, chin + 0.72 * HH], [tcx - 7 * u, chin + 0.62 * HH]], o.tie, 1.8 * u);
      }
      if (o.lanyard) {
        p.stroke([[tcx - 0.34 * T.a, chin - 0.02 * HH], [tcx, chin + 0.42 * HH], [tcx + 0.34 * T.a, chin - 0.02 * HH]], 2.6 * u, o.lanyard);
        p.poly(rrect(tcx - 10 * u, chin + 0.42 * HH, tcx + 10 * u, chin + 0.42 * HH + 26 * u, 2 * u), "#ffffff", 1.6 * u);
        p.ell(tcx, chin + 0.42 * HH + 9 * u, 4 * u, 4 * u, "#9ab0d0", 0);
        p.stroke([[tcx - 6 * u, chin + 0.42 * HH + 19 * u], [tcx + 6 * u, chin + 0.42 * HH + 19 * u]], 1.6 * u, "#8a8a96");
      }
      if (o.belt) {
        for (const s of [-1, 1]) p.band([[tcx - s * 0.75 * T.a, chin - 0.05 * HH], [tcx + s * 0.8 * T.a, torsoBot - 0.1 * HH]], o.belt!, 5.5 * u, 1.8 * u);
        const xc = tcx + 0.025 * T.a, yc = chin - 0.05 * HH + (torsoBot - 0.1 * HH - (chin - 0.05 * HH)) * (0.75 / 1.55);
        p.poly([[xc - 3.5 * u, yc - 3.5 * u], [xc + 3.5 * u, yc - 3.5 * u], [xc + 3.5 * u, yc + 3.5 * u], [xc - 3.5 * u, yc + 3.5 * u]], "#d9dde0", 1.5 * u);
      }
      if (o.sash) p.band([[tcx - 1.3 * T.a, torsoBot - 0.32 * HH], [tcx + 1.3 * T.a, torsoBot - 0.32 * HH]], o.sash, 0.13 * HH, 1.8 * u);
      if (o.stripes) for (let x = tcx - 1.2 * T.a; x < tcx + 1.2 * T.a; x += 15 * u) p.stroke([[x, chin - 0.3 * HH], [x, torsoBot + 0.1 * HH]], 4.5 * u, o.stripes);
      if (o.vest) for (const s of [-1, 1]) {
        p.poly([[tcx + s * 2 * u, chin + 0.42 * HH], [tcx + s * 0.32 * T.a, chin - 0.1 * HH], [tcx + s * 1.3 * T.a, chin - 0.1 * HH], [tcx + s * 1.3 * T.a, torsoBot + 0.1 * HH], [tcx + s * 2 * u, torsoBot + 0.1 * HH]], o.vest, 2.4 * u);
      }
      if (o.apron) {
        const ax0 = tcx - 0.78 * T.a, ax1 = tcx + 0.78 * T.a, ay0 = chin + 0.14 * HH;
        p.poly([[ax0 + 6 * u, ay0], [ax1 - 6 * u, ay0], [ax1, ay0 + 0.25 * HH], [ax1 + 4 * u, torsoBot + 0.2 * HH], [ax0 - 4 * u, torsoBot + 0.2 * HH], [ax0, ay0 + 0.25 * HH]], o.apron, 2.6 * u);
        for (const sd of [-1, 1]) p.stroke([[tcx + sd * 0.55 * T.a, ay0], [tcx + sd * 0.42 * T.a, chin - 0.06 * HH]], 4 * u, o.apron);
        // badge high on the bib (above the counter line): logo + KOSE KAFE
        const by = ay0 + 0.07 * HH;
        p.ell(tcx, by, 8 * u, 8 * u, "#fff1dc", 1.4 * u);
        p.poly([[tcx - 3.8 * u, by - 1.5 * u], [tcx + 3.8 * u, by - 1.5 * u], [tcx + 2.8 * u, by + 3.8 * u], [tcx - 2.8 * u, by + 3.8 * u]], o.apronInk ?? o.apron, 0);
        const g = p.g, [l1, l2] = o.apronText ?? ["KÖŞE", "KAFE"]; g.save(); g.fillStyle = "#fff1dc"; g.textAlign = "center"; g.textBaseline = "middle";
        g.font = `900 ${6.6 * u}px "Montserrat"`; { const [ax, ay] = p.P(tcx, by + 13.5 * u); g.fillText(l1, ax, ay); } { const [ax, ay] = p.P(tcx, by + 20.5 * u); g.fillText(l2, ax, ay); } g.restore();
      }
      if (o.chest) { // sweatshirt: ribbed collar + white letters across the chest
        p.arc(tcx + 2 * u * facing, chin - 0.02 * HH, 0.42 * T.a, 0.12 * HH, 15, 165, 3 * u);
        const g = p.g; g.save(); g.fillStyle = "#ffffff"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = `900 ${13 * u}px "Montserrat"`;
        const [ax, ay] = p.P(tcx + 2 * u * facing, chin + 0.36 * HH); g.fillText(o.chest, ax, ay); g.restore();
        return;
      }
      if (o.tee) { p.arc(tcx + 2 * u * facing, chin - 0.02 * HH, 0.42 * T.a, 0.12 * HH, 15, 165, 3 * u); return; }
      if (o.tie) return;
      for (let i = 0; i < 4; i++) {
        const y = chin + 0.12 * HH + i * 0.2 * HH;
        if (o.sash && Math.abs(y - (torsoBot - 0.32 * HH)) < 0.08 * HH) continue;
        p.dot(tcx + 2 * u * facing, y, 2.2 * u + 0.8 * u, INK); p.dot(tcx + 2 * u * facing, y, 2.2 * u, o.buttons ?? shade(o.jacket, 0.7));
      }
    });
    if (o.sash) { const s = facing || 1; p.poly([[tcx + s * 0.55 * T.a, torsoBot - 0.3 * HH], [tcx + s * 0.75 * T.a, torsoBot + 0.05 * HH], [tcx + s * 0.45 * T.a, torsoBot + 0.02 * HH]], o.sash, 1.6 * u); }
    if (!opts.back && !o.fur) p.inkRing(tp, ow, thick);
    if (o.leather && !opts.back) { // glossy leather: the zip line + soft highlights on the chest
      p.stroke([[tcx + 0.3 * T.a, chin + 0.02 * HH], [tcx + 0.26 * T.a, torsoBot - 0.04 * HH]], 1.6 * u, "#d8c8a8");
      for (const sd of [-1, 1]) p.stroke([[tcx + sd * 0.62 * T.a, chin + 0.22 * HH], [tcx + sd * 0.7 * T.a, chin + 0.46 * HH]], 3 * u, mix(o.jacket, "#ffffff", 0.35));
    }
    if (o.chain && !opts.back) { // a chunky curb chain hanging on the chest + a small pendant
      const ch = curve([tcx - 0.4 * T.a, chin + 0.02 * HH], [tcx + 2 * u * facing, chin + 0.36 * HH], [tcx + 0.4 * T.a, chin + 0.02 * HH], 14);
      p.stroke(ch, 5.2 * u, INK);
      for (const q of ch) p.ell(q[0], q[1], 2.6 * u, 2.2 * u, o.chain, 0);
      for (let i = 0; i < ch.length; i += 2) p.dot(ch[i][0] - 0.8 * u, ch[i][1] - 0.8 * u, 0.9 * u, "#fff6d0");
      const mid = ch[7]; p.poly([[mid[0] - 5 * u, mid[1] + 1 * u], [mid[0] + 5 * u, mid[1] + 1 * u], [mid[0], mid[1] + 11 * u]], o.chain, 1.6 * u);
    }
    if (o.gown && !opts.back) { // dressing gown: a darker shawl collar crossing at the chest + a tied belt
      for (const sd of [-1, 1]) p.poly([[tcx + sd * 0.5 * T.a, chin - 0.04 * HH], [tcx + sd * 0.16 * T.a, chin - 0.06 * HH], [tcx - sd * 0.1 * T.a, chin + 0.46 * HH], [tcx + sd * 0.12 * T.a, chin + 0.5 * HH]], shade(o.gown, 0.82), 2.2 * u);
      p.band([[tcx - 0.95 * T.a, torsoBot - 0.34 * HH], [tcx + 0.95 * T.a, torsoBot - 0.34 * HH]], shade(o.gown, 0.78), 8 * u, 2 * u);
      p.stroke([[tcx + 0.2 * T.a, torsoBot - 0.34 * HH], [tcx + 0.3 * T.a, torsoBot - 0.1 * HH]], 4 * u, shade(o.gown, 0.78));
    }
    if (o.waist) { // short bar apron tied at the waist, down over the thighs (front and back views)
      const y0 = torsoBot - 0.16 * HH, y1 = torsoBot + 0.36 * HH, x0 = tcx - 0.88 * T.a, x1 = tcx + 0.88 * T.a;
      if (!opts.back) {
        p.poly([[x0, y0], [x1, y0], [x1 + 3 * u, y1], [x0 - 3 * u, y1]], o.waist, 2.6 * u);
        p.band([[x0 - 2 * u, y0 + 2 * u], [x1 + 2 * u, y0 + 2 * u]], shade(o.waist, 0.8), 5 * u, 1.6 * u);
        p.poly(rrect(tcx - 0.42 * T.a, y0 + 0.14 * HH, tcx + 0.42 * T.a, y0 + 0.3 * HH, 2 * u), shade(o.waist, 0.86), 1.6 * u); // the pocket
        p.stroke([[tcx, y0 + 0.14 * HH], [tcx, y0 + 0.3 * HH]], 1.4 * u, INK);
      } else {
        p.band([[x0 - 2 * u, y0 + 2 * u], [x1 + 2 * u, y0 + 2 * u]], o.waist, 5 * u, 1.6 * u);
        for (const sd of [-1, 1]) p.stroke([[tcx + sd * 2 * u, y0 + 2 * u], [tcx + sd * 8 * u, y0 + 0.16 * HH]], 3.2 * u, o.waist);
      }
    }
    if (o.rag) { // a bar towel thrown over the left shoulder: front flap down the chest (back flap in the back view)
      const s = opts.back ? 1 : -1, rx = tcx + s * 0.6 * T.a;
      p.poly([[rx - 9 * u, chin - 0.02 * HH], [rx + 9 * u, chin - 0.03 * HH], [rx + 11 * u, chin + 0.5 * HH], [rx - 9 * u, chin + 0.52 * HH]], o.rag, 2.2 * u);
      for (const k of [0.36, 0.44]) p.stroke([[rx - 8 * u, chin + k * HH], [rx + 10 * u, chin + k * HH - 1 * u]], 2.2 * u, shade(o.rag, 0.7));
    }
    if (o.hood && !opts.back) { // hood folded behind the neck + drawstrings
      p.ell(tcx, chin + 0.02 * HH, 0.6 * T.a, 0.09 * HH, shade(o.hood, 0.85), ow * 0.7, 180, 360);
      for (const sd of [-1, 1]) p.stroke([[tcx + sd * 7 * u, chin + 0.06 * HH], [tcx + sd * 8 * u, chin + 0.4 * HH]], 2.2 * u, "#f4f1ea");
    }
    if (o.headphones && !opts.back) { // headphones resting round the neck
      p.arc(tcx, chin + 0.04 * HH, 0.62 * T.a, 0.16 * HH, 10, 170, 5 * u, shade(o.headphones, 0.8));
      for (const sd of [-1, 1]) { p.ell(tcx + sd * 0.62 * T.a, chin + 0.06 * HH, 11 * u, 13 * u, o.headphones, 2.8 * u); p.ell(tcx + sd * 0.62 * T.a, chin + 0.06 * HH, 5 * u, 6 * u, shade(o.headphones, 0.7), 0); }
    }
    if (o.scarf) { // knitted striped scarf wrapped round the neck, one end hanging down the chest
      const [c0, c1] = o.scarf, s = facing > 0 ? -1 : 1;
      if (!opts.back) {
        const hang: P2[] = [[tcx + s * 0.16 * T.a, chin + 0.08 * HH], [tcx + s * 0.46 * T.a, chin + 0.06 * HH], [tcx + s * 0.5 * T.a, chin + 0.62 * HH], [tcx + s * 0.2 * T.a, chin + 0.64 * HH]];
        p.poly(hang, c0, 2.4 * u);
        for (let i = 1; i < 4; i++) { const t = 0.12 + i * 0.13; p.stroke([[tcx + s * (0.18 + 0.01 * i) * T.a, chin + (0.07 + t) * HH], [tcx + s * (0.47 + 0.008 * i) * T.a, chin + (0.06 + t) * HH]], 3.6 * u, c1); }
        for (let i = 0; i < 5; i++) { const x = tcx + s * (0.22 + i * 0.065) * T.a; p.stroke([[x, chin + 0.64 * HH], [x, chin + 0.71 * HH]], 2.4 * u, c0); }
      }
      p.poly(rrect(tcx - 0.66 * T.a, chin - 0.06 * HH, tcx + 0.66 * T.a, chin + 0.14 * HH, 8 * u), c0, 2.6 * u);
      for (let i = -2; i <= 2; i++) p.stroke([[tcx + i * 0.24 * T.a, chin - 0.04 * HH], [tcx + i * 0.24 * T.a + 2 * u, chin + 0.12 * HH]], 3.4 * u, c1);
    }
  }
  if (o.backpack) { // backpack (back view: the bag over the back; front: the two straps)
    if (opts.back) {
      p.poly(rrect(tcx - 0.78 * T.a, chin + 0.12 * HH, tcx + 0.78 * T.a, torsoBot - 0.06 * HH, 12 * u), o.backpack, ow * 0.9);
      p.poly(rrect(tcx - 0.55 * T.a, torsoBot - 0.5 * HH, tcx + 0.55 * T.a, torsoBot - 0.14 * HH, 7 * u), shade(o.backpack, 0.85), 2.4 * u);
      p.stroke([[tcx - 0.4 * T.a, chin + 0.3 * HH], [tcx + 0.4 * T.a, chin + 0.3 * HH]], 2 * u, shade(o.backpack, 0.6));
    } else if (mode !== "chair" && mode !== "sit") for (const sd of [-1, 1]) p.band([[tcx + sd * 0.62 * T.a, chin + 0.02 * HH], [tcx + sd * 0.7 * T.a, chin + 0.62 * HH]], o.backpack, 7 * u, 1.6 * u);
  }
  if (((o.bag && !o.fur) || o.tote) && !opts.back) { // crossbody bag (strap across the chest) / canvas tote on the shoulder
    if (o.bag) {
      const s = facing >= 0 ? 1 : -1, bx = tcx + s * 0.78 * T.a, by = torsoBot - 0.16 * HH;
      p.stroke([[tcx - s * 0.62 * T.a, chin + 0.05 * HH], [bx - s * 6 * u, by - 10 * u]], 3.2 * u, INK);
      p.stroke([[tcx - s * 0.62 * T.a, chin + 0.05 * HH], [bx - s * 6 * u, by - 10 * u]], 1.6 * u, "#e8c860");
      p.poly(rrect(bx - 15 * u, by - 11 * u, bx + 15 * u, by + 11 * u, 5 * u), o.bag, 2.6 * u);
      p.stroke([[bx - 15 * u, by - 3 * u], [bx + 15 * u, by - 3 * u]], 1.8 * u, shade(o.bag, 0.75));
      p.dot(bx, by - 1 * u, 2.6 * u, "#f2d060");
    }
    if (o.tote && mode !== "chair" && mode !== "sit") {
      const s = facing > 0 ? -1 : 1, tx = tcx + s * (1.0 * T.a + 6 * u), ty = torsoBot - 0.1 * HH;
      p.stroke([[tcx + s * 0.55 * T.a, chin + 0.04 * HH], [tx - s * 4 * u, ty - 22 * u]], 3 * u, shade(o.tote, 0.8));
      if (o.camo) { // a fat camouflage duffel on the shoulder strap (rounded barrel, end caps, blotches)
        const bw = 30 * u, bh = 19 * u, by = ty + 2 * u;
        p.poly(rrect(tx - bw, by - bh, tx + bw, by + bh, bh * 0.9), o.tote, 2.6 * u);
        const bl: [number, number, number, string][] = [[-16, -6, 9, "#4a5230"], [6, 4, 10, "#8a7a4a"], [18, -8, 7, "#3a3424"], [-4, 10, 8, "#5a6a3a"], [-22, 8, 6, "#8a7a4a"], [12, -12, 6, "#4a5230"]];
        for (const [dx, dy, r, c] of bl) p.ell(tx + dx * u, by + dy * u, r * u, r * 0.7 * u, c, 0);
        p.poly(rrect(tx - bw, by - bh, tx + bw, by + bh, bh * 0.9), null, 2.6 * u);
        for (const s2 of [-1, 1]) p.ell(tx + s2 * (bw - 5 * u), by, 4 * u, bh * 0.8, shade(o.tote, 0.7), 1.6 * u);
        p.stroke([[tx - bw * 0.6, by - bh * 0.15], [tx + bw * 0.6, by - bh * 0.15]], 1.6 * u, "#2a2a1e");
      } else p.poly([[tx - 17 * u, ty - 22 * u], [tx + 17 * u, ty - 22 * u], [tx + 19 * u, ty + 18 * u], [tx - 19 * u, ty + 18 * u]], o.tote, 2.4 * u);
      if (o.camo) { /* drawn above */ } else if (o.azulejo) { // blue-white azulejo tiles (2 x 2) printed on the tote
        for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
          const cx2 = tx - 8 * u + i * 16 * u, cy2 = ty - 10 * u + j * 16 * u;
          p.poly([[cx2 - 7 * u, cy2 - 7 * u], [cx2 + 7 * u, cy2 - 7 * u], [cx2 + 7 * u, cy2 + 7 * u], [cx2 - 7 * u, cy2 + 7 * u]], "#f6f8ff", 0.8 * u);
          p.ell(cx2, cy2, 4.4 * u, 4.4 * u, "#2a5ab8", 0); p.ell(cx2, cy2, 1.8 * u, 1.8 * u, "#f2c230", 0);
          for (const [dx, dy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) p.ell(cx2 + dx * 6 * u, cy2 + dy * 6 * u, 2 * u, 2 * u, "#2a5ab8", 0);
        }
      } else p.ell(tx, ty - 2 * u, 7 * u, 7 * u, "#e8604a", 1.4 * u);
    }
  }
  if (o.lap === "burger") { // kraft burger box open on the lap, the burger inside
    const bx = tcx, by = torsoBot - 0.02 * HH, bw = 0.95 * T.a, bh = 0.22 * HH;
    p.poly([[bx - bw, by - bh * 0.2], [bx + bw, by - bh * 0.2], [bx + bw * 0.92, by + bh], [bx - bw * 0.92, by + bh]], "#c98a4a", 2.6 * u);
    p.ell(bx, by - bh * 0.25, bw * 0.62, bh * 0.38, "#e8a040", 2.4 * u, 180, 360);
    p.poly([[bx - bw * 0.66, by - bh * 0.25], [bx + bw * 0.66, by - bh * 0.25], [bx + bw * 0.6, by - bh * 0.05], [bx - bw * 0.6, by - bh * 0.05]], "#5a2e1a", 2 * u);
    p.stroke([[bx - bw * 0.62, by - bh * 0.32], [bx + bw * 0.62, by - bh * 0.32]], 2.6 * u, "#5ab04a");
    p.poly([[bx - bw, by - bh * 0.2], [bx + bw, by - bh * 0.2], [bx + bw * 1.08, by - bh * 0.95], [bx - bw * 1.08, by - bh * 0.95]], "#d89a5a", 2.6 * u);
  }
  // in front of the body: hands holding props (the props are drawn after the head, over long hair)
  const isNew = typeof prop === "string" && NEWP.includes(prop);
  // long hair falls over the chest: old-style front props (phone, type, lap, ...) are then drawn after the head
  const oldFront = () => { for (const a of arms) if (a.front && !isNew) {
    drawArm(a);
    const [hx, hy] = a.pts[2];
    if (prop === "icecream") {
      p.poly([[hx - 8 * u, hy - 12 * u], [hx + 8 * u, hy - 12 * u], [hx, hy + 7 * u]], "#e0a35a", 1.8 * u);
      p.ell(hx, hy - 19 * u, 11 * u, 10 * u, "#f7c6d9", 2.2 * u);
      p.dot(hx, hy, 5.5 * u);
    } else if (prop === "phone" && hx > 300) {
      p.poly(rrect(300 - 13 * u, hy - 30 * u, 300 + 13 * u, hy + 12 * u, 4 * u), "#2b2d36", 2.5 * u);
      p.dot(300 - 6 * u, hy - 23 * u, 2.2 * u, "#8d949c");
      p.dot(300 - 11 * u, hy - 2 * u, 5.5 * u); p.dot(300 + 11 * u, hy - 2 * u, 5.5 * u);
    } else if (Array.isArray(prop)) {
      const ang = rad(-70 + 105 * clamp(prop[1], 0, 1));
      const Rh = (pts: P2[]) => rotPts(pts, ang, hx, hy);
      p.band(Rh([[hx, hy + 12 * u], [hx, hy - 44 * u]]), "#8a5a34", 5 * u, 1.5 * u, "round");
      p.poly(Rh([[hx - 12 * u, hy - 58 * u], [hx + 20 * u, hy - 58 * u], [hx + 20 * u, hy - 42 * u], [hx - 12 * u, hy - 42 * u]]), "#7d848c", 2.2 * u);
      p.dot(hx, hy, 5.5 * u);
    }
  } };
  const lateFront = o.hat === "hair" && !!o.long && !opts.back;
  if (!lateFront) oldFront();
  if (prop === "shako") { // carried by the left hand
    const [hx, hy] = arms[0].pts[2];
    p.poly([[hx - 14 * u, hy + 3 * u], [hx + 14 * u, hy + 3 * u], [hx + 16 * u, hy + 30 * u], [hx - 16 * u, hy + 30 * u]], "#3a3d47", 2.2 * u);
    p.ell(hx, hy + 31 * u, 3.5 * u, 3.5 * u, "#2b7a4b", 1.5 * u);
    p.dot(hx, hy, 5.5 * u);
  }
  const newProps = () => {
    if (!isNew) return;
    if (prop === "guitar") { // body at the right hip, neck up across the chest to the left
      const bx = tcx + 0.28 * T.a, by = torsoBot - 0.24 * HH, ang = rad(-28);
      const nx = tcx - (1.45 * T.a + 34 * u), ny = chin + 0.22 * HH;
      p.band([[bx, by], [nx, ny]], "#5a3a22", 8 * u, 1.6 * u, "round");
      for (let i = 1; i < 5; i++) p.stroke([[bx + (nx - bx) * (0.45 + i * 0.1), by + (ny - by) * (0.45 + i * 0.1) - 4 * u], [bx + (nx - bx) * (0.45 + i * 0.1), by + (ny - by) * (0.45 + i * 0.1) + 4 * u]], 1 * u, "#d8c070");
      p.poly(rrect(nx - 10 * u, ny - 7 * u, nx + 6 * u, ny + 7 * u, 3 * u), "#3a2616", 1.6 * u);
      p.ell(bx + 8 * u, by + 10 * u, 30 * u, 26 * u, "#d8803a", 3 * u, 0, 360, (ang * 180) / Math.PI);
      p.ell(bx - 14 * u, by - 2 * u, 22 * u, 19 * u, "#d8803a", 3 * u, 0, 360, (ang * 180) / Math.PI);
      p.ell(bx - 3 * u, by + 3 * u, 7 * u, 7 * u, "#3a2616", 0);
      p.stroke([[bx + 18 * u, by + 14 * u], [bx - 30 * u, by - 10 * u]], 1 * u, "#f4f0e0");
    }
    for (const a of arms) if (a.front) drawArm(a);
    const g = p.g, sd = opts.side ?? 1;
    const hand = (i: number) => arms[i].pts[2];
    if (prop === "chips") { // crinkly bag on the lap, a chip in the raised hand
      const [bx, by] = hand(0);
      p.poly([[bx - 20 * u, by - 34 * u], [bx + 22 * u, by - 36 * u], [bx + 24 * u, by + 14 * u], [bx - 22 * u, by + 16 * u]], "#e8402e", 2.4 * u);
      p.poly([[bx - 20 * u, by - 34 * u], [bx + 22 * u, by - 36 * u], [bx + 20 * u, by - 28 * u], [bx - 18 * u, by - 26 * u]], "#c82e20", 1.6 * u);
      p.ell(bx + 1 * u, by - 8 * u, 11 * u, 10 * u, "#f2c040", 1.6 * u);
      p.dot(bx, by, 5.5 * u);
      const [cx2, cy2] = hand(1);
      p.ell(cx2 - 6 * u, cy2 - 8 * u, 7 * u, 5 * u, "#f2c040", 1.6 * u, 0, 360, -20);
    } else if (prop === "cross") { // the fists over the forearms
      for (const i of [0, 1]) { const [hx, hy] = hand(i); p.dot(hx, hy, 6 * u); }
    } else if (prop === "folder") {
      const two = !opts.beads, fx = two ? tcx : hand(1)[0] - sd * 6 * u, fy = two ? chin + 0.5 * HH : hand(1)[1] - 14 * u;
      const fw = 0.62 * T.a + 6 * u, fh = 0.3 * HH;
      p.poly(rrect(fx - fw, fy - fh, fx + fw, fy + fh, 3 * u), "#d8b878", 2.6 * u);              // the manila folder
      p.poly(rrect(fx - fw + 5 * u, fy - fh + 6 * u, fx + fw - 4 * u, fy + fh - 4 * u, 2 * u), "#fbf8ee", 1.6 * u); // the sheet
      const lines = (opts.doc ?? "").split("|").filter(Boolean);
      g.save(); g.fillStyle = "#1e1a2a"; g.textAlign = "center"; g.textBaseline = "middle";
      lines.forEach((ln, i) => { const sz = 10.5 * u; g.font = `900 ${sz}px "Montserrat"`; const [ax, ay] = p.P(fx, fy - (lines.length - 1) * 7 * u + i * 14 * u); const mw = g.measureText(ln).width, maxW = (2 * fw - 14 * u) * (p.P(1, 0)[0] - p.P(0, 0)[0]); g.save(); g.translate(ax, ay); if (mw > maxW) g.scale(maxW / mw, 1); g.fillText(ln, 0, 0); g.restore(); });
      g.restore();
      if (!lines.length) for (let i = 0; i < 4; i++) p.stroke([[fx - fw + 12 * u, fy - fh + 16 * u + i * 10 * u], [fx + fw - 14 * u - (i % 2) * 10 * u, fy - fh + 16 * u + i * 10 * u]], 1.6 * u, "#9a96a8");
      for (const i of two ? [0, 1] : [1]) { const [hx, hy] = hand(i); p.dot(hx, hy, 5.5 * u); }
      if (opts.beads) { // prayer beads hanging from the low hand: a loop of amber beads + a tassel
        const [hx, hy] = hand(0);
        for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2; p.ell(hx + Math.sin(a) * 7 * u, hy + 14 * u + (1 - Math.cos(a)) * 12 * u, 2.6 * u, 2.6 * u, "#b8641e", 0.9 * u); }
        p.stroke([[hx, hy + 38 * u], [hx, hy + 48 * u]], 2.4 * u, "#7a2a1a");
        p.dot(hx, hy, 5.5 * u);
      }
    } else if (prop === "chalk") { // a stick of white chalk in the writing hand
      const [hx, hy] = hand(1);
      p.stroke([[hx - sd * 2 * u, hy + 2 * u], [hx + sd * 9 * u, hy - 8 * u]], 4.2 * u, "#f8f6ee"); p.dot(hx, hy, 5.5 * u);
    } else if (prop === "plug") { // phone (screen out, a glowing bar) in the left hand, a white plug + cable in the right
      const [px, py] = hand(0), [qx, qy] = hand(1);
      p.poly(rrect(px - 12 * u, py - 30 * u, px + 12 * u, py + 10 * u, 4 * u), "#2b2d36", 2.4 * u);
      p.poly(rrect(px - 9 * u, py - 26 * u, px + 9 * u, py + 6 * u, 2 * u), "#9ad0ff", 0);
      p.stroke([[px - 5 * u, py - 6 * u], [px + 5 * u, py - 6 * u]], 1.6 * u, "#ffffff");
      p.stroke(curve([px, py + 10 * u], [(px + qx) / 2, Math.max(py, qy) + 30 * u], [qx, qy + 4 * u]), 2.2 * u, "#f4f1ea");
      p.poly(rrect(qx - 5 * u, qy - 2 * u, qx + 5 * u, qy + 12 * u, 1.5 * u), "#f4f1ea", 1.6 * u);
      p.dot(px, py, 5.5 * u); p.dot(qx, qy, 5.5 * u);
    } else if (prop === "offer") { // the hand at the end of the stretched arm (the phone itself is a 3D card, cast.ts)
      const [hx, hy] = hand(1);
      p.dot(hx, hy, 6.5 * u);
    } else if (prop === "frame") { // two L's: bottom-left and top-right corners of a frame around the face
      const [lx, ly] = hand(0), [rx, ry] = hand(1);
      p.stroke([[lx, ly], [lx, ly - 30 * u]], 4.4 * u); p.stroke([[lx, ly], [lx + 26 * u, ly]], 4.4 * u);
      p.stroke([[rx, ry], [rx, ry + 30 * u]], 4.4 * u); p.stroke([[rx, ry], [rx - 26 * u, ry]], 4.4 * u);
      p.dot(lx, ly, 5.5 * u); p.dot(rx, ry, 5.5 * u);
    } else if (prop === "point") {
      const [hx, hy] = hand(1), [ax, ay] = arms[1].pts[1], d = Math.hypot(hx - ax, hy - ay) || 1;
      p.stroke([[hx, hy], [hx + ((hx - ax) / d) * 24 * u, hy + ((hy - ay) / d) * 24 * u]], 4.2 * u);
      p.dot(hx, hy, 5.5 * u);
    } else if (prop === "envelope" && opts.card === "postcard") { // the Lisbon postcard held up beside the face
      const [hx, hy] = hand(1), ex = hx, ey = hy - 44 * u, w2 = 58 * u, h2 = 40 * u;
      p.poly(rrect(ex - w2, ey - h2, ex + w2, ey + h2, 3 * u), "#fbf6ea", 2.6 * u);
      p.poly(rrect(ex - w2 + 5 * u, ey - h2 + 5 * u, ex + w2 - 5 * u, ey + h2 - 5 * u, 2 * u), "#8ec8f0", 0);
      for (let i = 0; i < 6; i++) { const tx = ex - w2 + 8 * u + i * 13.5 * u; p.poly([[tx, ey + 2 * u], [tx + 12 * u, ey + 2 * u], [tx + 12 * u, ey + h2 - 6 * u], [tx, ey + h2 - 6 * u]], "#f6f8ff", 0.6 * u); p.ell(tx + 6 * u, ey + 9 * u, 3.4 * u, 3.4 * u, "#2a5ab8", 0); p.ell(tx + 6 * u, ey + 18 * u, 3.4 * u, 3.4 * u, "#2a5ab8", 0); }
      p.poly(rrect(ex - 26 * u, ey - 14 * u, ex + 22 * u, ey + 12 * u, 4 * u), "#f2c230", 2.2 * u);
      for (let i = 0; i < 3; i++) p.poly(rrect(ex - 21 * u + i * 14 * u, ey - 9 * u, ex - 11 * u + i * 14 * u, ey - 1 * u, 1.5 * u), "#cfe8ff", 1.2 * u);
      p.stroke([[ex - 24 * u, ey + 4 * u], [ex + 20 * u, ey + 4 * u]], 2 * u, "#c8443a");
      p.stroke([[ex - 4 * u, ey - 14 * u], [ex + 6 * u, ey - 26 * u]], 1.6 * u);
      for (const dx of [-16, 12]) p.ell(ex + dx * u, ey + 13 * u, 4 * u, 4 * u, "#2a2a33", 1.2 * u);
      p.dot(hx, hy, 5.5 * u);
    } else if (prop === "envelope") {
      const [hx, hy] = hand(1), ex = hx, ey = hy - 26 * u;
      p.poly(rrect(ex - 40 * u, ey - 26 * u, ex + 40 * u, ey + 26 * u, 3 * u), "#f6ead2", 2.6 * u);
      p.stroke([[ex - 38 * u, ey - 24 * u], [ex, ey + 2 * u], [ex + 38 * u, ey - 24 * u]], 2 * u, "#b89a6a");
      g.save(); g.fillStyle = "#c8283a"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = `900 ${12.5 * u}px "Montserrat"`;
      const [tx, ty] = p.P(ex, ey + 13 * u); g.fillText("İLK MAAŞ", tx, ty); g.restore();
      p.dot(hx, hy, 5.5 * u);
    } else if (prop === "fork") {
      const [hx, hy] = hand(1);
      p.band([[hx + 2 * u, hy + 6 * u], [hx - 10 * u, hy - 26 * u]], "#c8ccd4", 2.4 * u, 0.9 * u, "round");
      for (const d of [-3, 0, 3]) p.stroke([[hx - 10 * u + d * u, hy - 26 * u], [hx - 12 * u + d * u, hy - 36 * u]], 1.4 * u, "#9aa0a8");
      if ((opts.k ?? 0) > 0.1) p.poly([[hx - 18 * u, hy - 36 * u], [hx - 4 * u, hy - 38 * u], [hx - 8 * u, hy - 46 * u]], "#e8b070", 1.6 * u);
      p.dot(hx, hy, 5.5 * u);
    } else if (prop === "carry") { // cardboard carrier with four cups, held at the chest
      const [lx, ly] = hand(0), [rx] = hand(1), cy2 = ly;
      for (let i = 0; i < 4; i++) {
        const x = lx + ((rx - lx) * (i + 0.5)) / 4;
        p.poly([[x - 11 * u, cy2 - 32 * u], [x + 11 * u, cy2 - 32 * u], [x + 9 * u, cy2], [x - 9 * u, cy2]], "#f8f3ea", 2 * u);
        p.poly([[x - 13 * u, cy2 - 36 * u], [x + 13 * u, cy2 - 36 * u], [x + 12 * u, cy2 - 31 * u], [x - 12 * u, cy2 - 31 * u]], "#27386a", 1.8 * u);
      }
      p.poly(rrect(lx - 8 * u, cy2 - 8 * u, rx + 8 * u, cy2 + 6 * u, 3 * u), "#c99a62", 2.2 * u);
      p.dot(lx, ly, 5.5 * u); p.dot(rx, ly, 5.5 * u);
    } else if (prop === "chin") {
      const [hx, hy] = hand(1);
      p.dot(hx, hy, 6 * u);
    } else if (prop === "phone1") { // phone in the hand, screen toward the face (a soft glow on its top edge)
      const [hx, hy] = hand(1), s2 = sd;
      p.poly(rotPts(rrect(hx - 12 * u, hy - 34 * u, hx + 12 * u, hy + 6 * u, 4 * u), rad(-12 * s2), hx, hy), "#2b2d36", 2.4 * u);
      p.stroke(rotPts([[hx - 8 * u, hy - 31 * u], [hx + 8 * u, hy - 31 * u]], rad(-12 * s2), hx, hy), 2 * u, "#9ab8ff");
      p.dot(hx, hy, 5.5 * u);
    } else if (prop === "mic" && opts.spoon) { // wooden spoon held like a microphone: bowl up at the mouth
      const [hx, hy] = hand(1);
      p.band([[hx + sd * 2 * u, hy + 18 * u], [hx - sd * 6 * u, hy - 20 * u]], "#c8925a", 4.4 * u, 1.4 * u, "round");
      p.ell(hx - sd * 8 * u, hy - 30 * u, 8 * u, 12 * u, "#dba56a", 2.4 * u, 0, 360, -sd * 12);
      p.ell(hx - sd * 9 * u, hy - 32 * u, 4 * u, 6 * u, "#c08850", 0, 0, 360, -sd * 12);
      p.dot(hx, hy, 5.5 * u);
      p.dot(...hand(0), 5.5 * u);
    } else if (prop === "mic") {
      const [hx, hy] = hand(1);
      p.band([[hx, hy + 8 * u], [hx - sd * 6 * u, hy - 14 * u]], "#2a2a33", 5 * u, 1.2 * u, "round");
      p.ell(hx - sd * 8 * u, hy - 20 * u, 8 * u, 8 * u, "#b8bcc6", 2.4 * u);
      for (const d of [-3, 0, 3]) p.stroke([[hx - sd * 8 * u - 6 * u, hy - 20 * u + d * u], [hx - sd * 8 * u + 6 * u, hy - 20 * u + d * u]], 1 * u, "#6a6e78");
      p.dot(hx, hy, 5.5 * u);
      p.dot(...hand(0), 5.5 * u);
    } else if (prop === "dance") {
      p.dot(...hand(0), 6 * u); p.dot(...hand(1), 6 * u);
    } else if (prop === "selfie") {
      const [hx, hy] = hand(1);
      p.poly(rrect(hx - 12 * u, hy - 34 * u, hx + 12 * u, hy + 8 * u, 4 * u), "#2b2d36", 2.4 * u);
      p.ell(hx - 5 * u, hy - 27 * u, 3 * u, 3 * u, "#7084b0", 1.2 * u);
      p.dot(hx, hy, 5.5 * u);
    } else if (prop === "drink") {
      const [hx, hy] = hand(1);
      if (opts.drink === "sise") { // a green bottle held by the neck, plain cream label
        p.poly([[hx - 5 * u, hy - 26 * u], [hx + 5 * u, hy - 26 * u], [hx + 5 * u, hy + 2 * u], [hx + 13 * u, hy + 14 * u], [hx + 13 * u, hy + 52 * u], [hx - 13 * u, hy + 52 * u], [hx - 13 * u, hy + 14 * u], [hx - 5 * u, hy + 2 * u]], "#2f7a4a", 2.6 * u);
        p.poly([[hx - 11.5 * u, hy + 22 * u], [hx + 11.5 * u, hy + 22 * u], [hx + 11.5 * u, hy + 40 * u], [hx - 11.5 * u, hy + 40 * u]], "#f4e6c8", 0);
        p.stroke([[hx - 8 * u, hy + 16 * u], [hx - 8 * u, hy + 20 * u]], 2.4 * u, "#9ae0b0");
      } else if (opts.drink === "cay") { // a tulip tea glass
        p.poly([[hx - 9 * u, hy - 28 * u], [hx + 9 * u, hy - 28 * u], [hx + 6 * u, hy - 14 * u], [hx + 9 * u, hy + 2 * u], [hx - 9 * u, hy + 2 * u], [hx - 6 * u, hy - 14 * u]], "#c8481e", 2.4 * u);
        p.poly([[hx - 9 * u, hy - 28 * u], [hx + 9 * u, hy - 28 * u], [hx + 8 * u, hy - 23 * u], [hx - 8 * u, hy - 23 * u]], "#f4f1ea", 0);
      } else if (opts.drink === "simit") { // a simit (sesame ring) held up
        const cy3 = hy - 18 * u, g2 = p.g, [ax, ay] = p.P(hx, cy3), [rx2] = p.P(hx + 14 * u, cy3), R = rx2 - ax, sc = R / 14;
        g2.save(); g2.lineCap = "round";
        g2.beginPath(); g2.ellipse(ax, ay, R, R * 0.92, 0, 0, 7); g2.lineWidth = 11.5 * sc; g2.strokeStyle = INK; g2.stroke();
        g2.lineWidth = 8.5 * sc; g2.strokeStyle = "#c87a32"; g2.stroke();
        g2.fillStyle = "#fff0c8"; for (let i = 0; i < 16; i++) { const a2 = i * 0.39; g2.beginPath(); g2.ellipse(ax + Math.cos(a2) * R * (0.92 + 0.12 * ((i % 3) - 1)), ay + Math.sin(a2) * R * 0.86, 1.2 * sc, 0.7 * sc, a2, 0, 7); g2.fill(); }
        g2.restore();
      } else if (opts.drink === "cocktail") { // coupe glass with a pink drink + a lemon wheel
        p.stroke([[hx, hy - 4 * u], [hx, hy - 20 * u]], 2.4 * u);
        p.ell(hx, hy - 2 * u, 9 * u, 3 * u, "#e8f0ff", 1.8 * u);
        p.poly([[hx - 18 * u, hy - 36 * u], [hx + 18 * u, hy - 36 * u], [hx + 4 * u, hy - 20 * u], [hx - 4 * u, hy - 20 * u]], "#ff6aa0", 2.4 * u);
        p.ell(hx, hy - 36 * u, 18 * u, 3.4 * u, "#ffb0cc", 1.8 * u);
        p.ell(hx + 14 * u, hy - 37 * u, 6 * u, 6 * u, "#ffe066", 1.8 * u);
      } else if (opts.drink === "coffee") { // a takeaway coffee, kraft sleeve, dark lid
        p.poly([[hx - 13 * u, hy - 32 * u], [hx + 13 * u, hy - 32 * u], [hx + 10 * u, hy + 8 * u], [hx - 10 * u, hy + 8 * u]], "#fbf6ec", 2.4 * u);
        p.poly([[hx - 12 * u, hy - 20 * u], [hx + 12 * u, hy - 20 * u], [hx + 11 * u, hy - 4 * u], [hx - 11 * u, hy - 4 * u]], "#c8945a", 1.6 * u);
        p.poly([[hx - 15 * u, hy - 38 * u], [hx + 15 * u, hy - 38 * u], [hx + 14 * u, hy - 32 * u], [hx - 14 * u, hy - 32 * u]], "#2f5a4a", 2 * u);
      } else { // pink cup, green matcha on top, a straw
        p.stroke([[hx + 3 * u, hy - 30 * u], [hx + 9 * u, hy - 48 * u]], 3.4 * u, "#ffffff");
        p.stroke([[hx + 3 * u, hy - 30 * u], [hx + 9 * u, hy - 48 * u]], 1.2 * u, INK);
        p.poly([[hx - 14 * u, hy - 32 * u], [hx + 14 * u, hy - 32 * u], [hx + 11 * u, hy + 8 * u], [hx - 11 * u, hy + 8 * u]], "#f7a8c8", 2.4 * u);
        p.poly([[hx - 13.4 * u, hy - 28 * u], [hx + 13.4 * u, hy - 28 * u], [hx + 12.4 * u, hy - 14 * u], [hx - 12.4 * u, hy - 14 * u]], "#8cc85a", 0);
        p.ell(hx - 4 * u, hy - 4 * u, 3 * u, 3 * u, "#ffffff", 0);
      }
      p.dot(hx, hy, 5.5 * u);
    } else if (prop === "nails") {
      for (const a of arms) if (a.front && a.pts[2][1] < chin) {
        const [hx, hy] = a.pts[2], s = hx > 300 ? 1 : -1;
        p.dot(hx, hy, 7 * u);
        for (let i = 0; i < 4; i++) { const ang = rad(-150 + i * 30) * s + (s < 0 ? Math.PI : 0); p.stroke([[hx, hy], [hx + Math.cos(ang) * 11 * u, hy + Math.sin(ang) * 11 * u]], 3.4 * u); p.ell(hx + Math.cos(ang) * 12 * u, hy + Math.sin(ang) * 12 * u, 2.6 * u, 3 * u, o.nails ?? "#f2c040", 1.2 * u); }
      }
    } else if (prop === "polish") {
      const [px, py] = hand(1); p.dot(px, py, 6.5 * u);
      if (opts.bottle !== undefined) {
        const [hx, hy] = hand(0);
        p.poly(rrect(hx - 9 * u, hy - 26 * u, hx + 9 * u, hy + 2 * u, 4 * u), "#f2c040", 2.2 * u);
        p.stroke([[hx - 4 * u, hy - 20 * u], [hx - 4 * u, hy - 6 * u]], 2 * u, "#fff6c8");
        p.poly(rrect(hx - 5 * u, hy - 40 * u, hx + 5 * u, hy - 26 * u, 2 * u), "#2a2226", 2 * u);
        p.dot(hx, hy, 5.5 * u);
      }
    } else if (prop === "stamp") {
      const [hx, hy] = hand(1);
      p.ell(hx, hy - 14 * u, 7 * u, 7 * u, "#8a5a34", 2 * u);
      p.poly(rrect(hx - 4 * u, hy - 10 * u, hx + 4 * u, hy + 10 * u, 2 * u), "#7a4e30", 2 * u);
      p.poly(rrect(hx - 16 * u, hy + 8 * u, hx + 16 * u, hy + 18 * u, 2 * u), "#2a2a30", 2 * u);
      p.poly(rrect(hx - 15 * u, hy + 17 * u, hx + 15 * u, hy + 21 * u, 1 * u), "#c8283a", 0);
      p.dot(hx, hy, 5.5 * u);
    }
  };
  // ---- head: rotates with the body, plus its own tilt about the chin ----
  const Ah = A + headTilt, [cpx, cpy] = rotAbout([300, chin], rad(A), [300, hipY]);
  p.rot = Ah || nd ? [rad(Ah), 300, chin, cpx - 300, cpy - chin + nd] : null;
  hornsOn(p, o, Hd, hc, u);
  if (opts.back) { // back of the head: the hair (or cap) covers it; long / bob hair falls over the back
    const hp = blobPts(300, hc, Hd), hcol = o.hat === "hair" ? o.hair! : o.hat === "cap" || o.hat === "bucket" || o.hat === "beanie" ? o.cap! : skin;
    if (o.curly) for (let i = 0; i < hp.length; i += 5) { const [x, y] = hp[i]; if (y < hc + 0.5 * H.b) p.ell(300 + (x - 300) * 1.04, hc + (y - hc) * 1.04, 11 * u, 10 * u, hcol, ow * 0.8); }
    p.shadedFill(hp, hcol, mul(hcol, SH_FELT), light, H.a);
    if (!o.curly) p.inkRing(hp, ow, thick);
    hatBehind(p, o, Hd, 300, hc, light, thick, ow, false, opts.hairSwing ?? 0);
    if (o.beret) p.ell(300 - 8 * u, crown + 6 * u, 0.5 * W, 0.15 * HH, o.beret, ow);
    cansOn(p, o, Hd, hc, u);
    p.rot = null;
    return;
  }
  if (!o.mane) hatBehind(p, o, Hd, 300, hc, light, thick, ow, false, opts.hairSwing ?? 0);
  if (o.braid) for (let i = 0; i < 6; i++) p.ell(300 + (facing >= 0 ? 1 : -1) * (0.78 * H.a + i * 2 * u), hc + 0.55 * H.b + i * 14 * u, 9 * u - i * 0.6 * u, 9 * u, o.hair!, 2.4 * u);
  const hp = blobPts(300, hc, Hd);
  p.shadedFill(hp, skin, mul(skin, SH_SKIN), light, Hd.a);
  p.inkRing(hp, ow, thick);
  hatOn(p, o, hp, Hd, 300, hc, light, seed, facing, false);
  cansOn(p, o, Hd, hc, u);
  if (o.cable) { // the red cable: from the right cup, one loose loop over the jumper, into the trouser pocket
    const ax = 300 + 0.97 * Hd.a, ay = hc + 0.3 * Hd.b, ex = 300 + 0.5 * Hd.a, ey = torsoBot - 0.02 * HH, pts: P2[] = [];
    for (let i = 0; i <= 26; i++) { const q = i / 26, s = Math.sin(q * Math.PI); pts.push([ax + (ex - ax) * q + 20 * u * s * Math.cos(q * 5.2), ay + (ey - ay) * q + 12 * u * Math.sin(q * 9.4) * s]); }
    p.stroke(pts, 6.4 * u, INK); p.stroke(pts, 3.6 * u, o.cable);
  }
  const brim = !!o.hat && o.hat !== "hair" && o.hat !== "bonnet" && o.hat !== "cap";
  faceFront(p, 300, hc, W, expr, facing, look, lid, brim, skin, o.moustache, o.build === "stout", talk, { browK: opts.browK, talkK: opts.talkK, tears: opts.tears, tearPh: opts.tearPh });
  faceExtras(p, o, 300, hc, W, facing, expr, opts.shadesK ?? 0, lid);
  if (o.curlers) { // pink curlers rolled up round the crown + a hairnet line
    for (let i = 0; i < 7; i++) { const a = Math.PI * (1.08 + (i / 6) * 0.84), x = 300 + Math.cos(a) * Hd.a * 0.92, y = hc + Math.sin(a) * Hd.b * 0.96; p.poly(rrect(x - 7 * u, y - 5 * u, x + 7 * u, y + 5 * u, 4 * u), i % 2 ? o.curlers : mix(o.curlers, "#ffffff", 0.35), 2 * u); }
  }
  if (o.pencil) { // a yellow pencil tucked behind the right ear, the pink eraser end up
    const s = facing < 0 ? -1 : 1, ex = 300 + s * Hd.a * 0.98, ey = hc + 0.02 * Hd.b;
    p.stroke([[ex - s * 6 * u, ey + 10 * u], [ex + s * 12 * u, ey - 22 * u]], 5.6 * u, INK); p.stroke([[ex - s * 6 * u, ey + 10 * u], [ex + s * 12 * u, ey - 22 * u]], 3.8 * u, "#f2c230");
    p.stroke([[ex + s * 10 * u, ey - 18 * u], [ex + s * 12 * u, ey - 22 * u]], 3.8 * u, "#e888a0");
  }
  if (opts.crown !== undefined) { // folded white napkin crown: zigzag band, sits on the crown of the head at k 1
    const k = clamp(opts.crown, 0, 1), cy0 = crown + 22 * u - (1 - k) * 40 * u, cw = 0.62 * W, ch = 26 * u;
    const pts: P2[] = [[300 - cw / 2, cy0]];
    for (let i = 0; i <= 4; i++) pts.push([300 - cw / 2 + (i * cw) / 4, cy0 - ch - (i % 2 ? -ch * 0.45 : 0)]);
    pts.push([300 + cw / 2, cy0]);
    p.poly(pts, "#fbfaf6", 3.2 * u);
    p.stroke([[300 - cw / 2 + 3 * u, cy0 - 7 * u], [300 + cw / 2 - 3 * u, cy0 - 7 * u]], 1.6 * u, "#c8c4d8");
    for (let i = 0; i <= 4; i += 2) p.dot(300 - cw / 2 + (i * cw) / 4, cy0 - ch - 3 * u, 4 * u, "#f2c040");
  }
  if (prop === "ear") { // phone squeezed between the ear and the shoulder
    const q = (pts: P2[]) => rotPts(pts, rad(-28), 300 + 0.9 * H.a, hc + 0.45 * H.b);
    p.poly(q(rrect(300 + 0.9 * H.a - 11 * u, hc + 0.45 * H.b - 24 * u, 300 + 0.9 * H.a + 11 * u, hc + 0.45 * H.b + 24 * u, 4 * u)), "#2b2d36", 2.5 * u);
  }
  p.rot = A ? [rad(A), 300, hipY] : null;
  if (lateFront) oldFront();
  newProps();
  p.rot = null;
  if (o.bow) { // bow tie at the collar
    const bx = 300 + 2 * u * facing, by = chin + 0.04 * HH;
    for (const s of [-1, 1]) p.poly([[bx, by], [bx + s * 15 * u, by - 8 * u], [bx + s * 15 * u, by + 8 * u]], o.bow, 2.4 * u);
    p.ell(bx, by, 4 * u, 4 * u, shade(o.bow, 0.8), 2 * u);
  }
  if (prop === "sign" && opts.crown === undefined) { // the shed's name board held up over the head: wooden board with a gold "1" disc
    const bx = 300, by = crown - 0.16 * HH;
    p.poly(rrect(bx - 62 * u, by - 26 * u, bx + 62 * u, by + 26 * u, 6 * u), "#9a6a44", 3 * u);
    p.ell(bx, by, 19 * u, 19 * u, "#f3c443", 3 * u);
    one(p, bx, by, 22 * u);
    for (const s of [-1, 1]) p.dot(bx + s * 0.75 * T.a, by + 22 * u, 5.5 * u);
  }
  if (prop === "tray") { // silver tray + cloche on the raised right hand
    const [hx, hy] = arms[arms.length - 1].pts[2];
    p.ell(hx, hy - 5 * u, 34 * u, 6 * u, "#c9ccd2", 2.5 * u);
    p.ell(hx, hy - 9 * u, 24 * u, 22 * u, "#dfe3e8", 2.5 * u, 180, 360);
    p.dot(hx, hy - 33 * u, 4 * u);
    p.dot(hx, hy, 5.5 * u);
  }
  if (prop === "write") { // the cup (with a name being written) and the marker
    const [lx, ly] = arms[0].pts[2], [rx, ry] = arms[1].pts[2];
    p.poly([[lx - 13 * u, ly - 30 * u], [lx + 13 * u, ly - 30 * u], [lx + 10 * u, ly + 8 * u], [lx - 10 * u, ly + 8 * u]], "#f8f3ea", 2.4 * u);
    p.poly([[lx - 15 * u, ly - 35 * u], [lx + 15 * u, ly - 35 * u], [lx + 14 * u, ly - 29 * u], [lx - 14 * u, ly - 29 * u]], "#27386a", 2.2 * u);
    p.stroke([[lx - 7 * u, ly - 14 * u], [lx - 3 * u, ly - 18 * u], [lx + 1 * u, ly - 13 * u], [lx + 5 * u, ly - 17 * u]], 1.8 * u, "#1b1b2b");
    p.dot(lx, ly, 5.5 * u);
    p.band([[rx - 2 * u, ry + 6 * u], [rx - 16 * u, ry - 14 * u]], "#2a2a33", 3.4 * u, 1 * u, "round");
    p.dot(rx, ry, 5.5 * u);
  }
  if (prop === "cup") { // paper cup at the mouth (drawn over the face), KAHVE DURAGI green lid
    const [hx, hy] = arms[arms.length - 1].pts[2];
    const cx2 = hx - 4 * u, top = hy - 30 * u;
    p.poly([[cx2 - 13 * u, top], [cx2 + 13 * u, top], [cx2 + 10 * u, hy + 10 * u], [cx2 - 10 * u, hy + 10 * u]], "#f8f3ea", 2.4 * u);
    p.poly([[cx2 - 15 * u, top - 5 * u], [cx2 + 15 * u, top - 5 * u], [cx2 + 14 * u, top + 1 * u], [cx2 - 14 * u, top + 1 * u]], "#27386a", 2.2 * u);
    p.ell(cx2, top + 17 * u, 5 * u, 5 * u, "#e8743a", 0);
    p.dot(hx, hy, 5.5 * u);
  }
  if (prop === "mug") { // a fat mug at the mouth (drawn over the face), handle out, name on it
    const [hx, hy] = arms[arms.length - 1].pts[2];
    const cx2 = hx - 4 * u, top = hy - 26 * u;
    p.ell(cx2 + 15 * u, hy - 10 * u, 8 * u, 10 * u, null, 4 * u, 0, 360);
    p.poly(rrect(cx2 - 15 * u, top, cx2 + 15 * u, hy + 10 * u, 4 * u), "#f25a8a", 2.4 * u);
    const g = p.g; g.save(); g.fillStyle = "#ffffff"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = `900 ${9 * u}px "Montserrat"`;
    const [tx, ty] = p.P(cx2, hy - 7 * u); g.fillText(o.mugText ?? "", tx, ty); g.restore();
    p.dot(hx, hy, 5.5 * u);
  }
  if (prop === "cloth") { // the blindfold just pulled off, hanging from the hand
    const [hx, hy] = arms[arms.length - 1].pts[2];
    p.poly([[hx - 4 * u, hy], [hx + 6 * u, hy], [hx + 12 * u, hy + 48 * u], [hx + 2 * u, hy + 52 * u]], o.blindfold ?? "#2a2a33", 2.4 * u);
    p.dot(hx, hy, 5.5 * u);
  }
};
/** a bold "1" (the only symbol allowed on screen) centred at (x, y), height h */
export const one = (p: Pen, x: number, y: number, h: number, col = INK) => {
  const w = h * 0.16;
  p.poly([[x - w * 0.2, y - h / 2], [x + w, y - h / 2], [x + w, y + h / 2], [x - w * 0.6, y + h / 2], [x - w * 0.6, y - h * 0.18], [x - w * 1.5, y - h * 0.1], [x - w * 1.5, y - h * 0.32]], col, 0);
};

export type SideOpts = {
  phase?: number; expr?: Expr; mode?: "march" | "stand" | "swing" | "push"; blink?: boolean | number; stomp?: number; pose?: number;
  /** near arm stretched forward (a hand on the shoulder of the one in front) */
  reach?: boolean;
  /** step length as a multiple of 0.8 m (370 units): matches 1.6 m/s at 2 steps/s; scale by the view's foreshortening */
  stride?: number; light?: number; seed?: number;
  /** push mode: where the hands land at pose 1, in final canvas units (e.g. the swing kid's back) */
  hand?: [number, number];
};

/** two-bone leg, knee bending forward (+x) */
const ik = (hip: P2, ank: P2, l1: number, l2: number): P2 => {
  const dx = ank[0] - hip[0], dy = ank[1] - hip[1], d = clamp(Math.hypot(dx, dy), 1, l1 + l2 - 0.01);
  const A = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), k = Math.atan2(dy, dx) - A;
  return [hip[0] + l1 * Math.cos(k), hip[1] + l1 * Math.sin(k)];
};

/** hip height of the seated kid in `swing` mode (design units); swingKid seats the torso bottom on the plank */
const SWING_HIP = 733;

/** side view facing screen-right; march footfalls land at phase 0 (near foot) and 0.5 (far foot), like the front view.
 *  The stance foot is planted: it slides back at exactly the walking speed while the hip rises and falls over it. */
export const bodySide = (p: Pen, o: Outfit, opts: SideOpts) => {
  const { phase = 0, expr = "neutral", mode = "march", blink = false, stomp = 1, pose = 0, stride = 1, light = DEF_LIGHT, seed = 1 } = opts;
  const Bd = BUILD[o.build ?? "adult"], skin = o.skin ?? SKIN, two = Math.PI * 2, lid = lidOf(blink);
  const H: Blob = { ...headBlob(seed, Bd.a, 1), asym: 0.12, rot: rad(3 + 3 * (rnd(seed, 7) - 0.5)) };
  const W = 2 * H.a, HH = 2 * H.b, u = W / 100, sole = 975, ankY = sole - 4 * u;
  const thick = thickAngle(light), ow = 5 * u;
  const legLen = (Bd.legs + 0.12) * HH - 4 * u, l1 = legLen / 2, l2 = legLen / 2;
  const nearCol = mix(o.pants, INK, 0.55), farCol = mix(o.pants, INK, 0.75), footCol = o.boots;
  type LegS = { ank: P2; pitch: number; near: boolean };
  const legs: LegS[] = [];
  let hipY = ankY - legLen * 0.995, lean = 0, nearFwd = 0;
  if (mode === "march") {
    const S = 370 * stride, liftH = Math.max(22, 40 + 70 * (stomp - 1));
    const st = (ph: number) => {
      const c = (((phase + ph) % 1) + 1) % 1;
      if (c < 0.5) { const s = c / 0.5; return { x: S / 2 - S * s, h: 0, stance: true, s }; }
      const s = (c - 0.5) / 0.5; // swing: cycloid in world space, so the foot leaves and lands at zero ground speed
      return { x: -S / 2 + S * s - (S / Math.PI) * Math.sin(2 * Math.PI * s), h: liftH * Math.sin(Math.PI * s), stance: false, s };
    };
    const nL = st(0), fL = st(0.5), stance = nL.stance ? nL : fL;
    const Leff = legLen * (1 - 0.035 * Math.sin(Math.PI * stance.s));
    hipY = ankY - Math.sqrt(Math.max(1, Leff * Leff - stance.x * stance.x));
    for (const [L, near] of [[fL, false], [nL, true]] as const)
      legs.push({ ank: [300 + L.x, ankY - L.h], pitch: L.stance ? 0 : rad(35 * Math.sin(Math.PI * L.s) * (1 - 1.6 * L.s)), near });
    lean = 4 + 3 * Math.cos(2 * two * phase); // 7 deg at contact, 1 deg at passing
    nearFwd = nL.x / (S / 2);
  } else if (mode === "push") {
    hipY = ankY - 0.87 * legLen;
    legs.push({ ank: [300 - 0.5 * legLen, ankY], pitch: rad(-8), near: false }, { ank: [300 + 0.32 * legLen, ankY], pitch: 0, near: true });
    lean = 14 * pose;
  } else if (mode === "swing") {
    hipY = SWING_HIP;
    const a = rad(60 * pose);
    for (const [dx, near] of [[-6, false], [0, true]] as const) {
      const knee: P2 = [300 + l1 * 0.98 + dx * u, hipY + 6 * u];
      legs.push({ ank: [knee[0] + l2 * Math.sin(a), knee[1] + l2 * Math.cos(a)], pitch: -a * 0.5, near });
    }
  } else {
    legs.push({ ank: [300 - 4 * u, ankY], pitch: 0, near: false }, { ank: [300 + 4 * u, ankY], pitch: 0, near: true });
  }
  const torsoBot = hipY + 0.12 * HH, chin = torsoBot - Bd.torso * HH, hc = chin - H.b, crown = hc - H.b, hip: P2 = [300, hipY];
  p.rot = null;
  for (const L of legs) {
    const knee = mode === "swing" ? ([300 + l1 * 0.98 + (L.near ? 0 : -6 * u), hipY + 6 * u] as P2) : ik(hip, L.ank, l1, l2);
    const hp0: P2 = [300 + (L.near ? 0 : -5 * u), hipY];
    p.stroke([hp0, knee, L.ank], 5.8 * u, L.near ? nearCol : farCol);
    const c = Math.cos(L.pitch), s = Math.sin(L.pitch);
    footStroke(p, [L.ank[0] - 3 * u * c, L.ank[1] - 3 * u * s], [L.ank[0] + 13 * u * c, L.ank[1] + 13 * u * s + 0.5 * u],
      7.5 * u, L.near ? footCol : footCol === INK ? INK : shade(footCol, 0.82));
  }
  // ---- upper body leans about the hip ----
  p.rot = lean ? [rad(lean), 300, hipY] : null;
  const T: Blob = { a: (o.build === "stout" ? 0.36 : 0.31) * W, b: 0.5 * (torsoBot - (chin - 0.25 * HH)), nTop: 2.2, nBot: 2.5, egg: 0.1, asym: 0.06,
    rot: 0, noise: 0.006, seed: seed + 7 };
  const tcx = 300 + 2 * u, tcy = torsoBot - T.b, tp = blobPts(tcx, tcy, T);
  const armCol = mix(o.jacket, INK, 0.5), farArm = mix(o.jacket, INK, 0.68);
  const S: P2 = [tcx + 0.05 * T.a, chin + 0.14 * HH], aLen = 0.95 * HH;
  const swingArm = (ang: number): [P2, P2, P2] => {
    const e: P2 = [S[0] + Math.sin(ang) * aLen * 0.5, S[1] + Math.cos(ang) * aLen * 0.5], a2 = ang + rad(16) * Math.sign(ang || 1);
    return [S, e, [e[0] + Math.sin(a2) * aLen * 0.5, e[1] + Math.cos(a2) * aLen * 0.5]];
  };
  const rifle = !!o.rifle && (mode === "march" || mode === "stand");
  const B0: P2 = [tcx + 0.72 * T.a, chin + 0.58 * HH], B1: P2 = [tcx - 0.95 * T.a - 22 * u, crown - 0.4 * HH];
  let near: [P2, P2, P2], far: [P2, P2, P2] | null;
  if (mode === "swing") { near = [S, [S[0] + 12 * u, S[1] - 0.16 * HH], [300 + 6 * u, chin - 0.3 * HH]]; far = [S, [S[0] + 8 * u, S[1] - 0.18 * HH], [300 + 2 * u, chin - 0.36 * HH]]; }
  else if (mode === "push") {
    const reach = 0.55 * HH + 0.45 * HH * pose;
    let hN: P2 = [S[0] + reach, S[1] + 0.06 * HH];
    if (opts.hand) {
      // target is in final canvas units; the arm is drawn inside the lean rotation, so undo it
      const th = -rad(lean), dx = opts.hand[0] - 300, dy = opts.hand[1] - hipY;
      const tg: P2 = [300 + dx * Math.cos(th) - dy * Math.sin(th), hipY + dx * Math.sin(th) + dy * Math.cos(th)];
      hN = [hN[0] + (tg[0] - hN[0]) * pose, hN[1] + (tg[1] - hN[1]) * pose];
    }
    near = [S, [(S[0] + hN[0]) / 2, (S[1] + hN[1]) / 2 + 0.06 * HH], hN];
    far = [S, [(S[0] + hN[0]) / 2 - 4 * u, (S[1] + hN[1]) / 2 - 0.02 * HH], [hN[0] - 6 * u, hN[1] - 0.08 * HH]];
  } else if (rifle) { near = [S, [S[0] - 4 * u, S[1] + 0.42 * HH], B0]; far = mode === "march" ? swingArm(rad(30) * nearFwd) : swingArm(0); }
  else if (opts.reach) { near = [S, [S[0] + 0.42 * HH, S[1] + 0.04 * HH], [S[0] + 0.86 * HH, S[1] - 0.02 * HH]]; far = [S, [S[0] + 0.4 * HH, S[1] + 0.1 * HH], [S[0] + 0.8 * HH, S[1] + 0.06 * HH]]; }
  else { near = swingArm(rad(-30) * nearFwd); far = mode === "march" ? swingArm(rad(30) * nearFwd) : null; }
  if (far) { p.stroke(curve(far[0], far[1], far[2]), 5.2 * u, farArm); p.dot(far[2][0], far[2][1], 5.5 * u); }
  p.gradFill(tp, o.jacket, mul(o.jacket, SH_CLOTH), light);
  p.clip(tp, () => {
    if (o.belt) p.band([[tcx - 0.65 * T.a, chin - 0.05 * HH], [tcx + 0.75 * T.a, torsoBot - 0.1 * HH]], o.belt!, 5.5 * u, 1.8 * u);
    if (o.sash) p.band([[tcx - 1.3 * T.a, torsoBot - 0.32 * HH], [tcx + 1.3 * T.a, torsoBot - 0.32 * HH]], o.sash, 0.13 * HH, 1.8 * u);
    if (o.stripes) for (let x = tcx - 1.2 * T.a; x < tcx + 1.2 * T.a; x += 15 * u) p.stroke([[x, chin - 0.3 * HH], [x, torsoBot + 0.1 * HH]], 4.5 * u, o.stripes);
    if (!o.dress && !o.tee) for (let i = 0; i < 3; i++) { const y = chin + 0.16 * HH + i * 0.24 * HH; p.dot(tcx + 0.8 * T.a, y, 3 * u, INK); p.dot(tcx + 0.8 * T.a, y, 2.2 * u, o.buttons ?? shade(o.jacket, 0.7)); }
  });
  p.inkRing(tp, ow, thick);
  if (rifle) {
    p.band([B0, B1], "#7a4b2a", 5 * u, 1.5 * u, "round");
    p.band([lerp2(B0, B1, 0.6), B1], "#8d949c", 2.4 * u, 1.2 * u, "round");
  }
  p.stroke(curve(near[0], near[1], near[2]), 5.2 * u, armCol); p.dot(near[2][0], near[2][1], 5.5 * u);
  // ---- head ----
  const hx = 300 + 4 * u;
  hatBehind(p, o, H, hx, hc, light, thick, ow, true);
  const hp = blobPts(hx, hc, H);
  p.shadedFill(hp, skin, mul(skin, SH_SKIN), light, H.a);
  p.inkRing(hp, ow, thick);
  hatOn(p, o, hp, H, hx, hc, light, seed, 1, true);
  const brim = !!o.hat && o.hat !== "hair" && o.hat !== "bonnet" && o.hat !== "cap";
  faceSide(p, hx, hc, W, expr, lid, brim, skin, o.moustache, o.build === "stout");
  sideExtras(p, o, hx, hc, W);
  p.rot = null;
};

/** rope + seat + seated kid on a 700 x 2300 canvas; the pivot is design (350, 20); kid drawn at 0.92 scale */
export const swingKid = (p: Pen, o: Outfit, kick: number, expr: Expr, light = DEF_LIGHT, blink: number = 0) => {
  const rope = 1830, k = 1.1, HH = 2 * headBlob(5, BUILD[o.build ?? "adult"].a, 1).b;
  // two ropes from the pivot to the ends of a wide plank, the kid framed between them: a single rope behind the kid
  // ended at the cap and read as a hanging. Far rope behind the kid, near rope drawn over (clear of the face).
  const seat = rope + 18, x0 = 150, x1 = 550;
  p.line([[350, 20], [x0 + 16, seat + 4]], "#a07a4c", 10);
  p.poly(rrect(x0, seat, x1, seat + 36, 10), "#b5653f", 9);
  const g = p.g;
  g.save();
  g.translate(350 - 300 * k, rope + 18 - (SWING_HIP + 0.12 * HH) * k);
  g.scale(k, k);
  bodySide(new Pen(g), o, { expr, mode: "swing", pose: kick, light, seed: 5, blink });
  g.restore();
  p.line([[350, 20], [x1 - 16, seat + 4]], "#a07a4c", 10);
};

// ---------------- effects ----------------
export const fxNote = (p: Pen, kind: number, col = "#1f2a44") => {
  p.ell(70, 200, 46, 34, col, 8, 0, 360, -20);
  p.stroke([[110, 190], [110, 40]], 14);
  if (kind === 0) p.poly([[110, 40], [170, 70], [170, 110], [110, 82]], col, 8);
  else {
    p.ell(150, 170, 40, 30, col, 8, 0, 360, -20);
    p.stroke([[186, 160], [186, 20]], 14);
    p.poly([[110, 40], [186, 20], [186, 50], [110, 70]], col, 8);
  }
};

/** spark / impact star on a 500 x 500 canvas; t in 0..1 */
export const fxBurst = (p: Pen, t: number, col = "#fff3b0", rays = 10, r0 = 40, r1 = 230) => {
  const c = 250, e = 1 - (1 - t) ** 3;
  for (let i = 0; i < rays; i++) {
    const a = rad((i * 360) / rays + 7 * (i % 2)), ra = r0 + (r1 - r0) * e * (0.75 + 0.25 * (i % 2));
    p.poly([[c + r0 * 0.5 * Math.cos(a + 0.18), c + r0 * 0.5 * Math.sin(a + 0.18)], [c + ra * Math.cos(a), c + ra * Math.sin(a)],
      [c + r0 * 0.5 * Math.cos(a - 0.18), c + r0 * 0.5 * Math.sin(a - 0.18)]], col, Math.max(3, 8 * (1 - t)));
  }
  if (t < 0.5) p.ell(c, c, r0 * (1.4 - t), r0 * (1.4 - t), WHITE, 8);
};

/** water splash crown on an 800 x 800 canvas; t in 0..1 */
export const fxSplash = (p: Pen, t: number) => {
  const c = 400, size = 800, rise = Math.sin(Math.min(1, t * 1.3) * Math.PI);
  const blue = "#bfe8ff", deep = "#6cc0f0";
  if (rise > 0.02) {
    const pts: P2[] = [];
    for (let i = 0; i < 19; i++) {
      const h = (i % 2 ? 260 : 130) * rise * (0.7 + 0.3 * Math.sin(i * 1.7));
      pts.push([c - 330 + (660 * i) / 18, size - 120 - h]);
    }
    p.poly([...pts, [c + 330, size - 90], [c - 330, size - 90]], blue, 10);
    p.ell(c, size - 100, 360, 46, deep, 10);
  }
  for (let i = 0; i < 8; i++) {
    const a = rad(200 + i * 18), d = 120 + 380 * t, y = size - 160 + d * Math.sin(a) + 520 * t * t, r = 26 * (1 - t) + 6;
    if (t > 0.08 && y < size - 40) p.ell(c + d * Math.cos(a), y, r, r * 1.25, blue, 7);
  }
};

/** dust puff on a 300 x 300 canvas; t in 0..1 */
export const fxPuff = (p: Pen, t: number) => {
  for (let i = 0; i < 5; i++) {
    const a = rad(160 + i * 55), d = 40 + 70 * t, r = (34 + 20 * (i % 2)) * (1 - 0.6 * t);
    p.ell(150 + d * Math.cos(a), 180 + d * 0.45 * Math.sin(a), r, r * 0.8, `rgba(238,225,205,${(1 - t).toFixed(3)})`, 0);
  }
};

/** circling stars on a 420 x 210 canvas */
export const fxStars = (p: Pen, t: number) => {
  for (let i = 0; i < 4; i++) {
    const a = t * Math.PI * 2 + (i * Math.PI) / 2, x = 210 + 150 * Math.cos(a), y = 110 + 40 * Math.sin(a), pts: P2[] = [];
    for (let k = 0; k < 10; k++) { const r = k % 2 ? 14 : 34, b = rad(k * 36 - 90); pts.push([x + r * Math.cos(b), y + r * Math.sin(b)]); }
    p.poly(pts, "#ffd84a", 6);
  }
};

/** three jittering strain ticks on a 300 x 300 canvas */
export const fxCreak = (p: Pen, t: number) => {
  const j = 6 * Math.sin(t * 40);
  for (const a of [-30, 0, 30]) {
    const b = rad(a - 90);
    p.stroke([[150 + 70 * Math.cos(b) + j, 230 + 70 * Math.sin(b)], [150 + 100 * Math.cos(b) + 10 + j, 230 + 100 * Math.sin(b)],
      [150 + 130 * Math.cos(b) + j, 230 + 130 * Math.sin(b)]], 10);
  }
};

/** flat water ring (drawn top-down) on a 600 x 600 canvas; t in 0..1 */
export const fxRing = (p: Pen, t: number) => {
  // thin light water rings (white crest, pale blue trailing rings), thinning as they spread
  const g = p.g;
  for (let k = 0; k < 3; k++) {
    const u = t - k * 0.22;
    if (u <= 0 || u >= 1) continue;
    g.beginPath(); g.ellipse(300, 300, 60 + 230 * u, 60 + 230 * u, 0, 0, Math.PI * 2);
    g.strokeStyle = k === 0 ? "#f6fcff" : "#cfe8fa"; g.lineWidth = 9 * (1 - u) + 3; g.stroke();
  }
};

/** text-free sign on a 700 x 520 canvas: "no marching in step on the bridge". A bridge (deck + arch + piers), four
 *  identical pairs of marching legs in the same stride (in step), a bold red X over all of it. */
export const fxSign = (p: Pen) => {
  const g = p.g, RED = "#d42f2f";
  p.poly(rrect(14, 14, 686, 506, 40), "#f6ecd2", 0);
  p.poly(rrect(14, 14, 686, 506, 40), null, 14);
  // bridge: deck, stone arch underneath, two piers
  p.poly(rrect(70, 352, 630, 384, 8), "#8a5a3a", 9);
  g.beginPath(); g.moveTo(112, 470); g.quadraticCurveTo(350, 300, 588, 470);
  g.strokeStyle = INK; g.lineWidth = 16; g.lineCap = "round"; g.stroke();
  for (const x of [88, 612]) p.poly(rrect(x - 16, 384, x + 16, 470, 4), "#8a5a3a", 9);
  // four identical soldiers' legs mid-stride: same leg forward on every one = in step
  for (const x of [150, 278, 406, 534]) {
    p.poly(rrect(x - 30, 150, x + 30, 214, 14), "#357650", 9);                  // coat hem
    p.stroke([[x - 8, 210], [x + 34, 262], [x + 46, 338]], 15, INK);           // front leg
    p.stroke([[x + 6, 210], [x - 12, 274], [x - 36, 336]], 15, INK);           // back leg
    p.poly(rrect(x + 30, 330, x + 74, 350, 9), INK, 0);                          // boots point forward
    p.poly(rrect(x - 52, 328, x - 8, 348, 9), INK, 0);
  }
  // big red X
  for (const [a, b] of [[[96, 70], [604, 452]], [[604, 70], [96, 452]]] as [[number, number], [number, number]][]) {
    p.stroke([a, b], 58, "#ffffff");
    p.stroke([a, b], 42, RED);
  }
};

/** soft cartoon cloud on a 600 x 300 canvas */
export const fxCloud = (p: Pen, seed: number) => {
  const blobs: [number, number, number][] = [[150, 190, 80], [250, 150, 105], [360, 160, 95], [450, 195, 70], [300, 210, 90]];
  for (const [x, y, r] of blobs) p.ell(x + ((seed * 37) % 20) - 10, y, r, r * 0.8, "#ffffff", 0);
  p.ell(300, 235, 230, 40, "#ffffff", 0);
};

/** cast shadow on a 128 x 256 canvas: dark soft contact pool at the feet (y 205) and a softer tail that runs up the
 *  canvas = away from the sun, fading with distance; multiply colour (sRGB-encoded linear ratio), white = no change */
export const fxShadow = (p: Pen, col: string) => {
  const g = p.g;
  g.fillStyle = WHITE; g.fillRect(0, 0, 128, 256);
  g.save(); g.filter = "blur(9px)";
  const lg = g.createLinearGradient(0, 205, 0, 22);
  lg.addColorStop(0, mix(col, WHITE, 0.08)); lg.addColorStop(0.55, mix(col, WHITE, 0.3)); lg.addColorStop(1, mix(col, WHITE, 0.85));
  g.fillStyle = lg;
  g.beginPath(); g.moveTo(40, 205); g.bezierCurveTo(36, 120, 46, 50, 64, 30); g.bezierCurveTo(82, 50, 92, 120, 88, 205); g.closePath(); g.fill();
  g.fillStyle = col; g.beginPath(); g.ellipse(64, 205, 30, 17, 0, 0, Math.PI * 2); g.fill();
  g.restore();
};

/** tight contact shadow right under the feet on a 128 x 128 canvas: dark core, short fall-off (multiply colour) */
export const fxContact = (p: Pen, col: string) => {
  const g = p.g;
  g.fillStyle = WHITE; g.fillRect(0, 0, 128, 128);
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [r, k] of [[0, 0], [0.32, 0.02], [0.5, 0.22], [0.66, 0.58], [0.82, 0.88], [1, 1]] as const) gr.addColorStop(r, mix(col, WHITE, k));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
};

/** floating wooden plank, side-on, on a 320 x 110 canvas */
export const fxPlank = (p: Pen) => {
  p.poly(rrect(14, 30, 306, 78, 10), "#a8744a", 9);
  p.line([[40, 46], [150, 44], [270, 50]], "#7d5234", 4);
  p.line([[60, 62], [200, 64], [284, 60]], "#7d5234", 4);
  p.dot(36, 54, 5, INK); p.dot(284, 54, 5, INK);
};

/** floating marching drum (no text) on a 260 x 240 canvas: white shell, red hoops, ink zig-zag cord */
export const fxDrum = (p: Pen) => {
  p.poly(rrect(40, 70, 220, 190, 16), "#f1ece0", 9);
  p.poly(rrect(32, 58, 228, 86, 12), "#c9373a", 8);
  p.poly(rrect(32, 176, 228, 204, 12), "#c9373a", 8);
  p.line([[52, 88], [82, 172], [112, 88], [142, 172], [172, 88], [202, 172]], INK, 6);
  p.ell(130, 58, 98, 18, "#f7f3ea", 8);
};

/** soft ground contact blob on a 128 x 128 canvas, multiply colour (sRGB-encoded linear ratio) in the centre */
export const fxBlob = (p: Pen, col: string) => {
  const g = p.g;
  g.fillStyle = WHITE; g.fillRect(0, 0, 128, 128);
  // soft contact shadow: flat core, then a long smooth (roughly gaussian) fall-off to white = no change
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [r, k] of [[0, 0], [0.5, 0.04], [0.64, 0.18], [0.76, 0.42], [0.87, 0.72], [0.95, 0.92], [1, 1]] as const) gr.addColorStop(r, mix(col, WHITE, k));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
};

// ---------------- effects (flat cards, no words) ----------------
const star5 = (cx: number, cy: number, r0: number, r1: number, rot = 0): P2[] => {
  const pts: P2[] = [];
  for (let k = 0; k < 10; k++) { const r = k % 2 ? r0 : r1, b = rad(k * 36 - 90) + rot; pts.push([cx + r * Math.cos(b), cy + r * Math.sin(b)]); }
  return pts;
};
/** one fat five-point star on a 240 x 240 canvas */
export const fxStar = (p: Pen) => {
  p.poly(star5(120, 128, 46, 104), "#ffd23f", 12);
  p.poly(star5(108, 112, 14, 32), "#fff3b0", 0);
};
/** phone vibration marks: two short arcs either side, on a 400 x 300 canvas; t jitters them */
export const fxVibe = (p: Pen, t: number) => {
  const j = 5 * Math.sin(t * 50);
  for (const s of [-1, 1]) for (const k of [0, 1]) {
    const x = 200 + s * (120 + k * 42) + j * s, pts: P2[] = [];
    for (let i = 0; i <= 10; i++) { const a = rad(-40 + 8 * i); pts.push([x + s * 30 * Math.cos(a) - s * 30, 150 + 60 * Math.sin(a) * (1 - 0.15 * k)]); }
    p.stroke(pts, 11, INK);
  }
};
/** map pin on a 300 x 400 canvas (tip at the bottom centre) */
export const fxPin = (p: Pen) => {
  const pts: P2[] = [];
  for (let i = 0; i <= 40; i++) { const a = rad(140 + (260 * i) / 40); pts.push([150 + 110 * Math.cos(a), 140 + 110 * Math.sin(a)]); }
  pts.push([150, 385]);
  p.poly(pts, "#e8453c", 13);
  p.poly(ellPts(150, 140, 46, 46), "#ffffff", 9);
  p.poly(ellPts(118, 96, 18, 12, 0, 360, -30), "#ff8a7a", 0);
};
/** confetti burst on a 500 x 500 canvas, seed picks the scatter */
export const fxConfetti = (p: Pen, seed: number) => {
  const cols = ["#e8453c", "#ffd23f", "#3f8fe0", "#45b36b", "#f08a2c", "#ffffff"];
  for (let i = 0; i < 26; i++) {
    const x = 40 + rnd(seed, i * 3) * 420, y = 40 + rnd(seed, i * 3 + 1) * 420, a = rnd(seed, i * 3 + 2) * 6.28, w = 16 + 10 * (i % 3), h = 28 + 6 * (i % 2);
    p.poly(rotPts([[x - w / 2, y - h / 2], [x + w / 2, y - h / 2], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]], a, x, y), cols[i % cols.length], 4);
  }
};
/** gold crown on a 400 x 300 canvas */
export const fxCrown = (p: Pen) => {
  p.poly([[60, 250], [340, 250], [362, 90], [272, 165], [200, 50], [128, 165], [38, 90]], "#f3c443", 12);
  p.poly(rrect(52, 228, 348, 268, 10), "#e0a92e", 10);
  for (const [x, y, c] of [[200, 50, "#e8453c"], [38, 90, "#3f8fe0"], [362, 90, "#3f8fe0"]] as const) p.ell(x, y, 20, 20, c, 8);
  for (const x of [120, 200, 280]) p.ell(x, 248, 14, 11, x === 200 ? "#e8453c" : "#45b36b", 6);
  p.poly([[96, 200], [120, 140], [134, 150], [112, 206]], "#fff3b0", 0);
};
/** postcard on a 900 x 600 canvas: a clock tower (Big Ben) and a red double-decker bus, a stamp; no words */
export const fxPostcard = (p: Pen) => {
  const g = p.g;
  p.poly(rrect(10, 10, 890, 590, 22), "#f7efdc", 10);
  const sky = g.createLinearGradient(0, 40, 0, 560); sky.addColorStop(0, "#8ec5ec"); sky.addColorStop(1, "#d8ecf6");
  p.path(rrect(40, 40, 560, 560, 12), true); g.fillStyle = sky; g.fill();
  p.poly(rrect(40, 40, 560, 560, 12), null, 7);
  // clock tower
  const T = "#5d6680";
  p.poly([[150, 545], [150, 250], [270, 250], [270, 545]], "#b99a6a", 7);
  p.poly([[140, 250], [280, 250], [280, 225], [140, 225]], "#a88a5c", 6);
  p.poly([[150, 225], [210, 95], [270, 225]], T, 7);
  p.stroke([[210, 95], [210, 52]], 7);
  p.ell(210, 300, 40, 40, "#fffaf0", 7);
  p.stroke([[210, 300], [210, 272]], 6); p.stroke([[210, 300], [230, 310]], 5);
  for (let y = 360; y < 540; y += 42) for (const x of [174, 210, 246]) p.poly(rrect(x - 9, y, x + 9, y + 26, 4), "#7c6a4a", 3);
  // bus
  p.poly(rrect(300, 360, 535, 540, 18), "#d8322e", 8);
  for (const y of [385, 455]) for (let x = 318; x < 520; x += 52) p.poly(rrect(x, y, x + 40, y + 42, 6), "#cfe7f5", 4);
  p.stroke([[302, 440], [533, 440]], 6, "#b02420");
  for (const x of [350, 488]) { p.ell(x, 542, 24, 24, "#2b2d36", 6); p.ell(x, 542, 9, 9, "#c9ccd2", 3); }
  p.poly([[40, 545], [560, 545], [560, 560], [40, 560]], "#7d8a72", 0);
  // stamp + address lines (strokes only)
  p.poly(rrect(700, 50, 850, 220, 6), "#e8453c", 6);
  p.poly(rrect(718, 68, 832, 202, 4), "#f7efdc", 3);
  p.poly([[745, 190], [745, 120], [775, 90], [805, 120], [805, 190]], "#5d6680", 3);
  p.stroke([[590, 70], [590, 560]], 4, "#c9b48c");
  for (const y of [320, 390, 460]) p.stroke([[630, y], [850, y]], 5, "#b8a27a");
};
/** a bare foot laid on a plate, garnished with parsley, from above, on a 400 x 700 canvas: toes at the bottom, the
 *  leg running off the top edge (it lies flat: the top of the drawing points away from the camera) */
export const fxFoot = (p: Pen) => {
  const sk = "#f5c9a0", skD = mul(sk, SH_SKIN);
  p.poly([[150, -10], [250, -10], [262, 330], [138, 330]], sk, 10); // shin, off the top edge
  const foot: P2[] = [[130, 300], [270, 300], [292, 420], [300, 520], [282, 590], [118, 590], [102, 520], [108, 420]];
  p.shadedFill(foot, sk, skD, rad(-120), 120); p.poly(foot, null, 10);
  const toes: [number, number, number][] = [[140, 612, 30], [184, 624, 22], [220, 628, 20], [252, 624, 18], [280, 612, 16]];
  for (const [x, y, r] of toes) { p.ell(x, y, r, r * 1.15, sk, 8); p.ell(x, y + r * 0.45, r * 0.55, r * 0.35, "#ffe8d8", 0); }
  for (const [x, y] of [[170, 420], [235, 470], [190, 520]] as const) { // parsley
    for (let k = 0; k < 5; k++) { const a = rad(k * 72); p.ell(x + 16 * Math.cos(a), y + 16 * Math.sin(a), 15, 12, "#4f9a3a", 5, 0, 360, k * 72); }
    p.ell(x, y, 8, 8, "#6cbf4a", 0);
  }
  p.poly(ellPts(255, 380, 26, 26), "#ffe36b", 7); // lemon slice
  for (let k = 0; k < 6; k++) { const a = rad(k * 60); p.stroke([[255, 380], [255 + 20 * Math.cos(a), 380 + 20 * Math.sin(a)]], 3, "#e8c43a"); }
};
/** soft radial glow (white, alpha falloff) on a 256 x 256 canvas: multiplied by a colour > 1 it blooms */
export const fxGlow = (p: Pen) => {
  const g = p.g, gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.35, "rgba(255,255,255,0.55)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
};
/** a ginger cat sitting, on the 600 x 1000 character canvas (soles at 975), body ~0.45 of an adult */
export const catDraw = (p: Pen, blink: number, light = DEF_LIGHT, tail = 0) => {
  const fur = "#e89a4a", furD = mul(fur, SH_CLOTH), thick = thickAngle(light);
  const tp: P2[] = [];
  for (let i = 0; i <= 16; i++) { const a = rad(-20 + i * 9); tp.push([370 + 70 * Math.cos(a) + 30 * tail * Math.sin(i / 3), 930 - 120 * Math.sin(a) * (i / 16)]); }
  p.line(tp, fur, 22);
  const body = blobPts(300, 860, { a: 85, b: 112, nTop: 2.0, nBot: 2.6, egg: 0.25, asym: 0, rot: 0, noise: 0.01, seed: 4 });
  p.shadedFill(body, fur, furD, light, 90); p.inkRing(body, 12, thick);
  for (const s of [-1, 1]) { p.ell(300 + s * 30, 966, 22, 13, fur, 9); }
  const head = blobPts(300, 715, { a: 72, b: 62, nTop: 2.2, nBot: 2.4, egg: -0.1, asym: 0, rot: 0, noise: 0.008, seed: 9 });
  for (const s of [-1, 1]) p.poly([[300 + s * 22, 670], [300 + s * 62, 628], [300 + s * 66, 700]], fur, 10);
  for (const s of [-1, 1]) p.poly([[300 + s * 34, 676], [300 + s * 57, 648], [300 + s * 58, 690]], "#f7b8a8", 0);
  p.shadedFill(head, fur, furD, light, 72); p.inkRing(head, 11, thick);
  for (const [x0, y0, x1, y1] of [[280, 668, 286, 690], [300, 664, 300, 688], [320, 668, 314, 690]]) p.stroke([[x0, y0], [x1, y1]], 7, "#c06a2a");
  for (const s of [-1, 1]) {
    if (blink >= 1) p.stroke([[300 + s * 26 - 9, 716], [300 + s * 26 + 9, 716]], 6);
    else p.ell(300 + s * 26, 716, 6, 9 * (1 - 0.6 * blink), INK, 0);
    for (const k of [-1, 1]) p.stroke([[300 + s * 40, 738 + k * 4], [300 + s * 88, 732 + k * 10]], 3);
  }
  p.poly([[292, 734], [308, 734], [300, 742]], "#e86e78", 3);
  p.arc(292, 748, 8, 5, 20, 160, 4); p.arc(308, 748, 8, 5, 20, 160, 4);
};
/** cartoon hand holding a phone from behind, on a 600 x 900 canvas: the phone sits in the box x 150-450, y 120-760;
 *  fingers curl over the left edge, the thumb over the right edge */
export const fxHand = (p: Pen) => {
  const sk = "#f5c9a0", skD = mul(sk, SH_SKIN);
  const palm: P2[] = [[170, 520], [430, 520], [470, 640], [440, 900], [190, 900], [140, 700]];
  p.shadedFill(palm, sk, skD, rad(-120), 200); p.poly(palm, null, 12);
  for (const [y, l] of [[360, 52], [450, 58], [540, 56], [626, 46]] as const) p.poly(rrect(150 - l, y - 30, 172, y + 30, 28), sk, 11);
  p.poly(rotPts(rrect(430, 520, 500, 700, 34), rad(-18), 465, 690), sk, 11);
};
/** incoming-call screen (no words) on a 270 x 560 canvas */
export const callScreen = (p: Pen) => {
  const g = p.g, gr = g.createLinearGradient(0, 0, 0, 560);
  gr.addColorStop(0, "#3a4a7a"); gr.addColorStop(1, "#1d2440");
  g.fillStyle = gr; g.fillRect(0, 0, 270, 560);
  p.ell(135, 170, 54, 54, "#c9d4f0", 0); p.ell(135, 150, 22, 22, "#7d8ab0", 0); p.ell(135, 205, 36, 24, "#7d8ab0", 0, 180, 360);
  p.ell(70, 470, 30, 30, "#e8453c", 0); p.ell(200, 470, 30, 30, "#45c36b", 0);
  p.stroke([[188, 470], [212, 470]], 8, "#ffffff"); p.stroke([[58, 470], [82, 470]], 8, "#ffffff");
};
/** gold "1" medallion for the shed sign on a 256 x 256 canvas (drawn bright: the material pushes it over 1 to bloom) */
export const badgeOne = (p: Pen) => {
  p.ell(128, 128, 116, 116, "#ffd25a", 10);
  p.ell(128, 128, 92, 92, "#ffe590", 6);
  one(p, 128, 132, 120, "#7a3e12");
};
