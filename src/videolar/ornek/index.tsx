import React from "react";
import { Oynatici } from "../../motor/Video";
import { VIDEO } from "./hikaye";

export const Bilesen: React.FC = () => <Oynatici V={VIDEO} ses={`${VIDEO.ad}/ses.wav`} />;
export const toplam = VIDEO.toplam;
