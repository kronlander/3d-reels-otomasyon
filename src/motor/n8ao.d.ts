// minimal typing for n8ao 1.10 (the package ships no .d.ts): only what uses
declare module "n8ao" {
  import { Camera, Scene } from "three";
  import { Pass } from "postprocessing";
  export class N8AOPostPass extends Pass {
    constructor(scene: Scene, camera: Camera, width?: number, height?: number);
    configuration: Record<string, unknown>;
  }
}
