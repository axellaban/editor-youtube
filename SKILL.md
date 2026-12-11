---
name: editor-youtube
description: Editor de video de punta a punta en castellano, basado en la skill youtube-edit de Christian Peverelli (WeAreNoCode). Toma un crudo de cámara (con retomas) o un corte plano, lo corta (gana la última toma, sin pausas de más de 0,40 s), arma storyboard.json → compose.py con más de 40 formatos y piezas propias (equipo, lista de chequeo, cuenta en tarjetas, mosaico), cámara que nunca corta objetos, sonido que se gana su lugar, controles (beat-check, gap-scan, verify-render), ensamblado a −14 LUFS y master 4K. Usar cuando pidas "editá este video", "cortá este crudo", "sacale las retomas", "armá el storyboard", "renderizalo en 4K" o "ensamblá el video".
---

# Editor YouTube (en castellano)

Skill basada en `youtube-edit`, del kit «WeAreNoCode YouTube Editor» de Christian Peverelli. Conserva su look
(vidrio, DM Sans), su sonido y su master 4K; el cian del original pasó a violeta. Lo que cambia: el idioma, la transcripción, las piezas nuevas y
las reglas de cámara que salieron de editar un video largo entero con ella. El original está intacto en
`referencias/original/` (su skill en `youtube-edit/SKILL-original.md`, más `README`, `SETUP`, `STYLE-GUIDE`,
`PROMPTS` y licencias). Parte de los scripts viene del kit MIT de Nate Herk (`LICENSES/MIT-starter-kit.txt`); DM Sans
es OFL. Créditos y licencias: `README.md` de esta carpeta.

**Para las especificaciones de cada formato** (tamaños, curvas, tiempos, la receta del vidrio, trampas que tiran un
render, rutas de Tella, B-roll de stock y B-roll con IA) leer la sección correspondiente de
`referencias/original/youtube-edit/SKILL-original.md`. Este archivo manda donde difieren.

## Qué cambió respecto del original

| Tema | Original | Acá |
|---|---|---|
| Idioma | inglés | castellano: retomas, muletillas y marcadores en español, acentos y eñes respetados en todos los scripts (paper-cut, beat-check, phrase-times, verify-render, teardown, stutter-scan) |
| Transcripción | Parakeet por `npx hyperframes transcribe` | `scripts/transcribir.py`: Whisper large-v3 MLX local con `language="es"`, mismo formato `{"words":[{text,start,end}]}` |
| Marcadores de retoma | "cut that", "scratch that", "take two"… | además: «cortá eso», «borrá eso», «toma dos», «pará pará», «arranco/empiezo/lo digo de nuevo, de vuelta, otra vez»; y como oración sola: «de nuevo», «otra vez», «de vuelta», «repito», «perdón» |
| Render final | sin pausa hasta el MP4 | **se frena en el Checkpoint B con la preview abierta hasta que el creador apruebe** |
| Cifras | las que diga el creador | nunca inventadas: si una tarjeta pide un número que no está en los archivos ni se dijo, `[DATO: …]` y se pregunta |
| Piezas | los formatos de compose.py | además `scripts/piezas.py`: equipo, etiqueta de capítulo, mosaico, lista de chequeo, cuenta en tarjetas y reglas de cámara (ver «Piezas propias») |

## Rutas y reglas de trabajo

- Carpeta de trabajo: `W` = una carpeta por video (por ejemplo `videos/<slug>/edicion`). Skill: `SK=.claude/skills/editor-youtube`.
- **Los crudos se leen sin moverlos ni renombrarlos**; todo resultado va a `W`.
- `npx hyperframes` necesita escribir en `~/.npm` y abrir un puerto local: si un sandbox lo frena con `EPERM`, correrlo fuera.
- Copy en pantalla sin emojis y sin palabras de humo («revolucionario», «brutal»). Si hablás con voseo, el texto en pantalla también.

## Setup (primer uso y después de actualizar)

| Hace falta | Chequeo |
|---|---|
| Node 22+, HyperFrames CLI | `node -v`, `npx hyperframes --version`, `npx hyperframes doctor` |
| FFmpeg y ffprobe | `ffmpeg -version` |
| Python 3 con numpy | lo usan `sync-tracks`, `tighten-cut`, `sliver`, `edge-audit`, `dead-air` |
| Whisper MLX | `pip install mlx-whisper` (Mac con Apple Silicon) |
| auto-editor | `auto-editor --version` (si falta, `pip install auto-editor`) |
| Chrome | snapshots y capturas |
| GSAP local (opcional) | si no está en `$SK/assets/vendor/gsap.min.js`, compose.py usa el CDN |

Tests (terminan en `OK`; los de ffmpeg se saltean solos si falta):

```bash
python3 -m unittest discover -s .claude/skills/editor-youtube/scripts/tests -t .claude/skills/editor-youtube/scripts
```

Incluye `test_paper_cut_es.py` (marcadores, muletillas, acentos) y `test_piezas.py` (piezas y cámara). Correrlos después
de tocar cualquier script.

**Qué no viene:** sonidos, imágenes, logos ni footage. Van en una carpeta compartida que compose.py copia con
`--shared DIR` (`DIR/sfx/`, `DIR/img/`, `DIR/img/thumbs/`). Sonidos: la librería gratis de HyperFrames (Pixabay, sin
atribución) o una librería que tengas contratada.

## Las rutas

| Entrada | Ruta |
|---|---|
| Un corte plano (sin zooms, subtítulos ni transiciones; 4K mejor) | Pipeline |
| Un crudo de 1 a 3 min (hook, intro de sección) | Etapa de corte → `storyboard.json` → `compose.py` → `snap-beats.py` → Checkpoint B |
| Varios crudos de un video | `ingest.py` (orden y unión en `source.mp4`) → lo mismo sobre `source.mp4` |
| Un tramo largo a cámara (más de 3 min) | Etapa de corte + `stutter-scan.py` + `CUT-REVIEW.html` en el Checkpoint A → storyboard con la doctrina de largo → `gap-scan.py` + `beat-check.py` → render por sección |
| Tutorial con pantalla y cara en dos archivos (Cap, OBS, QuickTime) | `sync-tracks.py` → etapa de corte sobre la cara → la pantalla como `clip` a cuadro completo |
| Tutorial grabado en Tella | ruta Tella del original (necesita tu cuenta de Tella y el conector) |
| Video completo (hook + intros + secciones + tutoriales) | `assemble.py` → un master 4K nivelado, con capítulos |
| Canal de referencia | `teardown.py` |

**Dos checkpoints por video; lo demás corre solo.**
- **A, el corte:** `PAPER-CUT.md` (más `CUT-REVIEW.html` si es largo). Se responde en palabras («dejá la toma
  anterior de la frase del estudio»).
- **B, el plan:** `storyboard.json` + `snaps/sheet.png` + la preview abierta. **Acá se frena:** el render 4K final
  sale recién con el OK sobre la preview.

**Gate del hook** (en el Checkpoint B):
- Los primeros 3 s convencen de mirar hasta el final; el primer cuadro es una imagen con sentido.
- Funciona sin sonido: el primer overlay dice la promesa solo, y la primera palabra no queda tapada por nada.
- La promesa tiene un momento de pago: `"loops": [{"question": "...", "planted": 2.1, "payoff": 412.0}]`,
  chequeado en el master. Un loop principal abierto a la vez y uno secundario como máximo.

## Grabar para que el corte funcione

- 4K a 30 fps (29,97 sirve), color estándar, plano (sin zooms ni subtítulos de cámara), micrófono en cada archivo,
  un encuadre por sesión, un segundo de silencio en cada punta. 1080p se ablanda pasado ~112% de zoom; 4K aguanta 200%.
- **¿Te trabaste? Pausá unos dos segundos y repetí la oración entera desde la primera palabra.** Gana la última toma.
  Repetí la oración completa si un número, nombre o precio salió mal. «Cortá eso» saca el tramo.
- Nada de pizarras habladas ni notas para vos (son voz y quedan); aplaudí o levantá dedos. Decí las listas como
  listas, nombrá las herramientas en voz alta (los logos salen del nombre), decí la plata entera («mil dólares por
  mes», nunca «1K»), dejá la pausa después de un chiste y cerrá cada segmento con su frase de salida.
- Tutoriales en dos archivos: cara y pantalla a la vez, los dos con micrófono, un aplauso, el mismo nombre base.

## Etapa de corte (crudo → corte plano)

Cada línea es un comando aparte. `<crudo>` es la ruta del archivo de cámara; `<segundos>` sale de
`ffprobe -v error -show_entries format=duration -of csv=p=0 <crudo>`.

```bash
ffmpeg -y -v error -i <crudo> -vn -acodec pcm_s16le -ar 16000 -ac 1 W/audio-raw.wav
python3 .claude/skills/editor-youtube/scripts/transcribir.py --audio W/audio-raw.wav --out W/transcript-raw.json --txt --prompt "nombres propios del video"
auto-editor <crudo> --edit audio:-30dB --margin 0.12s,0.35s --export v1 -o W/speech.v1
python3 .claude/skills/editor-youtube/scripts/paper-cut.py --transcript W/transcript-raw.json --duration <segundos> --out-dir W --speech W/speech.v1
```

Leer `PAPER-CUT.md`; corregir malas lecturas con `hand-cut.py`. Después, en este orden:

```bash
python3 .claude/skills/editor-youtube/scripts/tighten-cut.py --audio W/audio-raw.wav --cut-list W/cut-list.json --out W/cut-list.json
python3 .claude/skills/editor-youtube/scripts/sliver.py --cut-list W/cut-list.json --audio W/audio-raw.wav --fix
python3 .claude/skills/editor-youtube/scripts/edge-audit.py --audio W/audio-raw.wav --cut-list W/cut-list.json --transcript W/transcript-raw.json --fix
python3 .claude/skills/editor-youtube/scripts/edge-audit.py --audio W/audio-raw.wav --cut-list W/cut-list.json --transcript W/transcript-raw.json
python3 .claude/skills/editor-youtube/scripts/apply-cut.py --input <crudo> --cut-list W/cut-list.json --out W/public/input-video.mp4
ffmpeg -y -v error -i W/public/input-video.mp4 -vn -acodec pcm_s16le -ar 16000 -ac 1 W/audio.wav
python3 .claude/skills/editor-youtube/scripts/transcribir.py --audio W/audio.wav --out W/transcript.json
python3 .claude/skills/editor-youtube/scripts/dead-air.py W --plan
```

Por cada rango que proponga `dead-air`: `patch-cut.py --cut-list W/cut-list.json --drop-flat A-B`, `edge-audit`
hasta 0, `apply-cut`, retranscribir y `dead-air` de nuevo hasta que imprima 0 pausas.

Qué hace cada pieza y dónde se equivoca: ver «Cut stage» en el original. Lo que cambia en castellano:
- **paper-cut** reconoce las retomas por palabras repetidas y oraciones parecidas; con acentos compara bien
  («está» ya no se lee «est»). Una toma posterior que sólo suma una muletilla adelante («Bueno, …», «Eh, …»,
  «Entonces, …») pierde contra la toma limpia anterior.
- **Malas lecturas típicas** (corregir con `hand-cut.py --keep A-B`): una enumeración leída como reinicios
  («velas, jabones, remeras»); una retoma con el número equivocado; varias retomas sin pausa que Whisper juntó en
  una sola oración.
- **Bordes:** los inicios salen de la transcripción y los finales del audio. Whisper también estira la última
  palabra hacia la pausa: los silencios nunca salen de los huecos entre palabras. Auditar cada borde por el audio.
  Si Whisper ubica mal una palabra corta repetida, `ffmpeg -af silencedetect` da los arranques reales de la voz.
- **Aire muerto:** ninguna pausa de más de 0,40 s después de una oración (0,45 s en el resto); `--keep T` protege
  una pausa a propósito.

## Pipeline (corte plano → preview → 4K)

1. Probe, audio 16 kHz y `transcribir.py` sobre el corte plano.
2. Recodificar a la resolución de origen con keyframes densos (la etapa de corte ya lo hace): comando en «Pipeline»
   del original.
3. Sólo si hay texto detrás de la persona: `npx hyperframes remove-background W/public/input-video.mp4 -o W/public/subject-matte.webm --quality best`.
4. Storyboard → piezas → compose → controles → snapshots:
   ```bash
   python3 .claude/skills/editor-youtube/scripts/compose.py --spec W/storyboard.json --out W/public --shared <carpeta de assets>
   npx hyperframes check W/public
   python3 .claude/skills/editor-youtube/scripts/beat-check.py --index W/public/index.html --transcript W/transcript.json
   python3 .claude/skills/editor-youtube/scripts/snap-beats.py --project W
   ```
   Para largos además `gap-scan.py --index W/public/index.html`. Si el storyboard usa piezas propias, pasarlo antes
   por `piezas.materializar` (ver abajo).
5. **Checkpoint B:** leer `snaps/sheet.png`, abrir la preview (`npx hyperframes preview W/public`) y frenar. Nada de
   render final sin OK.
6. Con el OK, render 4K (la composición 1920×1080 sale al doble; `--gpu` ignora CRF, por eso el bitrate):
   ```bash
   npx hyperframes render W/public --resolution 4k --video-bitrate 45M --gpu --workers 4 -o W/output-4k-raw.mp4
   ffmpeg -y -v error -i W/output-4k-raw.mp4 -c copy -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +write_colr+faststart W/output-4k.mp4
   python3 .claude/skills/editor-youtube/scripts/verify-render.py --render W/output-4k.mp4 --index W/public/index.html
   ```
   Sin codificador por hardware, sacar `--gpu`. `verify-render` con salida 1 = no se entrega.

## El compositor, la cámara, el ritmo y el sonido

Tal cual el original («The composer», «Format library», «When two formats compete», «Long-form doctrine»,
«Camera», «Pacing», «Sound», «Animating glass», «Traps that waste a render»). Lo esencial:

- **El storyboard es la fuente:** retimear una tarjeta es cambiar un número y reconstruir. Cada beat lleva `anchor`
  (la frase dicha, tal como se dijo); `beat-check` exige que entre entre 0,10 s después y 0,60 s antes.
- **Nunca el mismo recurso dos veces seguidas**; compose.py imprime los conteos y avisa.
- **Largo:** un mundo persistente; la cara no es el fondo por defecto (40% o más de cada tramo a cuadro completo);
  nada de paneles de lista en el cuerpo; unos 7 overlays y 7 movimientos de cámara cada 90 s; ningún tramo sin
  movimiento de más de 15 s en los primeros 90 s, 20 s después y 30 s nunca.
- **Cámara anclada arriba** (`52% 0%` centrado, `38% 0%` si la persona está a la izquierda); punch 118–125% en
  0,32 s; creep 110–112% en 5–10 s; vuelta a 100% en cada corte.
- **Sonido: silencio por defecto.** Un sonido se gana su lugar si algo en pantalla lo haría: tipeo al tipear (0,22),
  pop cuando cae un logo (0,34), click en cada click de cursor (0,28), cha-ching apenas audible para plata (0,07).
  **Nunca un whoosh bajo texto.** Música: algo con tensión bajo el hook y lo-fi muy bajo después, con ducking.
- **Copy en pantalla:** formato 2 (línea inferior) por defecto, 100 px/700, la frase clave en violeta (ámbar para
  plata). Plata escrita entera en los números grandes, siempre con cifras reales.

## Lo que aprendimos al editar un largo entero con esta skill

Reglas que salieron de comparar cuadro a cuadro contra el video de referencia del autor:

- **Una frase en pantalla dura pocos segundos** (de 2 a 5). Si la voz sigue con la idea, la idea se arma en pasos
  (`pipeline`) o en píldoras que entran con cada palabra; nunca una frase fija de 12 o 20 s.
- **Pocas palabras en color:** de 1 a 3 por frase. Frases de 7 palabras como máximo; píldoras de 1 a 3, dos por lado.
  `piezas.lint` lo avisa.
- **La cámara nunca corta un objeto.** Cada pose deja cada objeto entero adentro o entero afuera; el título fijo de
  un `world` es una franja donde no entra nada; nunca se ve fuera del lienzo. `piezas.encuadrar` corrige las poses.
- **Una ventana se mira entera.** Acercarse a un objeto dentro de una ventana deja una píldora sola sobre negro y
  corta el marco: plano entero y empuje lento (`piezas.ventana_entera`).
- **Las cuentas van en tarjetas a cuadro completo y en el orden en que se dicen** (`piezas.ecuacion`). La tira
  inferior de `equation` se sale del cuadro con términos largos.
- **Lo que es real se muestra real:** si decís «el crudo de la intro», va un cuadro de ese crudo, no una tarjeta
  genérica. Si una pantalla se reconstruye en vectores, lleva un rótulo que lo diga.
- **Ninguna pantalla vacía:** un cuadro completo entra medio segundo antes de su primer objeto, y su cámara se corre
  con él (un gesto de cámara a la vez).
- **Un efecto de sonido por cada cosa que entra** en el hook y en las piezas a cuadro completo, con el volumen bajo.

## Piezas propias (`scripts/piezas.py`)

Formatos que compose.py no trae. Cada función devuelve un beat; `piezas.materializar(sb)` los convierte en
`raw_html` / `raw_js` antes de llamar a compose.py. Detalle y ejemplos en `referencias/piezas.md`.

| Pieza | Para qué |
|---|---|
| `equipo(t_in, t_out, activo, intro, ahora, total, anchor, nuevos_at)` | Grilla de 4 + 3 (o 5 + 4) tarjetas numeradas que vuelve en cada sección; la activa se enciende en violeta. Editá `ROLES` |
| `tag(n, de, etiqueta, t_in, t_out)` | Etiqueta de capítulo arriba a la derecha, con puntos de avance |
| `mosaico(id, imagenes, t_in, t_out)` | Cuatro cuadros del propio video alrededor de la cabeza, para la apertura |
| `controles(id, titulo, filas, t_in, t_out)` | Lista de chequeo; cada fila entra con la voz y se tilda |
| `ecuacion(id, terminos, t_in, t_out, anchor)` | Cuenta en tarjetas a cuadro completo (devuelve un `world`) |
| `centrar`, `ventana_entera`, `encuadrar`, `lint` | Reglas de cámara y de estilo para los `world` y las frases |

**Apertura (`scripts/piezas_intro.py`).** Para los primeros ~40 s: `sin_editor`, `resalta`, `preview_vivo`,
`crudo_video`, `neon_trio`, `lente` y `final_nivel`, con los textos como parámetros. Las frases (`line`) entran
letra por letra con la voz: `scripts/word-times.py` les pone la hora de cada palabra. Las píldoras aceptan
`"size": "xl"`. Paleta: violeta claro `#B794FF` de acento y violeta `#9B6BFF` de segundo tono. Detalle en
`referencias/apertura.md`.

### Ajustes de la revisión del 018 — notas del 11/12

- Las tarjetas `world` ajustan su pila completa (ícono, título y subtítulo) a la
  altura escrita en `w`/`h`. El motor mide el contenido con las fuentes locales,
  permite el salto de línea y reduce tipografía y separaciones cuando hace falta.
  Revisar las de 420 × 250 y 640 × 210 además de las de 300 × 300.
- Un `chat` puede llevar `"ui": "claude-desktop"` y `"frame": "window"`: interfaz
  basada en la app real, fondo neutro, caja de entrada, controles y envío coral.
  Los mensajes se escriben en el campo; la variante genérica sigue disponible.
  Las conversaciones reconstruidas se identifican como tales.
- Un nodo `world` acepta `"kind": "video"`, `src`, `w`, `h`, `at` y
  `media_start`. Se declara como medio en el HTML, con ID estable y silenciado;
  la voz sigue en la pista principal. Sirve para mostrar un crudo reproduciéndose.
- Para un recuadro de cara, usar el mismo reloj del montaje y elegir la mirada
  en el original. No congelar la cara ni reproducir otra frase sobre esa voz.
- La música del 018 reutiliza la cama sintetizada local del 014. El archivo de
  cama se atenúa por la voz con sidechain; no lleva una copia de la voz dentro.
  Esta decisión del 018 no agrega música ni descargas a otros proyectos.

Los ejemplos y las preferencias que guardes pertenecen a tu proyecto. Las capturas,
recortes y tiempos del video 018 no se incluyen como contenido genérico de la skill.

## Ensamblado y entrega

`assemble.py --manifest W/assembly.json --out W/entregas/<slug>-full-4k.mp4 --gpu` → master 4K a −14 LUFS,
`ASSEMBLY.md` y `chapters.txt` (para la descripción). El master nunca se edita a mano: se cambia el manifiesto y se
corre de nuevo. Al entregar: `STORYBOARD.md` (`storyboard-md.py`), `PAPER-CUT.md` si salió de un crudo y las
preocupaciones propias (una tarjeta que dura de más, una palabra que se perdió).

## Teardown

Cada dos videos, medir dos videos recientes de un canal de referencia contra los dos últimos tuyos con
`teardown.py` (bajar con `yt-dlp` sólo para análisis privado; si la descarga se rechaza, no forzarla). Cada brecha
se vuelve una regla acá. Nunca afirmar que se escuchó audio a partir de números de forma de onda.

## Que la skill siga aprendiendo

- Después de cada entrega: tu nota → cambiar el storyboard (un número) o el formato (una regla) → reconstruir →
  snapshot → preview.
- **«Guardalo en la skill»:** escribir la nota como una regla en la sección que corresponde de este archivo. Si
  contradice una vieja, reemplazarla. Si cambia el look, actualizar también `STYLE-GUIDE.md` en `referencias/` y los
  tokens `:root` de `scripts/compose.py`. Registrar la fecha y el video del que salió.
- Un formato nuevo empieza con una hoja de estados (qué hay en pantalla en cada estado y cómo cambia), se construye a
  esa hoja y suma un test en `scripts/tests/`.
