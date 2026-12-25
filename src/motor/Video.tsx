// Oynatıcı: iki kalıcı 3D tuval 0. karede kurulur ve hiç sökülmez (titreme çözümü); gizli olan, sıradaki çekiminin ilk
// karesinde donar; geçişler CSS opaklığıdır. Efekt zinciri: AO -> kontur -> alan derinliği -> parlama -> ton -> renk.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, Freeze, continueRender, delayRender, staticFile, useCurrentFrame, getInputProps } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { N8AOPostPass } from "n8ao";
import { loadFont as loadMont } from "@remotion/google-fonts/Montserrat";
import { World } from "./world";
import { InkPass, noInkFallback } from "./ink";
import { LensBlur } from "./lensblur";
import { GradeEffect } from "./grade";
import { loadKits, Kits } from "./kit";
import { loadAssets, Assets } from "./assets";
import { GRADE, AO } from "./isik";
import { slotState, Video } from "./core";
import { Captions } from "./Captions";

const MONT = loadMont("normal", { weights: ["800", "900"], subsets: ["latin", "latin-ext"] });

type Post = { ink: boolean; lens: boolean; bloom: boolean; grade: boolean; ao: boolean; msaa: boolean };
const toggles = (): Post => ({ ink: true, lens: true, bloom: true, grade: true, ao: true, msaa: true, ...((getInputProps() as { post?: Partial<Post> }).post ?? {}) });

const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.7, luminanceThreshold: 0.9, luminanceSmoothing: 0.3, mipmapBlur: true, levels: 7, radius: 0.72 });
  const mip = b.mipmapBlurPass, setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};

type Loaded = { kits: Kits; assets: Assets };
const useLoaded = () => {
  const [k, setK] = useState<Loaded | null>(null);
  const [handle] = useState(() => delayRender("kitler + assets + fonts", { timeoutInMilliseconds: 200000 }));
  useEffect(() => {
    // fonts FIRST (cartoon-3d-short §11 font trap): the world paints its signs while it is built
    const hand = [["caveat-latin.woff2", "U+0000-00FF, U+0131, U+0152-0153, U+2000-206F, U+20AC, U+2122"], ["caveat-latin-ext.woff2", "U+0100-0130, U+0132-024F, U+1E00-1EFF"]]
      .map(([file, range]) => { const ff = new FontFace("DvHand", `url(${staticFile(`fonts/${file}`)})`, { weight: "400 700", unicodeRange: range }); document.fonts.add(ff); return ff.load(); });
    const fonts = Promise.all([...hand, MONT.waitUntilDone(), ...['900 40px "Montserrat"', '800 40px "Montserrat"', '700 40px "DvHand"'].map((s) => document.fonts.load(s, "İŞĞÇÖÜışğ"))]).catch(() => null);
    Promise.all([loadKits(), loadAssets(), fonts]).then(([kits, assets]) => { setK({ kits, assets }); continueRender(handle); });
  }, [handle]);
  return k;
};

const Inner: React.FC<{ V: Video; slot: 0 | 1; L: Loaded }> = ({ V, slot, L }) => {
  const x = useCurrentFrame();
  const { camera, scene, gl } = useThree();
  const world = useMemo(() => new World(V, L.kits, L.assets, gl), [V, L, gl]);
  const on = useMemo(toggles, []);
  const fx = useMemo(() => {
    const ao = new N8AOPostPass(scene, camera, 1080, 1920);
    Object.assign(ao.configuration, { aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10, aoRadius: 1.0, distanceFalloff: 0.7, intensity: 2.6, gammaCorrection: false, halfRes: false, screenSpaceRadius: false });
    return {
      ao,
      ink: new InkPass(scene, camera as THREE.PerspectiveCamera, { widthNear: 2.5, widthFar: 1.4, distNear: 2, distFar: 40 }),
      lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }),
      bloom: makeBloom(),
      tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
      grade: new GradeEffect(GRADE.gunduz, 1),
    };
  }, [camera, scene]);
  useEffect(() => () => fx.ink.dispose(), [fx]);
  useEffect(() => { gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap; }, [gl]);
  const post = useMemo(() => {
    const passes = [
      on.ao ? <primitive key="ao" object={fx.ao} dispose={null} /> : null,
      on.ink ? <primitive key="ink" object={fx.ink} dispose={null} /> : null,
      on.lens ? <primitive key="pre" object={fx.lens.pre} dispose={null} /> : null,
      on.lens ? <primitive key="lens" object={fx.lens.main} dispose={null} /> : null,
      on.bloom ? <primitive key="bloom" object={fx.bloom} dispose={null} /> : null,
      <primitive key="tone" object={fx.tone} dispose={null} />,
      on.grade ? <primitive key="grade" object={fx.grade} dispose={null} /> : null,
    ].filter((v): v is React.JSX.Element => v !== null);
    return <EffectComposer multisampling={on.msaa ? 4 : 0}>{passes}</EffectComposer>;
  }, [fx, on]);
  const st = slotState(V.cekimler, V.toplam, slot, x);
  const lens = world.guncelle(st.take, x, camera as THREE.PerspectiveCamera, scene);
  noInkFallback(world.root);
  const gtag = fx.grade as unknown as { _st?: string };
  if (gtag._st !== lens.state) {
    fx.grade.set(GRADE[lens.state]); gtag._st = lens.state;
    Object.assign(fx.ao.configuration, AO[lens.state]);
  }
  fx.lens.focus = lens.focus;
  fx.lens.cInf = lens.cInf;
  return (
    <>
      <primitive object={world.root} dispose={null} />
      {post}
    </>
  );
};

const Slot: React.FC<{ V: Video; slot: 0 | 1; L: Loaded }> = ({ V, slot, L }) => {
  const x = useCurrentFrame();
  const st = slotState(V.cekimler, V.toplam, slot, x);
  return (
    <AbsoluteFill style={{ opacity: st.alpha, zIndex: st.top ? 2 : 1 }}>
      <Freeze frame={st.frame} active={!st.live}>
        <ThreeCanvas width={1080} height={1920} shadows="percentage" gl={{ antialias: false, stencil: false, preserveDrawingBuffer: true, powerPreference: "high-performance" }}
          camera={{ fov: 40, near: 0.03, far: 3200 }}>
          <Inner V={V} slot={slot} L={L} />
        </ThreeCanvas>
      </Freeze>
    </AbsoluteFill>
  );
};

/** {"sade":true} (kapak karesi): altyazı ve ses yok. Ses: public/<ad>/miks.wav varsa o, yoksa voice.wav (index.tsx seçer). */
export const Oynatici: React.FC<{ V: Video; ses: string | null; ust?: React.ReactNode }> = ({ V, ses, ust }) => {
  const sade = !!(getInputProps() as { sade?: boolean }).sade, L = useLoaded();
  return (
    <AbsoluteFill style={{ background: "#1c1438" }}>
      {sade || !ses ? null : <Audio src={staticFile(ses)} />}
      {L ? <><Slot V={V} slot={0} L={L} /><Slot V={V} slot={1} L={L} /></> : null}
      <AbsoluteFill style={{ zIndex: 5 }}>{ust}</AbsoluteFill>
      {sade ? null : <AbsoluteFill style={{ zIndex: 6 }}><Captions words={V.kelimeler} y={V.altyaziY} /></AbsoluteFill>}
    </AbsoluteFill>
  );
};
