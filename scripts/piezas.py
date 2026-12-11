"""Piezas que compose.py no trae, hechas al editar un video largo con esta skill (ver `referencias/piezas.md`).

Piezas (cada función devuelve un beat; `materializar` lo convierte en HTML/JS antes de llamar a compose.py):
- `equipo`: grilla centrada de 4 + 3 tarjetas numeradas (5 + 4 si son nueve): número, nombre y un recuadro punteado con
  ícono y herramienta. Los que todavía no se presentaron van borrosos; el que se nombra se enciende en violeta. Sirve para
  cualquier lista de partes que vuelve a lo largo del video (roles, pasos, módulos). Editá `ROLES`.
- `tag`: etiqueta de capítulo arriba a la derecha, con puntos de avance («2 de 4»).
- `mosaico`: cuatro cuadros del propio video alrededor de la cabeza, para la apertura.
- `controles`: lista de chequeo; cada fila entra con la voz y se tilda.
- `ecuacion`: una cuenta en tarjetas a cuadro completo (devuelve un `world` normal de compose.py).
- Las piezas de la apertura (`sin_editor`, `resalta`, `preview_vivo`, `crudo_video`, `neon_trio`, `lente`, `final_nivel`)
  viven en `piezas_intro.py`; `materializar` también las convierte.

Reglas de cámara para los `world` (llamar antes de escribir el storyboard):
- `centrar`: si el estado final queda corrido a un lado, lo lleva al centro.
- `ventana_entera`: un `world` con `window` se mira entero, con un empuje lento.
- `encuadrar`: cada pose de cámara deja cada objeto entero adentro o entero afuera, nada bajo el título y nada fuera del lienzo.
- `lint`: avisa frases largas, demasiadas palabras en color y píldoras largas.

Uso típico, sobre el dict del storyboard ya armado:

    import piezas
    for b in sb["beats"]:
        if b["type"] == "world":
            piezas.centrar(b); piezas.ventana_entera(b); piezas.encuadrar(b)
    print("\\n".join(piezas.lint("seccion", sb)))
    piezas.materializar(sb)          # último paso: después compose.py recibe sólo formatos que conoce

Todo se escribe en `raw_html` / `raw_js`; la variable `tl` es la del timeline de compose.py.
"""
import json
import math

ICONOS = {   # trazos de 64 x 64, mismo dibujo que compose.py
    "code": "M22 18 8 32l14 14 M42 18l14 14-14 14 M36 12 28 52",
    "wave": "M8 32h4 M18 24v16 M26 14v36 M34 20v24 M42 10v44 M50 22v20 M58 32h-2",
    "bolt": "M36 4 14 36h16l-4 24 22-32H32z",
    "globe": "M32 6a26 26 0 1 0 .01 0z M6 32h52 M32 6c-9 8-9 44 0 52 M32 6c9 8 9 44 0 52",
    "screen": "M6 10h52v34H6z M22 54h20 M32 44v10",
    "note": "M24 48V12l26-6v36 M24 48a7 6 0 1 1-.01 0z M50 42a7 6 0 1 1-.01 0z",
    "flag": "M14 58V6 M14 8h34l-8 12 8 12H14",
    "eye": "M4 32c8-12 17-18 28-18s20 6 28 18c-8 12-17 18-28 18S12 44 4 32z M32 24a8 8 0 1 0 .01 0z",
    "scissors": "M18 14a8 8 0 1 0 .01 0z M18 50a8 8 0 1 0 .01 0z M24 20l30 26 M24 44l30-26",
}

# Nombre, herramienta, ícono (una clave de ICONOS). Es el equipo del video donde nació la pieza: cambialo por el tuyo.
# Con 7 o menos se arma 4 + 3; con 8 o 9, 5 + 4 (los que pasan de 7 pueden entrar después con `nuevos_at`).
ROLES = [
    ("El editor", "Claude Code", "code"),
    ("El transcriptor", "Whisper", "wave"),
    ("El animador", "HyperFrames", "bolt"),
    ("El investigador", "El navegador", "globe"),
    ("El editor de pantalla", "Dos archivos", "screen"),
    ("El sonido", "Efectos y mezcla", "note"),
    ("El finalizador", "FFmpeg", "flag"),
    ("El revisor", "Slop Monstruo", "eye"),
    ("Los shorts", "OpenShorts", "scissors"),
]

CSS = """
<style>
  .eq-stage { position:absolute; inset:0; }
  .eq-cam { position:absolute; left:0; top:0; width:1920px; height:1080px; }
  .eq-c { position:absolute; width:400px; height:338px; border-radius:24px; background:rgba(255,255,255,.035);
    border:2px solid rgba(255,255,255,.16); box-shadow: 0 30px 80px rgba(0,0,0,.45); opacity:0; }
  .eq-c .no { position:absolute; left:28px; top:22px; font-weight:700; font-size:22px; letter-spacing:.04em; color:rgba(255,255,255,.5); }
  .eq-c .rol { position:absolute; left:28px; right:24px; top:54px; font-weight:700; font-size:36px; line-height:1.08; color:#fff; letter-spacing:-.01em; }
  .eq-c .rol.bl { filter: blur(9px); opacity:.55; }
  .eq-c .box { position:absolute; left:24px; right:24px; bottom:24px; height:150px; border-radius:16px; border:2px dashed rgba(255,255,255,.24);
    display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; }
  .eq-c .box svg { width:64px; height:64px; }
  .eq-c .box svg path { fill:none; stroke:#fff; stroke-width:3.5; stroke-linecap:round; stroke-linejoin:round; }
  .eq-c .her { font-weight:700; font-size:24px; color:rgba(255,255,255,.82); line-height:1; opacity:0; }
  .eq-c.dos .rol { font-size:34px; }
  .tg2 { position:absolute; right:56px; top:48px; display:flex; align-items:center; gap:18px; padding:16px 30px 16px 24px; border-radius:999px;
    background:rgba(10,16,32,.62); border:2px solid rgba(255,255,255,.22); box-shadow: 0 18px 50px rgba(0,0,0,.35); opacity:0; }
  .tg2 .pips { display:flex; gap:9px; } .tg2 .pip { width:14px; height:14px; border-radius:50%; background:rgba(255,255,255,.3); }
  .tg2 .pip.done { background:rgba(255,255,255,.88); } .tg2 .pip.now { background:#B794FF; box-shadow:0 0 12px rgba(183,148,255,.9); }
  .tg2 .lb { font-weight:700; font-size:32px; color:#fff; line-height:1; }
  .mo-c { position:absolute; width:520px; height:292px; border-radius:22px; overflow:hidden; opacity:0;
    box-shadow: 0 0 0 3px rgba(255,255,255,.55), 0 30px 80px rgba(0,0,0,.5); }
  .mo-c img { width:100%; height:100%; object-fit:cover; display:block; }
</style>
"""


def _svg(nombre):
    return '<svg viewBox="0 0 64 64"><path d="%s"/></svg>' % ICONOS[nombre]


def equipo(t_in, t_out, activo, intro=False, ahora=None, total=None, anchor="-", nuevos_at=None):
    """Beat propio. `activo` 1..9 (0 = ninguno encendido); `intro`: las tarjetas llegan una a una; `ahora`: cuándo se enciende;
    `nuevos_at`: con total 9, hora en que suben las tarjetas 8 y 9 (la frase que las presenta)."""
    total = total or (9 if activo >= 8 else 7)
    b = {"type": "equipo", "id": "mapa%d" % activo, "in": round(t_in, 2), "out": round(t_out, 2), "activo": activo, "intro": intro,
         "ahora": round(ahora if ahora is not None else t_in + 0.7, 2), "total": total, "anchor": anchor}
    if nuevos_at is not None:
        b["nuevos_at"] = round(nuevos_at, 2)
    return b


def tag(n, de, etiqueta, t_in, t_out, anchor="-"):
    return {"type": "tag2", "id": "tg%d" % n, "n": n, "of": de, "label": etiqueta, "in": round(t_in, 2), "out": round(t_out, 2), "anchor": anchor}


def mosaico(id_, imagenes, t_in, t_out, anchor="-"):
    """Cuatro recuadros con escenas del propio video alrededor de la cabeza (apertura del benchmark). imagenes: rutas en public/."""
    return {"type": "mosaico", "id": id_, "imgs": imagenes, "in": round(t_in, 2), "out": round(t_out, 2), "anchor": anchor}


def _grilla(total):
    filas = [4, 3] if total == 7 else [5, 4]
    W, H, G, GY = (400, 338, 44, 44) if total == 7 else (330, 318, 34, 40)
    alto = len(filas) * H + (len(filas) - 1) * GY
    y0 = (1080 - alto) / 2.0
    pos = []
    for f, n in enumerate(filas):
        ancho = n * W + (n - 1) * G
        x0 = (1920 - ancho) / 2.0
        for i in range(n):
            pos.append((x0 + i * (W + G), y0 + f * (H + GY), W, H))
    return pos


def _host(bid, t_in, t_out, track, inner, wash=True):
    fondo = '<div class="cut"><div class="gridbg"></div>%s</div>' % inner if wash else inner
    return ('    <div class="card-host clip" id="host-%s" data-start="%.3f" data-duration="%.3f" data-track-index="%d" data-unanchored="1"'
            ' style="left:0;top:0;width:1920px;height:1080px;visibility:hidden;opacity:1;"><div class="card">%s</div></div>\n'
            % (bid, t_in, t_out - t_in, track, fondo))


def _equipo_html(b, track):
    bid, t_in, t_out, total, act = b["id"], b["in"], b["out"], b["total"], b["activo"]
    pos = _grilla(total)
    cards, js = "", []
    for i in range(total):
        rol, her, ic = ROLES[i]
        x, y, w, h = pos[i]
        visto = i + 1 < act or (act == 0 and False)
        vivo = i + 1 == act
        cls = "eq-c" + (" dos" if total == 9 else "")
        rol_cls = "rol" + ("" if visto else " bl")
        cards += ('<div class="%s" id="%s-c%d" style="left:%.0fpx;top:%.0fpx;width:%dpx;height:%dpx"><div class="no">%02d</div>'
                  '<div class="%s" id="%s-r%d">%s</div><div class="box" id="%s-b%d">%s<div class="her" id="%s-h%d">%s</div></div></div>'
                  % (cls, bid, i, x, y, w, h, i + 1, rol_cls, bid, i, rol, bid, i, _svg(ic), bid, i, her))
        at = t_in + 0.08 + (0.16 * i if b["intro"] else 0.0)
        if b.get("nuevos_at") and i >= 7:
            js.append("tl.fromTo('#%s-c%d', { opacity: 0, y: 24, scale: .96 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: 'power2.out' }, %.3f);"
                      % (bid, i, b["nuevos_at"] + 0.18 * (i - 7)))
        elif b["intro"]:
            js.append("tl.fromTo('#%s-c%d', { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.45, ease: 'power2.out' }, %.3f);" % (bid, i, at))
        else:
            js.append("tl.set('#%s-c%d', { opacity: 1 }, %.3f);" % (bid, i, t_in))
        if visto:
            js.append("tl.set('#%s-h%d', { opacity: 1 }, %.3f);" % (bid, i, t_in))
            js.append("tl.set('#%s-c%d', { opacity: .78 }, %.3f);" % (bid, i, t_in + 0.01))
    if act:
        k, ta = act - 1, max(b["ahora"], t_in + (0.5 if not b["intro"] else 0.16 * total + 0.4))
        js.append("tl.to('#%s-r%d', { filter: 'blur(0px)', opacity: 1, duration: 0.45, ease: 'power2.out' }, %.3f);" % (bid, k, ta))
        js.append("tl.to('#%s-c%d', { borderColor: 'rgba(183,148,255,0.95)', backgroundColor: 'rgba(183,148,255,0.06)', "
                  "boxShadow: '0 0 60px rgba(183,148,255,0.40), 0 30px 80px rgba(0,0,0,0.45)', duration: 0.45, ease: 'power2.out' }, %.3f);" % (bid, k, ta))
        js.append("tl.to('#%s-b%d', { borderColor: 'rgba(183,148,255,0.85)', borderStyle: 'solid', duration: 0.45 }, %.3f);" % (bid, k, ta))
        js.append("tl.to('#%s-b%d svg path', { stroke: '#B794FF', duration: 0.45 }, %.3f);" % (bid, k, ta))
        js.append("tl.to('#%s-h%d', { opacity: 1, color: '#B794FF', duration: 0.4 }, %.3f);" % (bid, k, ta + 0.15))
        x, y, w, h = pos[k]
        ox, oy = x + w / 2.0, y + h / 2.0
        js.append("tl.set('#%s-cam', { transformOrigin: '%.0fpx %.0fpx', scale: 1 }, %.3f);" % (bid, ox, oy, t_in))
        js.append("tl.to('#%s-cam', { scale: 1.04, duration: %.3f, ease: 'power1.inOut' }, %.3f);" % (bid, max(0.6, t_out - ta), ta))
    inner = '<div class="eq-cam" id="%s-cam">%s</div>' % (bid, cards)
    return _host(bid, t_in, t_out, track, inner), js


def _tag_html(b, track):
    bid = b["id"]
    pips = "".join('<span class="pip%s"></span>' % (" now" if i + 1 == b["n"] else (" done" if i + 1 < b["n"] else "")) for i in range(b["of"]))
    inner = '<div class="tg2" id="%s-g"><div class="pips">%s</div><div class="lb">%s</div></div>' % (bid, pips, b["label"])
    js = ["tl.fromTo('#%s-g', { opacity: 0, y: -18 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power2.out' }, %.3f);" % (bid, b["in"]),
          "tl.fromTo('#%s-g .pip.now', { scale: 0 }, { scale: 1, duration: 0.4, ease: 'back.out(2)' }, %.3f);" % (bid, b["in"] + 0.3),
          "tl.to('#%s-g', { opacity: 0, duration: 0.3, ease: 'power2.in' }, %.3f);" % (bid, b["out"] - 0.32)]
    return _host(bid, b["in"], b["out"], track, inner, wash=False), js


def _mosaico_html(b, track):
    bid = b["id"]
    lugares = [(70, 70, -14), (70, 420, -10), (1330, 70, 14), (1330, 420, 10)]
    cards, js = "", []
    for i, (src, (x, y, dx)) in enumerate(zip(b["imgs"], lugares)):
        cards += '<div class="mo-c" id="%s-m%d" style="left:%dpx;top:%dpx"><img src="%s" alt="" /></div>' % (bid, i, x, y, src)
        js.append("tl.fromTo('#%s-m%d', { opacity: 0, x: %d, scale: .94 }, { opacity: 1, x: 0, scale: 1, duration: 0.5, ease: 'power3.out' }, %.3f);" % (bid, i, dx * 3, b["in"] + 0.12 * i))
        js.append("tl.to('#%s-m%d', { y: %d, duration: %.3f, ease: 'none' }, %.3f);" % (bid, i, -14 if i % 2 == 0 else 14, b["out"] - b["in"] - 0.6, b["in"] + 0.5))
        js.append("tl.to('#%s-m%d', { opacity: 0, x: %d, duration: 0.35, ease: 'power2.in' }, %.3f);" % (bid, i, dx * 3, b["out"] - 0.4 + 0.04 * i))
    return _host(bid, b["in"], b["out"], track, cards, wash=False), js


def controles(id_, titulo, filas, t_in, t_out, anchor="-"):
    """Lista de controles del finalizador (la del benchmark): cada fila entra y se tilda en cian; la última queda remarcada.
    filas: [(control, valor, hora)]."""
    return {"type": "controles", "id": id_, "titulo": titulo, "filas": [[a, b, round(c, 2)] for a, b, c in filas],
            "in": round(t_in, 2), "out": round(t_out, 2), "anchor": anchor}


CSS_CONTROLES = """
<style>
  .ct-box { position:absolute; left:430px; top:170px; width:1060px; padding:40px 44px 26px; border-radius:30px; background:rgba(255,255,255,.035);
    border:2px solid rgba(255,255,255,.14); box-shadow:0 40px 100px rgba(0,0,0,.5); opacity:0; }
  .ct-t { font-weight:700; font-size:30px; letter-spacing:.16em; text-transform:uppercase; color:rgba(255,255,255,.6); margin:0 0 26px 6px; }
  .ct-r { position:relative; display:flex; align-items:center; height:104px; padding:0 30px; border-radius:20px; opacity:0; }
  .ct-r .ck { width:46px; height:46px; flex:none; }
  .ct-r .ck circle { fill:none; stroke:rgba(255,255,255,.55); stroke-width:3; }
  .ct-r .ck path { fill:none; stroke:#160a33; stroke-width:5; stroke-linecap:round; stroke-linejoin:round; stroke-dasharray:30; stroke-dashoffset:30; }
  .ct-r .nm { margin-left:30px; width:430px; font-weight:700; font-size:44px; color:#fff; line-height:1; }
  .ct-r .vl { font-weight:500; font-size:34px; color:rgba(255,255,255,.62); line-height:1; }
  .ct-r.hi { border:3px solid rgba(183,148,255,.9); background:rgba(183,148,255,.06); box-shadow:0 0 40px rgba(183,148,255,.25); }
</style>
"""


def _controles_html(b, track):
    bid = b["id"]
    filas, js = "", []
    n = len(b["filas"])
    for i, (nm, vl, at) in enumerate(b["filas"]):
        filas += ('<div class="ct-r%s" id="%s-r%d"><svg class="ck" viewBox="0 0 44 44"><circle cx="22" cy="22" r="19"/><path d="M13 22.5 L19.5 29 L31 16"/></svg>'
                  '<div class="nm">%s</div><div class="vl">%s</div></div>' % (" hi" if i == n - 1 else "", bid, i, nm, vl))
        js.append("tl.fromTo('#%s-r%d', { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 0.4, ease: 'power2.out' }, %.3f);" % (bid, i, at))
        js.append("tl.to('#%s-r%d .ck circle', { fill: '#B794FF', stroke: '#B794FF', duration: 0.25, ease: 'power2.out' }, %.3f);" % (bid, i, at + 0.25))
        js.append("tl.to('#%s-r%d .ck path', { strokeDashoffset: 0, duration: 0.3, ease: 'power2.out' }, %.3f);" % (bid, i, at + 0.35))
    alto = 40 + 56 + n * 104 + 26
    inner = ('<div class="ct-box" id="%s-box" style="top:%dpx"><div class="ct-t">%s</div>%s</div>' % (bid, (1080 - alto) // 2, b["titulo"], filas))
    js.insert(0, "tl.fromTo('#%s-box', { opacity: 0, y: 30, scale: .97 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'power3.out' }, %.3f);" % (bid, b["in"] + 0.02))
    js.append("tl.fromTo('#%s-box', { scale: 1 }, { scale: 1.035, duration: %.3f, ease: 'power1.inOut', immediateRender: false }, %.3f);" % (bid, max(0.6, b["out"] - b["in"] - 0.6), b["in"] + 0.5))
    return _host(bid, b["in"], b["out"], track, inner), js


def materializar(sb):
    """Saca de `beats` las piezas propias y las escribe como HTML y JS crudos."""
    import piezas_intro
    html, js, track, quedan = "", [], 70, []
    usa, css_puesto = False, set()
    for b in sb["beats"]:
        if b["type"] in piezas_intro.TIPOS:              # las piezas de la apertura (piezas_intro.py)
            inner, j, css, wash = piezas_intro.html(b)
            h = _host(b["id"], b["in"], b["out"], track, inner, wash=wash)
            if css and css not in css_puesto:
                h, _ = css + h, css_puesto.add(css)
        elif b["type"] == "equipo":
            h, j = _equipo_html(b, track)
        elif b["type"] == "tag2":
            h, j = _tag_html(b, track)
        elif b["type"] == "mosaico":
            h, j = _mosaico_html(b, track)
        elif b["type"] == "controles":
            h, j = _controles_html(b, track)
            h = CSS_CONTROLES + h
        else:
            quedan.append(b)
            continue
        if b["type"] in ("equipo", "controles"):     # llevan el foco y el fondo vivo de las escenas de compose.py
            h = h.replace('class="card-host clip"', 'class="card-host clip" data-fx="1"', 1)
        usa = True
        html += h
        js += j
        track += 1
    sb["beats"] = quedan
    if usa:
        sb["raw_html"] = CSS + html + sb.get("raw_html", "")
        sb["raw_js"] = sb.get("raw_js", "") + "\n        " + "\n        ".join(js)


def ecuacion(id_, terminos, t_in, t_out, anchor):
    """Una cuenta en tarjetas a cuadro completo. La tira inferior de `equation` de compose.py se sale del cuadro con términos
    largos; esto devuelve un `world` común. terminos: [(texto, hora, tipo[, ícono[, subtítulo]])], tipo "op" (signo grande
    entre tarjetas), "em" (el resultado, se enciende en cian) o "". Poné las horas en el orden en que se dicen."""
    cartas = [t for t in terminos if t[2] != "op"]
    n = len(cartas)
    ancho, hueco = (380, 150) if n == 3 else (420, 170)
    total = n * ancho + (n - 1) * hueco
    x = 960 - total / 2.0 + ancho / 2.0
    nodes = []
    for k, t in enumerate(terminos):
        texto, at, tipo = t[:3]
        if tipo == "op":
            nodes.append({"id": "o%d" % k, "kind": "text", "x": round(x - ancho / 2.0 - hueco / 2.0), "y": 540, "label": texto, "size": 110, "at": round(at, 2)})
            continue
        nd = {"id": "t%d" % k, "kind": "card", "x": round(x), "y": 540, "w": ancho, "h": 260, "icon": t[3] if len(t) > 3 else "doc",
              "label": texto, "sub": t[4] if len(t) > 4 else "", "at": round(at, 2)}
        if tipo == "em":
            nd.update(lit=round(at + 0.3, 2), lit_color="cyan")
        nodes.append(nd)
        x += ancho + hueco
    cam = [[round(t_in, 2), 960, 540, 1.0], [round(t_in + 0.6, 2), 960, 540, 1.05, round(max(0.8, t_out - t_in - 0.9), 2)]]
    return {"type": "world", "id": id_, "title": "", "in": round(t_in, 2), "out": round(t_out, 2), "anchor": anchor, "nodes": nodes, "links": [], "cam": cam}


# ---------------------------------------------------------------------------------------------- cámara en los world

def ventana_entera(b):
    """Un `world` dentro de una ventana se lee entero: acercarse dejaba un objeto suelto sobre negro y cortaba el marco.
    Reemplaza su cámara por el plano entero y un empuje lento al 104 %."""
    if b.get("type") == "world" and b.get("window"):
        b["cam"] = [[b["in"], 960, 540, 1.0], [round(b["in"] + 0.6, 2), 960, 550, 1.04, round(max(0.8, b["out"] - b["in"] - 1.0), 2)]]


def _caja(nd):
    k = nd.get("kind", "card")
    if k == "card":
        w, h = nd.get("w", 300), nd.get("h", 300)
    elif k == "orb":
        w, h = 260, 260
    elif k == "hex":
        w, h = 200, 250
    elif k == "stat":
        w, h = 600, 300
    elif k == "pill":
        w, h = len(nd.get("label", "")) * 22 + 72 + (60 if nd.get("icon") else 0), 92
    elif k == "text":
        sz = nd.get("size", 160)
        w, h = len(nd.get("label", "")) * sz * 0.56, sz * 1.1
    elif k == "img":
        w, h = nd.get("w", 640), nd.get("h", 360)
    else:
        w, h = 300, 300
    if "polar" in nd:
        pcx, pcy, pr, pa = [float(v) for v in nd["polar"]]
        x, y = pcx + pr * math.cos(math.radians(pa)), pcy + pr * math.sin(math.radians(pa))
    else:
        x, y = float(nd["x"]), float(nd["y"])
    return x - w / 2.0, y - h / 2.0, x + w / 2.0, y + h / 2.0


def _pose_limpia(cajas, cx, cy, z, foco, m=36, techo=0):
    """¿Con esta pose cada objeto queda entero adentro del cuadro o entero afuera, y el foco adentro?
    techo: franja de arriba (en px de pantalla) que ocupa un título fijo; ningún objeto visible puede meterse ahí."""
    hw, hh = 960.0 / z, 540.0 / z
    fx0, fy0, fx1, fy1 = cx - hw, cy - hh, cx + hw, cy + hh
    for i, (x0, y0, x1, y1) in enumerate(cajas):
        adentro = x0 >= fx0 + m / z and x1 <= fx1 - m / z and y0 >= fy0 + max(m, techo) / z and y1 <= fy1 - m / z
        if techo and not adentro and y1 > fy0 and y0 < fy0 + techo / z and x1 > fx0 and x0 < fx1:
            return False
        afuera = x1 <= fx0 or x0 >= fx1 or y1 <= fy0 or y0 >= fy1
        if (i == foco and not adentro) or not (adentro or afuera):
            return False
    return True


def encuadrar(b):
    """Cada pose de cámara del world deja cada objeto entero adentro o entero afuera (nunca cortado al borde), como el benchmark:
    la cámara sí se acerca a un objeto, pero sin rebanar a los vecinos. Busca la pose válida más parecida a la pedida
    (mismo zoom o un poco menos, centro corrido lo mínimo) y nunca muestra fuera del lienzo de 1920 × 1080."""
    cajas = [_caja(n) for n in b.get("nodes", [])]
    if not cajas:
        return 0
    if b.get("window"):
        w_ = b["window"]          # la barra con el título de la ventana: entera o fuera, nunca con el texto rebanado
        cajas.append((w_["x"], w_["y"], w_["x"] + w_["w"], w_["y"] + 52))
    techo = 170 if b.get("title") else 0
    cambios = 0
    for c in b.get("cam", []):
        z0, cx0, cy0 = float(c[3]), float(c[1]), float(c[2])
        if z0 <= 1.0001:
            if abs(cx0 - 960) > 1 or abs(cy0 - 540) > 1:
                cambios += 1
            c[1], c[2] = 960.0, 540.0
            continue
        foco = min(range(len(b["nodes"])), key=lambda i: ((cajas[i][0] + cajas[i][2]) / 2 - cx0) ** 2 + ((cajas[i][1] + cajas[i][3]) / 2 - cy0) ** 2)
        hallada = None
        z = z0
        while z >= 1.0 and hallada is None:
            hw, hh = 960.0 / z, 540.0 / z
            cands = sorted(((dx, dy) for dx in range(-640, 641, 20) for dy in range(-400, 401, 20)), key=lambda d: d[0] ** 2 + d[1] ** 2)
            for dx, dy in cands:
                cx, cy = cx0 + dx, cy0 + dy
                if cx < hw - 0.5 or cx > 1920 - hw + 0.5 or cy < hh - 0.5 or cy > 1080 - hh + 0.5:
                    continue
                if _pose_limpia(cajas, cx, cy, z, foco, techo=techo):
                    hallada = (cx, cy, z)
                    break
            z = round(z - 0.05, 3)
        if hallada is None:
            hallada = (960.0, 540.0, 1.0)
        if abs(hallada[2] - z0) > 1e-3 or abs(hallada[0] - cx0) > 1 or abs(hallada[1] - cy0) > 1:
            cambios += 1
        c[1], c[2], c[3] = round(hallada[0], 1), round(hallada[1], 1), round(hallada[2], 3)
    return cambios


def centrar(b):
    """Si el estado final del world queda corrido (todo a un lado), lo desplaza para que la composición quede al centro."""
    cajas = [_caja(n) for n in b.get("nodes", [])]
    if not cajas or b.get("window"):
        return
    x0, x1 = min(c[0] for c in cajas), max(c[2] for c in cajas)
    y0, y1 = min(c[1] for c in cajas), max(c[3] for c in cajas)
    dx = 960 - (x0 + x1) / 2.0
    top = 200 if b.get("title") else 0
    dy = (540 + top / 2.0) - (y0 + y1) / 2.0
    if abs(dx) < 30 and abs(dy) < 30:
        return
    for n in b["nodes"]:
        if "polar" in n:
            n["polar"][0] += dx
            n["polar"][1] += dy
        else:
            n["x"] = round(float(n["x"]) + dx, 1)
            n["y"] = round(float(n["y"]) + dy, 1)
    for rg in b.get("rings", []):
        rg["x"] += dx
        rg["y"] += dy
    for c in b.get("cam", []):
        c[1] = round(float(c[1]) + dx, 1)
        c[2] = round(float(c[2]) + dy, 1)


# ---------------------------------------------------------------------------------------------- controles de estilo

def lint(nombre, sb):
    """Reglas del benchmark que se pueden medir: frase corta con 1 a 3 palabras en color; píldoras de 1 a 3 palabras, dos por lado."""
    avisos = []
    for b in sb["beats"]:
        if b["type"] in ("line", "chip"):
            n = len(b["text"].split())
            em = len(b.get("em", []))
            if em > 3 or (n and em / float(n) > 0.6):
                avisos.append("%s %s: %d de %d palabras en color («%s»)" % (nombre, b["id"], em, n, b["text"]))
            if n > 7:
                avisos.append("%s %s: frase larga (%d palabras)" % (nombre, b["id"], n))
        if b["type"] == "pills":
            for it in b["items"]:
                tx = it["text"] if isinstance(it, dict) else it[0]
                if len(tx.split()) > 4:
                    avisos.append("%s %s: píldora larga «%s»" % (nombre, b["id"], tx))
            lado = {}
            for i, it in enumerate(b["items"]):
                s = b.get("layout", "sides")
                k = s if s in ("row", "left", "right") else ("l" if i % 2 == 0 else "r")
                lado[k] = lado.get(k, 0) + 1
            if any(v > (4 if k == "row" else 2) for k, v in lado.items()):
                avisos.append("%s %s: demasiadas píldoras de un lado %s" % (nombre, b["id"], json.dumps(lado)))
    return avisos
