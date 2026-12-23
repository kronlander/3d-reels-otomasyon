import React from "react";
import { Composition } from "remotion";
import { VIDEOLAR } from "./videolar/liste";
import { Vitrin, VITRIN_KARE } from "./videolar/vitrin";

export const Root: React.FC = () => (
  <>
    {Object.entries(VIDEOLAR).map(([ad, v]) => <Composition key={ad} id={ad} component={v.Bilesen} durationInFrames={v.toplam} fps={30} width={1080} height={1920} />)}
    <Composition id="vitrin" component={Vitrin} durationInFrames={VITRIN_KARE} fps={30} width={1080} height={1920} />
  </>
);
