import { createTikTokStyleCaptions, type Caption } from "@remotion/captions";
import { Audio, Video } from "@remotion/media";
import { useMemo } from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { datos } from "./datos";
import { colorAcento, colorTexto, fuente, logo } from "./marca";

const sombra = "0 0 12px rgba(0,0,0,0.85), 0 6px 0 rgba(0,0,0,0.9)";

// Agrupa las palabras en bloques de 2-3: corta cada `maxPalabras` o cuando hay una pausa
const armarPaginas = (captions: Caption[], maxPalabras: number) => {
  let enPagina = 0;
  const conCortes = captions.map((caption, i) => {
    enPagina++;
    const siguiente = captions[i + 1];
    const pausa = siguiente ? siguiente.startMs - caption.endMs > 250 : true;
    const terminaFrase = /[.,!?;:…]$/.test(caption.text.trim());
    const cortar = enPagina >= maxPalabras || (enPagina >= 2 && (pausa || terminaFrase));
    if (cortar) enPagina = 0;
    return { ...caption, pageBreakAfter: cortar };
  });
  return createTikTokStyleCaptions({
    captions: conCortes,
    combineTokensWithinMilliseconds: 60_000,
  }).pages;
};

const Subtitulos: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { tamano, distanciaAbajo, maxPalabras } = datos.subtitulos;
  const paginas = useMemo(() => armarPaginas(datos.captions, maxPalabras), [maxPalabras]);
  const ms = (frame / fps) * 1000;
  const pagina = paginas.find((p, i) => {
    const fin = paginas[i + 1]?.startMs ?? p.startMs + p.durationMs;
    return ms >= p.startMs && ms < Math.min(fin, p.startMs + p.durationMs + 400);
  });
  // No se superpone con el título del hook
  if (!pagina || frame < 2 * fps) return null;

  const entrada = spring({
    frame: frame - Math.round((pagina.startMs / 1000) * fps),
    fps,
    config: { damping: 14, stiffness: 220 },
    durationInFrames: 8,
  });

  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: distanciaAbajo }}>
      <div
        style={{
          width: 940,
          textAlign: "center",
          fontFamily: fuente,
          fontWeight: 900,
          fontSize: tamano,
          lineHeight: 1.1,
          textTransform: "uppercase",
          color: colorTexto,
          textShadow: sombra,
          WebkitTextStroke: "3px rgba(0,0,0,0.9)",
          paintOrder: "stroke fill",
          transform: `scale(${interpolate(entrada, [0, 1], [0.8, 1])})`,
        }}
      >
        {pagina.tokens.map((token) => {
          const activa = ms >= token.fromMs && ms < token.toMs;
          return (
            <span key={token.fromMs} style={{ color: activa ? colorAcento : colorTexto }}>
              {token.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const duracion = 2 * fps;
  const entrada = spring({ frame, fps, config: { damping: 12, stiffness: 160 } });
  const salida = interpolate(frame, [duracion - 8, duracion], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const palabras = datos.hook.split(" ");

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: salida }}>
      <div
        style={{
          maxWidth: 940,
          padding: "28px 40px",
          background: colorAcento,
          borderRadius: 28,
          transform: `scale(${interpolate(entrada, [0, 1], [0.6, 1])}) rotate(${interpolate(entrada, [0, 1], [-6, -2])}deg)`,
          boxShadow: "0 18px 60px rgba(0,0,0,0.45)",
          textAlign: "center",
          fontFamily: fuente,
          fontWeight: 900,
          fontSize: 104,
          lineHeight: 1.05,
          textTransform: "uppercase",
          color: "#111111",
        }}
      >
        {palabras.map((palabra, i) => {
          const aparicion = spring({ frame: frame - 3 - i * 3, fps, config: { damping: 14 } });
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                marginRight: "0.25em",
                opacity: aparicion,
                transform: `translateY(${interpolate(aparicion, [0, 1], [40, 0])}px)`,
              }}
            >
              {palabra}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => {
  const { fps } = useVideoConfig();
  // El whoosh arranca un poco antes del corte para que "empuje" la transición
  const adelantoWhoosh = Math.round(0.15 * fps);

  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      {datos.video ? (
        <Video src={staticFile(datos.video)} objectFit="cover" style={{ width: "100%", height: "100%" }} />
      ) : null}
      {datos.cortesMs.map((ms) => (
        <Sequence
          key={ms}
          name="Whoosh"
          from={Math.max(0, Math.round((ms / 1000) * fps) - adelantoWhoosh)}
          durationInFrames={Math.round(0.6 * fps)}
          layout="none"
        >
          <Audio src={staticFile("sfx/whoosh.wav")} volume={datos.whooshVolumen} />
        </Sequence>
      ))}
      <Subtitulos />
      <Sequence name="Hook" durationInFrames={2 * fps}>
        <Hook />
      </Sequence>
      {logo ? (
        <Img
          src={staticFile(logo)}
          style={{ position: "absolute", top: 120, right: 70, width: 180, height: 180, objectFit: "contain" }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
