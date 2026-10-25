import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";
import { datos } from "./datos";

// Montserrat Black viene incluida en /public/fuentes (no necesita internet)
loadFont({
  family: "Montserrat",
  url: staticFile("fuentes/montserrat-latin-900-normal.woff2"),
  weight: "900",
});
loadFont({
  family: "Montserrat",
  url: staticFile("fuentes/montserrat-latin-ext-900-normal.woff2"),
  weight: "900",
  unicodeRange: "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+1E00-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF",
});

if (datos.marca.fuente) {
  loadFont({ family: "FuenteMarca", url: staticFile(datos.marca.fuente) });
}

// Tipografía de /marca si existe; si no, Montserrat Black
export const fuente = datos.marca.fuente ? "FuenteMarca, Montserrat" : "Montserrat";

// Primer color de /marca = acento (palabra activa y fondo del título), segundo = texto
export const colorAcento = datos.marca.colores[0] ?? "#FFD60A";
export const colorTexto = datos.marca.colores[1] ?? "#FFFFFF";
export const logo = datos.marca.logo;
