# Editor YouTube — skill en castellano

La skill de edición que uso con Claude Code: corta retomas y pausas, prepara
animaciones con HyperFrames y GSAP, sincroniza la gráfica con la voz y arma una
preview para revisar antes del render final.

Podés instalarla en una carpeta propia, pasarle tus grabaciones y guardar tus
preferencias para los próximos videos. Incluye los scripts y las instrucciones;
Claude Code coordina el trabajo sobre tu computadora.

**[Descargar el ZIP](https://github.com/axellaban/editor-youtube/archive/refs/heads/main.zip)** ·
[Ver la skill](SKILL.md) · [Canal de Axel Laban](https://www.youtube.com/@soyaxellaban)

## Instalación sin terminal

1. Descargá el ZIP y descomprimilo. La carpeta se llama `editor-youtube-main`.
2. Abrí con Claude Code la carpeta donde querés trabajar con tus videos.
3. Pasale la ruta de la carpeta descargada y pegá este pedido:

> Leé la skill editor-youtube que descargué y su README. Instalá una copia en
> `.claude/skills/editor-youtube/` dentro de este proyecto. Conservá los créditos
> y las licencias. Comprobá las dependencias, prepará un entorno de Python para
> este proyecto y ejecutá los tests. Usá mis rutas y mis grabaciones: preguntame
> lo que falte para adaptarla a mi equipo antes de editar.

4. Abrí una sesión nueva de Claude Code en ese proyecto y empezá con un clip corto.

## Instalación con Git

Desde la carpeta de tu proyecto:

```bash
mkdir -p .claude/skills
git clone https://github.com/axellaban/editor-youtube.git .claude/skills/editor-youtube
```

Después pedile a Claude Code que lea la skill, compruebe las dependencias y
ejecute los tests antes del primer trabajo.

## Tu primer video

Pasale una ruta real al archivo y este pedido:

> Usá la skill editor-youtube para editar esta grabación: [ruta a tu video].
> Transcribila en castellano y sacá las retomas, conservando la última toma
> limpia de cada oración. Mostrame primero el corte. Después prepará las
> animaciones ancladas a lo que digo y una preview completa con audio.
> Esperá mi aprobación antes del render final. Conservá el crudo original.

La skill trabaja en dos revisiones: primero elegís las tomas del corte;
después revisás la preview con imagen, animación y sonido. El render final sale
cuando lo aprobás.

## Cómo darle tu estilo

Las correcciones se hacen sobre momentos concretos del video. Por ejemplo:

> En 0:24 estoy explicando un botón. Acercá la captura para que se lea y
> sostené ese encuadre hasta que termine de explicarlo.

Cuando la corrección te guste:

> Guardá este criterio en mi skill para los próximos videos. Si contradice
> una instrucción anterior, actualizala y mostrame cómo quedó escrita.

Podés cambiar colores, tipografía, ritmo, encuadres, subtítulos y sonido. La
versión incluida usa vidrio y violeta. Los textos y las preferencias de tu
proyecto se adaptan a vos.

## Qué necesitás

| Herramienta | Para qué se usa |
|---|---|
| Claude Code en modo local | Leer la skill, coordinar los pasos y ejecutar herramientas |
| Node.js 22 o superior | HyperFrames y sus comandos de preview/render |
| FFmpeg y ffprobe | Cortar, convertir, sincronizar y comprobar medios |
| Python 3 con NumPy | Scripts de corte y controles |
| auto-editor | Detectar los tramos con voz en el flujo de corte |
| Chrome | Capturas y composición de HyperFrames |
| mlx-whisper | Transcripción local incluida, en Mac con Apple Silicon |

**La transcripción incluida está pensada para Mac con Apple Silicon.** En
Windows, Linux o Mac Intel hay que reemplazar ese paso por un transcriptor que
genere el mismo JSON de palabras con `text`, `start` y `end`. El resto del flujo
también se debe comprobar en ese equipo; no se probó aquí en esos sistemas.

Las comprobaciones de esta versión se hicieron con **HyperFrames 0.8.149**.
Podés fijar esa versión al correr los comandos:

```bash
npx --yes hyperframes@0.8.149 --version
```

Claude Code, los modelos y otros servicios que elijas tienen sus propios costos.
Descargar esta skill no incluye una suscripción ni créditos de esas herramientas.

## Qué incluye

- `SKILL.md`: procedimiento completo, checkpoints y criterios de edición.
- `scripts/`: transcripción, corte, composición, cámara, sonido y verificaciones.
- `scripts/piezas.py` y `scripts/piezas_intro.py`: piezas de animación reutilizables.
- `scripts/tests/`: pruebas de los scripts.
- `assets/fonts/`: DM Sans con su licencia.
- `referencias/`: documentación de los formatos, las piezas y sus fuentes.

Las tarjetas ajustan su contenido al tamaño de la caja. El compositor incluye
chat con interfaz de Claude Code, video dentro de un pizarrón y piezas de apertura.

Para música, efectos, logos, capturas y grabaciones se usan tus archivos. Esos
recursos no vienen dentro del repositorio. Tampoco se necesitan las carpetas
privadas de mi canal.

## Comprobar la instalación

Desde la raíz de tu proyecto, con el Python que tenga las dependencias:

```bash
python3 -m unittest discover -s .claude/skills/editor-youtube/scripts/tests -t .claude/skills/editor-youtube/scripts
```

Algunas pruebas dependen de FFmpeg o de otras herramientas y se omiten si faltan.
Que pasen los tests no reemplaza revisar el corte, la preview y el MP4 exportado.

## Créditos y licencias

Esta adaptación en castellano es de **Axel Laban**. Parte de `youtube-edit`, del
kit «WeAreNoCode YouTube Editor» de **Christian Peverelli**. Sus referencias y
créditos se conservan en [`referencias/original/`](referencias/original/).

Parte de los scripts procede del starter kit de **Nate Herk**, con
[licencia MIT](referencias/original/LICENSES/MIT-starter-kit.txt).
**DM Sans** se distribuye con la
[SIL Open Font License](referencias/original/LICENSES/OFL-DM-Sans.txt).
Esas licencias identifican los componentes que cubren; no se extienden como una
licencia general a todo el material de terceros incluido.

Conservá los avisos y los créditos cuando copies o adaptes sus componentes.
