# mi-editor — plantilla de reels con Remotion

## Hacer un reel nuevo
1. Poné el video en `crudos/` (uno solo; borrá el anterior).
2. Escribí el hook en `reel.config.json` → `"hook"`.
3. `npm run reel` → el video final queda en `out/reel.mp4`.

Para revisar antes de renderizar: `npm run preparar` y después `npm run dev` (Remotion Studio).

## Qué hace `npm run preparar`
1. Corta silencios de más de 0,5 s (FFmpeg `silencedetect`), dejando un respiro de 0,12 s a cada lado. Video y audio se cortan con la misma selección cuadro a cuadro.
2. Si hay un `.cube` en `crudos/`, `marca/` o en la raíz, lo aplica como LUT.
3. Recorta a vertical 1080x1920.
4. Prepara el whoosh (`@remotion/sfx`; si no se puede bajar, genera uno suave).
5. Transcribe en local con Whisper.cpp (`whisper.cpp/`, modelo `ggml-small.bin`). Si falta, lo instala/descarga solo.
6. Lee `marca/`: logo (.png/.svg/.jpg), tipografía (.ttf/.otf/.woff2) y colores (#hex en .json/.txt/.css/.md; 1.º = acento, 2.º = texto).
7. Guarda todo en `src/reel-data.json`, que usa la composición `Reel`.

## Ajustes (`reel.config.json`)
- `silencio.minimoSegundos`, `silencio.umbralDb`, `silencio.respiroSegundos`
- `subtitulos.maxPalabras` (2–3), `subtitulos.tamano`, `subtitulos.distanciaAbajo`
- `whoosh.volumen`, `idioma`, `modeloWhisper`
