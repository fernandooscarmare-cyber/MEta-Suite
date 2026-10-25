// Prepara el reel: corta silencios, aplica LUT, transcribe y copia la marca.
// Uso: npm run preparar   (lee el primer video de /crudos)
import { execFile } from "node:child_process";
import { existsSync } from "node:fs";
import { copyFile, mkdir, readdir, readFile, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { promisify } from "node:util";
import {
  downloadWhisperModel,
  installWhisperCpp,
  toCaptions,
  transcribe,
} from "@remotion/install-whisper-cpp";
import { whoosh as whooshUrl } from "@remotion/sfx";

const run = promisify(execFile);
const ROOT = path.resolve(import.meta.dirname, "..");
const CRUDOS = path.join(ROOT, "crudos");
const MARCA = path.join(ROOT, "marca");
const PUBLIC_REEL = path.join(ROOT, "public", "reel");
const WHISPER_DIR = path.join(ROOT, "whisper.cpp");
const MODELOS_DIR = path.join(ROOT, "whisper.cpp", "models");

const config = JSON.parse(await readFile(path.join(ROOT, "reel.config.json"), "utf8"));
const { fps } = config;

const ffmpeg = async (args) => {
  const { stderr } = await run("ffmpeg", ["-hide_banner", "-y", ...args], {
    maxBuffer: 1024 * 1024 * 200,
  });
  return stderr;
};

const listar = async (dir, extensiones) => {
  if (!existsSync(dir)) return [];
  const archivos = (await readdir(dir)).filter((f) => !f.startsWith("."));
  return archivos
    .filter((f) => extensiones.includes(path.extname(f).toLowerCase()))
    .sort()
    .map((f) => path.join(dir, f));
};

const duracionSegundos = async (archivo) => {
  const { stdout } = await run("ffprobe", [
    "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", archivo,
  ]);
  return Number(stdout.trim());
};

// 1. Video de entrada
const [video] = await listar(CRUDOS, [".mp4", ".mov", ".m4v", ".mkv", ".webm"]);
if (!video) throw new Error(`No hay ningún video en ${CRUDOS}`);
console.log(`🎬 Video: ${path.basename(video)}`);
await rm(PUBLIC_REEL, { recursive: true, force: true });
await mkdir(PUBLIC_REEL, { recursive: true });

// 2. Detectar silencios
const { minimoSegundos, umbralDb, respiroSegundos } = config.silencio;
const duracion = await duracionSegundos(video);
const log = await ffmpeg([
  "-i", video, "-vn", "-af", `silencedetect=noise=${umbralDb}dB:d=${minimoSegundos}`, "-f", "null", "-",
]);
const inicios = [...log.matchAll(/silence_start: ([\d.]+)/g)].map((m) => Number(m[1]));
const finales = [...log.matchAll(/silence_end: ([\d.]+)/g)].map((m) => Number(m[1]));
const silencios = inicios.map((inicio, i) => [inicio, finales[i] ?? duracion]);

// Partes que se conservan, dejando un respiro corto a cada lado del silencio
const partes = [];
let desde = 0;
for (const [inicio, fin] of silencios) {
  const hasta = Math.min(duracion, inicio + respiroSegundos);
  if (hasta - desde > 0.1) partes.push([desde, hasta]);
  desde = Math.max(desde, fin - respiroSegundos);
}
if (duracion - desde > 0.1) partes.push([desde, duracion]);
const quitado = duracion - partes.reduce((acc, [a, b]) => acc + b - a, 0);
console.log(`✂️  ${silencios.length} silencios, ${partes.length} partes, ${quitado.toFixed(1)}s quitados`);

// 3. Cortar video y audio juntos (mismas marcas de tiempo) + LUT + 1080x1920
const [lut] = [
  ...(await listar(CRUDOS, [".cube"])),
  ...(await listar(MARCA, [".cube"])),
  ...(await listar(ROOT, [".cube"])),
];
const lutFiltro = lut ? `lut3d=file='${lut.replace(/\\/g, "/").replace(/:/g, "\\:").replace(/'/g, "\\'")}',` : "";
// Los bordes se redondean a cuadros exactos para que video y audio duren lo mismo en cada parte
const enCuadros = partes.map(([a, b]) => [Math.round(a * fps) / fps, Math.round(b * fps) / fps]);
// Video y audio usan la misma selección por cuadro (1 bloque de audio = 1 cuadro de video)
const seleccion = enCuadros
  .map(([a, b]) => `gte(t,${(a - 0.001).toFixed(4)})*lt(t,${(b - 0.001).toFixed(4)})`)
  .join("+");
const filtro = [
  `[0:v]fps=${fps},select='${seleccion}',setpts=N/${fps}/TB,`,
  `${lutFiltro}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p[v];`,
  `[0:a]aresample=48000,asetnsamples=n=${48000 / fps}:p=0,aselect='${seleccion}',asetpts=N/SR/TB[a]`,
].join("");
const filtroArchivo = path.join(PUBLIC_REEL, "filtro.txt");
await writeFile(filtroArchivo, filtro);
console.log(lut ? `🎨 LUT: ${path.basename(lut)}` : "🎨 Sin LUT (.cube) — se deja el color original");
const editado = path.join(PUBLIC_REEL, "editado.mp4");
await ffmpeg([
  "-i", video, "-filter_complex_script", filtroArchivo, "-map", "[v]", "-map", "[a]",
  "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-g", String(fps),
  "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", editado,
]);
await rm(filtroArchivo);
const duracionFinal = await duracionSegundos(editado);

// Momento de cada corte en el video editado (para los whooshes)
const cortesMs = [];
let acumulado = 0;
for (const [a, b] of enCuadros.slice(0, -1)) {
  acumulado += b - a;
  cortesMs.push(Math.round(acumulado * 1000));
}

// 4. Whoosh (@remotion/sfx); si no se puede descargar, se genera uno suave
const whooshArchivo = path.join(ROOT, "public", "sfx", "whoosh.wav");
if (!existsSync(whooshArchivo)) {
  await mkdir(path.dirname(whooshArchivo), { recursive: true });
  try {
    const res = await fetch(whooshUrl);
    if (!res.ok) throw new Error(String(res.status));
    await writeFile(whooshArchivo, Buffer.from(await res.arrayBuffer()));
  } catch {
    await ffmpeg([
      "-f", "lavfi", "-i", "anoisesrc=d=0.5:c=pink:r=48000:a=0.5",
      "-af", "highpass=f=250,lowpass=f=3200,afade=t=in:st=0:d=0.28:curve=exp,afade=t=out:st=0.28:d=0.22:curve=exp",
      whooshArchivo,
    ]);
  }
}

// 5. Transcribir en local con Whisper.cpp
const modelo = config.modeloWhisper;
if (!existsSync(WHISPER_DIR)) {
  await installWhisperCpp({ to: WHISPER_DIR, version: config.versionWhisperCpp });
}
const versionWhisper = existsSync(path.join(WHISPER_DIR, "build", "bin"))
  ? config.versionWhisperCpp
  : "1.5.5";
if (!existsSync(path.join(MODELOS_DIR, `ggml-${modelo}.bin`))) {
  await downloadWhisperModel({ model: modelo, folder: MODELOS_DIR });
}
const wav = path.join(PUBLIC_REEL, "audio16k.wav");
await ffmpeg(["-i", editado, "-vn", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav]);
console.log("🗣️  Transcribiendo con Whisper.cpp...");
const whisperCppOutput = await transcribe({
  inputPath: wav,
  whisperPath: WHISPER_DIR,
  whisperCppVersion: versionWhisper,
  model: modelo,
  modelFolder: MODELOS_DIR,
  tokenLevelTimestamps: true,
  splitOnWord: true,
  language: config.idioma,
  printOutput: false,
});
const { captions } = toCaptions({ whisperCppOutput });
await rm(wav);
console.log(`📝 ${captions.length} palabras transcriptas`);

// 6. Marca: logo, colores y tipografía
const marca = { logo: null, fuente: null, colores: [] };
const [logo] = await listar(MARCA, [".png", ".svg", ".jpg", ".jpeg", ".webp"]);
if (logo) {
  marca.logo = `reel/logo${path.extname(logo).toLowerCase()}`;
  await copyFile(logo, path.join(ROOT, "public", marca.logo));
}
const [fuente] = await listar(MARCA, [".ttf", ".otf", ".woff", ".woff2"]);
if (fuente) {
  marca.fuente = `reel/fuente${path.extname(fuente).toLowerCase()}`;
  await copyFile(fuente, path.join(ROOT, "public", marca.fuente));
}
for (const archivo of await listar(MARCA, [".json", ".txt", ".css", ".md"])) {
  const texto = await readFile(archivo, "utf8");
  marca.colores.push(...(texto.match(/#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b/g) ?? []));
}

// 7. Datos para la composición
const datos = {
  fps,
  durationInFrames: Math.floor(duracionFinal * fps),
  video: "reel/editado.mp4",
  hook: config.hook,
  subtitulos: config.subtitulos,
  whooshVolumen: config.whoosh.volumen,
  cortesMs,
  captions,
  marca,
};
await writeFile(path.join(ROOT, "src", "reel-data.json"), JSON.stringify(datos, null, 2));
console.log(`✅ Listo: ${duracionFinal.toFixed(1)}s (antes ${duracion.toFixed(1)}s). Ahora: npm run render`);
