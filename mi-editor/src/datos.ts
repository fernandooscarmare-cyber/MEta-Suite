import type { Caption } from "@remotion/captions";
import reelData from "./reel-data.json";

// Lo genera `npm run preparar` a partir de /crudos, /marca y reel.config.json
export type DatosReel = {
  fps: number;
  durationInFrames: number;
  video: string | null;
  hook: string;
  subtitulos: { maxPalabras: number; tamano: number; distanciaAbajo: number };
  whooshVolumen: number;
  cortesMs: number[];
  captions: Caption[];
  marca: {
    logo: string | null;
    fuente: string | null;
    colores: string[];
  };
};

export const datos = reelData as DatosReel;
