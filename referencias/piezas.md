# Piezas propias (`scripts/piezas.py`)

Formatos que `compose.py` no trae. Salieron de editar un video largo entero con esta skill y compararlo cuadro a
cuadro contra el video de referencia del autor de la skill original. Todos escriben HTML y JS crudos (`raw_html` /
`raw_js`) que compose.py incrusta tal cual, con el mismo timeline `tl`.

## Cómo se usan

En el script que arma tu `storyboard.json`:

```python
import sys
sys.path.insert(0, ".claude/skills/editor-youtube/scripts")
import piezas

sb = {"video": "input-video.mp4", "beats": []}
B = sb["beats"]
B.append(piezas.equipo(24.3, 40.1, 0, intro=True))                       # la grilla llega tarjeta por tarjeta
B.append(piezas.tag(2, 4, "Mi estilo", 0.2, 3.8))                         # capítulo 2 de 4
B.append(piezas.controles("ck", "Lo que revisa antes de entregar", [
    ("Resolución", "3840 × 2160", 8.3), ("Volumen", "−14 LUFS", 9.1)], 7.9, 12.8))
B.append(piezas.ecuacion("eq", [("Plan mensual", 9.9, "", "money"), ("÷", 18.4, "op"),
                                ("Todo lo que hago", 11.0, "", "folder"), ("=", 19.5, "op"),
                                ("Costo por video", 23.4, "em", "video", "una estimación")], 9.5, 24.0, "es el plan"))

for b in B:
    if b["type"] == "world":
        piezas.centrar(b)
        piezas.ventana_entera(b)
        piezas.encuadrar(b)
for aviso in piezas.lint("seccion", sb):
    print(aviso)
piezas.materializar(sb)            # siempre al final: deja en beats sólo formatos que compose.py conoce
```

Las horas son segundos sobre el corte plano. Sacalas de la transcripción (`phrase-times.py`) y anclá cada pieza a
la frase que la nombra. `beat-check` no ve las piezas materializadas: miralas en los snapshots (`--at <segundo>`).

## Las piezas

### `equipo`
Grilla centrada de tarjetas numeradas: 4 + 3 si son siete, 5 + 4 si son nueve. Cada una tiene número, nombre y un
recuadro punteado con ícono y herramienta. Los que todavía no se presentaron van con el nombre borroso; los ya
vistos, apagados; el activo se enciende en violeta y la cámara se acerca apenas (4 %), sin cortar ninguna tarjeta.

- Editá `ROLES` (nombre, herramienta, clave de `ICONOS`) con tus partes: roles, pasos, módulos.
- `activo=0`: ninguna encendida (la presentación). `intro=True`: llegan una a una.
- Para volver al mapa al abrir cada sección: `equipo(t_in, t_out, n)` con el número de la sección.
- `nuevos_at`: con `total=9`, las tarjetas 8 y 9 suben a esa hora (cuando la voz las presenta).

### `tag`
Etiqueta de capítulo arriba a la derecha: puntos de avance (los pasados en blanco, el actual en violeta) y el nombre.
Va al comienzo de cada tramo de un video con capítulos.

### `mosaico`
Cuatro cuadros del propio video a los costados de la cabeza, para los primeros segundos: muestran qué vas a ver.
Usá cuadros reales del video (exportá los snapshots de otras secciones), no capturas de otro lado.

### `controles`
Lista de chequeo en una caja: cada fila (control y valor) entra con la voz y se tilda en violeta; la última queda
remarcada. Los valores tienen que ser reales.

### `ecuacion`
Una cuenta en tarjetas a cuadro completo, con los signos grandes entre ellas. El resultado (`"em"`) se enciende.
Poné las horas en el orden en que se dicen: si la voz nombra primero el segundo término, aparece primero.

## Reglas de cámara

- **`encuadrar(b)`**: cada pose de la cámara de un `world` deja cada objeto entero adentro o entero afuera, con el
  objeto foco adentro; el título fijo es una franja de 170 px donde no entra nada; nunca se ve fuera del lienzo.
  Busca la pose válida más parecida a la pedida (mismo zoom o un poco menos) y devuelve cuántas cambió.
- **`ventana_entera(b)`**: un `world` con `window` se mira entero con un empuje lento al 104 %.
- **`centrar(b)`**: si el estado final del `world` queda corrido a un lado, lo lleva al centro.

## Estilo

**`lint(nombre, sb)`** avisa: más de 3 palabras en color o más del 60 % de la frase en color, frases de más de 7
palabras, píldoras de más de 4 palabras y más de dos píldoras por lado.

Tests: `scripts/tests/test_piezas.py`.
