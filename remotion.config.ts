import { Config } from "@remotion/cli/config";
import { tarayici } from "./scripts/ortak.mjs";

const chrome = tarayici();
if (chrome) { Config.setBrowserExecutable(chrome); Config.setChromeMode("chrome-for-testing"); }
Config.setChromiumOpenGlRenderer("angle");
Config.setVideoImageFormat("jpeg");
