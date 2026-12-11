# Apertura: piezas, frases cinéticas y paleta violeta

Lo que se agregó a la skill al pulir la apertura (los primeros ~40 s) de un video largo.

## Paleta

- Acento principal: violeta claro `#B794FF` (en el código el token se sigue llamando «cyan»).
- Segundo tono: violeta `#9B6BFF`. Texto oscuro sobre el acento: `#160a33`. Ámbar `#FFB904` sin cambios.

## Frases cinéticas (`line`)

Cada palabra entra cuando se dice: sus letras llegan escalonadas desde la derecha, de borrosas a nítidas.
`compose.py` lo hace solo en toda `line` sin `shimmer`. Para engancharlo a la voz:

    python3 scripts/word-times.py --transcript W/transcript.json --storyboard videos/<p>/storyboard.json

Sin `words_at`, las palabras se escalonan cada 0,14 s.

## Píldoras grandes

`pills` acepta `"size": "xl"`: letra grande con fondo oscuro, para dos o tres palabras que tienen que leerse de lejos.

## Piezas (`scripts/piezas_intro.py`)

Todas a cuadro completo, deterministas, y `piezas.materializar` las convierte. Los textos son parámetros.

| Pieza | Para qué |
|---|---|
| `sin_editor(id, in, tacha, out, visor, pedido)` | Un editor cargado entra en 3D, se desarma en `tacha` y queda un pedido que se tipea y se envía |
| `resalta(id, in, marca, out, doc)` | Documento a cuadro completo; en `marca` el marcador resalta la frase clave y la cámara se acerca |
| `preview_vivo(id, in, out, preview)` | Navegador en 3D con tres tarjetas que se arman y se conectan |
| `crudo_video(id, in, resultado, out, crudo, video, pasos, etiquetas)` | Un crudo se abre en tres pasos y llega al video terminado |
| `neon_trio(id, in, out, items)` | Tres íconos de línea neón que se dibujan, cada uno con su palabra |
| `lente(id, in, cierre, out, cx, cy)` | Marco de puntos que encuadra la cara y se cierra hasta negro (transición) |
| `final_nivel(id, in, out, palabras, imagenes)` | Pared 3D de cuadros del video; la frase se enfoca palabra por palabra y la última estalla |

Las imágenes van en `public/` como JPEG chico (HyperFrames rechaza archivos de más de 2 MB).
Tests: `scripts/tests/test_piezas_intro.py`.

## El resto del video, al nivel de la apertura

`compose.py` aplica solo, en cada escena a cuadro completo del cuerpo, el mismo tratamiento:

- **Foco**: la escena entra desde un desenfoque y sale hacia uno antes del corte.
- **Fondo vivo**: luz violeta que se desplaza despacio y partículas que flotan (deterministas, sin `Math.random`).
- **Vestirse al entrar**: cada tarjeta, píldora o nodo entra con un pequeño rebote; sus íconos de línea
  se dibujan con un brillo violeta que se apaga y las letras de su etiqueta llegan una por una.
- **Mapa desde el corte**: en `pipeline` y `world`, lo que todavía no llegó se ve como un contorno
  punteado; cada parte rellena su contorno cuando se la nombra. Para quitarlo en un nodo: `"no_ghost": true`.
- **Mensajes y documentos**: los mensajes de `chat` aterrizan desde un desenfoque; el `doc` se inclina
  hacia arriba al entrar y sus párrafos llegan de a uno.

Las piezas propias en `raw_html` no lo reciben salvo que su host lleve `data-fx="1"`.

### Un pizarrón que vuelve

Cuando grabaste leyendo y no querés aparecer tanto, los tramos de cara pueden pasar a un pizarrón: un mismo
`world` que vuelve cada vez que la cara se vería, con lo dicho hasta ahí. Para que se lea como el mismo pizarrón:

- Las cosas no cambian de lugar de una vuelta a otra.
- Lo que ya estaba lleva `"still": true`: está desde el corte, con su vidrio, sin entrar de nuevo.
- La cámara arranca en la pose en que había quedado, va a lo que entra, se aleja para mostrar todo y vuelve a avanzar.

Las frases y píldoras que iban sobre la cara se escriben en el pizarrón con su palabra. Cada pantalla que pasó deja
una tarjeta de repaso con los rótulos que ya mostró, sin nada nuevo.
