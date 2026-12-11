"""Piezas para la apertura (los primeros ~40 s) de un video editado con esta skill. Ver `referencias/piezas.md`.

Nacieron al pulir la intro de un video largo y se pensaron para reusar. Cada función devuelve un beat;
`piezas.materializar` lo convierte en HTML/JS crudo antes de compose.py. Todas son a cuadro completo sobre negro,
con el acento violeta de la skill, y son deterministas (el render sale igual cada vez).

- `sin_editor`: un editor de video cargado entra en 3D, en `tacha` se desarma en pedazos y queda un pedido de una línea
  que se tipea solo y se envía. Para decir «sin abrir un programa de edición».
- `resalta`: un documento (por defecto, el SKILL.md) a cuadro completo; en `marca` un marcador violeta resalta la frase clave,
  el resto se apaga y la cámara se acerca.
- `preview_vivo`: un navegador con la preview entra girando en 3D; adentro, tres tarjetas se arman y se conectan.
- `crudo_video`: un cuadro del crudo (con sus retomas) se abre en tres pasos y llega al video terminado, que arranca.
- `neon_trio`: tres íconos de línea neón que se dibujan solos, cada uno con su palabra que se enfoca a su hora.
- `lente`: marco de puntos alrededor de la cámara que te encuadra y se cierra sobre la cara hasta el negro (transición).
- `final_nivel`: pared 3D de cuadros del propio video que avanza; la frase se enfoca palabra por palabra y la última estalla.

Los textos por defecto son los del video donde nacieron: cambialos por los tuyos con los parámetros.
"""
import math

from piezas import ICONOS

TIPOS = ("sin_editor", "resalta", "preview_vivo", "crudo_video", "neon_trio", "lente", "final_nivel")


def html(b):
    """(inner, js, css, wash) de una pieza de la apertura; `piezas.materializar` le pone el contenedor."""
    if b["type"] == "sin_editor":
        inner, js = _sin_editor_html(b)
        return inner, js, "", True
    if b["type"] in ("resalta", "preview_vivo", "crudo_video"):
        inner, js = {"resalta": _resalta_html, "preview_vivo": _preview_vivo_html, "crudo_video": _crudo_video_html}[b["type"]](b)
        return inner, js, CSS_GOLPES, True
    if b["type"] in ("neon_trio", "final_nivel"):
        inner, js = (_neon_trio_html if b["type"] == "neon_trio" else _final_nivel_html)(b)
        return inner, js, CSS_NEON, b["type"] == "neon_trio"
    inner, js = _lente_html(b)
    return inner, js, "", False


SE_PEDIDO = "Usá mi skill editor-youtube"
SE_PASO = 0.014     # segundos por letra tipeada


def sin_editor(id_, t_in, tacha, t_out, visor="img/crudo.jpg", pedido=SE_PEDIDO, anchor="-"):
    """«Sin abrir un programa de edición», mostrado (una tachadura sobre un editor gris no alcanzaba).
    Un editor cargado entra en 3D con el crudo en el visor y el cabezal corriendo; en `tacha` se desarma: cada panel y
    cada clip sale volando, las partículas se juntan en el centro y ahí se enfoca un pedido de una línea que se tipea solo
    y se envía. `tipeo` y `envio` quedan en el beat para los sonidos."""
    tipeo = round(tacha + 0.5, 2)
    return {"type": "sin_editor", "id": id_, "in": round(t_in, 2), "tacha": round(tacha, 2), "out": round(t_out, 2),
            "visor": visor, "pedido": pedido, "tipeo": tipeo, "envio": round(tipeo + len(pedido) * SE_PASO + 0.06, 2), "anchor": anchor}


CSS_SIN_EDITOR = """
<style>
  .se-3d { position:absolute; inset:0; perspective:1700px; }
  .se-w { position:absolute; left:260px; top:150px; width:1400px; height:800px; transform-style:preserve-3d; opacity:0; }
  .se-bg { position:absolute; inset:0; border-radius:28px; background:linear-gradient(180deg, rgba(22,26,40,.96), rgba(10,12,20,.96));
    border:2px solid rgba(255,255,255,.16); box-shadow:0 50px 120px rgba(0,0,0,.6), 0 0 80px rgba(155,107,255,.14); }
  .se-tlp { position:absolute; left:30px; top:520px; width:1340px; height:258px; border-radius:16px; background:rgba(0,0,0,.38); border:2px solid rgba(255,255,255,.08); }
  .se-rule { position:absolute; left:110px; right:20px; top:10px; height:14px; background:repeating-linear-gradient(90deg, rgba(255,255,255,.28) 0 2px, transparent 2px 38px); }
  .se-pz { position:absolute; }
  .se-bar { left:0; top:0; width:1400px; height:60px; display:flex; align-items:center; padding:0 28px; gap:12px; border-bottom:2px solid rgba(255,255,255,.08); }
  .se-bar i { width:16px; height:16px; border-radius:50%; } .se-bar i:nth-child(1) { background:#ff5f57; } .se-bar i:nth-child(2) { background:#febc2e; } .se-bar i:nth-child(3) { background:#28c840; }
  .se-bar b { margin-left:18px; font-weight:600; font-size:24px; color:rgba(255,255,255,.72); }
  .se-bar u { margin-left:auto; text-decoration:none; font-weight:700; font-size:24px; color:#B794FF; letter-spacing:.04em; }
  .se-ic { width:40px; height:40px; border-radius:10px; background:rgba(255,255,255,.08); border:2px solid rgba(255,255,255,.12); }
  .se-ic.on { background:rgba(183,148,255,.18); border-color:rgba(183,148,255,.6); }
  .se-th { width:130px; height:80px; border-radius:12px; border:2px solid rgba(255,255,255,.14); }
  .se-vw { left:330px; top:136px; width:640px; height:360px; border-radius:16px; overflow:hidden; border:2px solid rgba(255,255,255,.18); background:#000; }
  .se-vw img { width:100%; height:100%; object-fit:cover; display:block; }
  .se-vw svg { position:absolute; left:290px; top:150px; width:60px; height:60px; } .se-vw svg path { fill:rgba(255,255,255,.85); }
  .se-row { width:370px; height:44px; }
  .se-row s { position:absolute; left:0; top:0; width:120px; height:14px; border-radius:7px; background:rgba(255,255,255,.18); }
  .se-row q { position:absolute; left:0; top:26px; width:370px; height:6px; border-radius:3px; background:rgba(255,255,255,.12); }
  .se-row q::after { content:""; position:absolute; top:-7px; width:20px; height:20px; border-radius:50%; background:#fff; left:var(--k); }
  .se-lb { font-weight:700; font-size:20px; color:rgba(255,255,255,.5); }
  .se-cl { height:34px; border-radius:8px; }
  .se-cl.v { background:linear-gradient(90deg, rgba(183,148,255,.42), rgba(183,148,255,.2)); border:2px solid rgba(183,148,255,.75); }
  .se-cl.p { background:linear-gradient(90deg, rgba(155,107,255,.45), rgba(155,107,255,.22)); border:2px solid rgba(176,140,255,.8); }
  .se-cl.w { background:rgba(255,255,255,.16); border:2px solid rgba(255,255,255,.4); }
  .se-cl.a { background:repeating-linear-gradient(90deg, rgba(255,185,4,.75) 0 3px, transparent 3px 7px), rgba(255,185,4,.12); border:2px solid rgba(255,185,4,.7); }
  .se-kf { width:14px; height:14px; background:#fff; transform:rotate(45deg); box-shadow:0 0 10px rgba(255,255,255,.7); }
  .se-ph { width:4px; height:236px; border-radius:2px; background:#fff; box-shadow:0 0 16px rgba(255,255,255,.9); }
  .se-ph::before { content:""; position:absolute; left:-10px; top:-6px; width:24px; height:16px; border-radius:4px; background:#fff; }
  .se-dt { position:absolute; left:960px; top:540px; width:7px; height:7px; margin:-3px 0 0 -3px; border-radius:50%; opacity:0; }
  .se-dt.c { background:#e2d4ff; box-shadow:0 0 12px #B794FF; } .se-dt.v { background:#d6c4ff; box-shadow:0 0 12px #9B6BFF; }
  .se-gl { position:absolute; left:260px; top:-160px; width:1400px; height:1400px; border-radius:50%; opacity:0;
    background:radial-gradient(circle, rgba(155,107,255,.30), rgba(183,148,255,.10) 38%, rgba(0,0,0,0) 62%); }
  .se-ring { position:absolute; left:960px; top:540px; width:60px; height:60px; margin:-30px 0 0 -30px; border-radius:50%;
    border:2px solid rgba(176,140,255,.95); box-shadow:0 0 30px rgba(155,107,255,.9); opacity:0; }
  .se-lab { position:absolute; left:400px; top:388px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:30px; color:rgba(255,255,255,.75); opacity:0; }
  .se-lab i { width:18px; height:18px; border-radius:4px; background:#d97757; }
  .se-pr { position:absolute; left:360px; top:460px; width:1200px; height:150px; border-radius:24px; opacity:0;
    background:#30302e; border:2px solid #4a4a43; box-shadow:0 30px 80px rgba(0,0,0,.45); }
  .se-pr:after { content:'Esta computadora · Modo local'; position:absolute;left:26px;top:174px;font:400 25px 'DM Sans',sans-serif;color:#bdbdb3; }
  .se-tx { position:absolute; left:56px; top:0; height:150px; display:flex; align-items:center; white-space:pre;
    font-weight:600; font-size:56px; color:#fff; letter-spacing:-.01em; }
  .se-tx em { font-style:normal; color:#c4c4bb; margin-right:26px; font-size:42px; }
  .se-ch { opacity:0; }
  .se-cu { display:inline-block; width:3px; height:56px; margin-left:6px; border-radius:2px; background:#deded9; opacity:0; }
  .se-go { position:absolute; right:26px; top:27px; width:96px; height:96px; border-radius:50%; background:rgba(255,255,255,.1);
    display:flex; align-items:center; justify-content:center; }
  .se-go svg { width:44px; height:44px; } .se-go path { fill:none; stroke:#fff; stroke-width:7; stroke-linecap:round; stroke-linejoin:round; }
  .se-gof { position:absolute; inset:0; border-radius:50%; background:#d97757; opacity:0; }
</style>
"""


def _sin_editor_html(b):
    bid, t_in, ta, t_out = b["id"], b["in"], b["tacha"], b["out"]
    r = _semilla(400, 31)
    pz = []      # (html, cx, cy) en coordenadas de la ventana; cada pieza vuela sola al desarmarse

    def pieza(clase, x, y, w, h, cuerpo="", extra=""):
        pz.append(('<div class="se-pz %s" id="%s-z%d" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;%s">%s</div>'
                   % (clase, bid, len(pz), x, y, w, h, extra, cuerpo), x + w / 2.0, y + h / 2.0))

    pieza("se-bar", 0, 0, 1400, 60, "<i></i><i></i><i></i><b>proyecto_final_v7</b><u>00:12:48:07</u>")
    for i in range(10):
        pieza("se-ic%s" % (" on" if i in (2, 6) else ""), 30 + i * 52, 76, 40, 40)
    tonos = ["linear-gradient(135deg,#1b4d5c,#0b1f2a)", "linear-gradient(135deg,#3b2a63,#151025)", "linear-gradient(135deg,#5c4a1b,#201a08)",
             "linear-gradient(135deg,#1b5c45,#08201a)", "linear-gradient(135deg,#5c1b3e,#200815)", "linear-gradient(135deg,#2a3f63,#0d1525)"]
    for i in range(6):
        pieza("se-th", 30 + (i % 2) * 144, 136 + (i // 2) * 94, 130, 80, extra="background:%s" % tonos[i])
    pieza("se-vw", 330, 136, 640, 360, '<img src="%s" alt="" /><svg viewBox="0 0 64 64"><path d="M20 12v40l34-20z"/></svg>' % b["visor"])
    for i, k in enumerate([62, 30, 78, 45, 18]):
        pieza("se-row", 1000, 140 + i * 70, 370, 44, "<s></s><q></q>", extra="--k:%d%%" % k)
    pistas = [("V3", [("w", 110, 200), ("w", 520, 150), ("w", 980, 260)]),
              ("V2", [("p", 150, 330), ("p", 560, 240), ("p", 860, 420)]),
              ("V1", [("v", 110, 280), ("v", 400, 360), ("v", 770, 200), ("v", 980, 330)]),
              ("A1", [("a", 110, 640), ("a", 760, 550)]),
              ("A2", [("a", 230, 420), ("a", 700, 300), ("a", 1010, 300)])]
    for k, (lb, clips) in enumerate(pistas):
        y = 556 + k * 42
        pieza("se-lb", 44, y + 6, 50, 26, lb)
        for c, x, w in clips:
            pieza("se-cl %s" % c, x + 30, y, w - 10, 34)
    for x in (240, 330, 610, 700, 930):
        pieza("se-kf", x, 607, 14, 14)
    pieza("se-ph", 420, 532, 4, 236)
    ph = len(pz) - 1

    texto = "".join('<span class="se-ch">%s</span>' % ch for ch in b["pedido"])
    dots = "".join('<div class="se-dt %s" id="%s-d%d"></div>' % ("c" if k % 2 else "v", bid, k) for k in range(32))
    inner = ('<div class="se-gl" id="%s-gl"></div><div class="se-3d"><div class="se-w" id="%s-w"><div class="se-bg" id="%s-bg">'
             '<div class="se-tlp"><div class="se-rule"></div></div></div>%s</div></div>%s<div class="se-ring" id="%s-rg"></div>'
             '<div class="se-lab" id="%s-lab"><i></i>Claude Code</div>'
             '<div class="se-pr" id="%s-pr"><div class="se-tx" id="%s-tx"><em>+</em>%s<span class="se-cu" id="%s-cu"></span></div>'
             '<div class="se-go"><div class="se-gof" id="%s-gof"></div><svg viewBox="0 0 64 64" style="position:relative"><path d="M32 50V16M18 30l14-14 14 14"/></svg></div></div>'
             % (bid, bid, bid, "".join(h for h, _, _ in pz), dots, bid, bid, bid, bid, texto, bid, bid))

    tip, env = b["tipeo"], b["envio"]
    js = [
        "tl.fromTo('#%s-w', { opacity: 0, rotationX: 16, rotationY: -14, z: -260, y: 40 }, "
        "{ opacity: 1, rotationX: 7, rotationY: -6, z: 0, y: 0, duration: 0.6, ease: 'power3.out' }, %.3f);" % (bid, t_in),
        "tl.to('#%s-w', { rotationX: 4, rotationY: -2, z: 60, duration: %.3f, ease: 'none' }, %.3f);" % (bid, max(0.3, ta - t_in - 0.6), t_in + 0.6),
        "tl.fromTo('#%s-z%d', { x: 0 }, { x: 620, duration: %.3f, ease: 'none' }, %.3f);" % (bid, ph, max(0.4, ta - t_in - 0.1), t_in + 0.1),
        "tl.to('#%s-bg', { opacity: 0, scale: 1.04, duration: 0.3, ease: 'power2.out' }, %.3f);" % (bid, ta + 0.04),
        "tl.fromTo('#%s-rg', { opacity: 1, scale: 1 }, { opacity: 0, scale: 30, duration: 0.45, ease: 'power3.out', immediateRender: false }, %.3f);" % (bid, ta),
        "tl.to('#%s-gl', { opacity: 1, duration: 0.5 }, %.3f);" % (bid, ta + 0.1),
    ]
    for k, (_, cx, cy) in enumerate(pz):
        dx, dy = cx - 700, cy - 400
        n = math.hypot(dx, dy) or 1.0
        dist = 520 + r[k] * 700
        js.append("tl.to('#%s-z%d', { x: '+=%d', y: %d, rotation: %d, scale: %.2f, opacity: 0, filter: 'blur(6px)', duration: %.2f, ease: 'power2.out' }, %.3f);"
                  % (bid, k, int(dx / n * dist), int(dy / n * dist * 0.85), int((r[60 + k] - 0.5) * 80), 0.6 + r[120 + k] * 0.7,
                     0.55 + r[180 + k] * 0.3, ta + r[240 + k] * 0.1))
    for k in range(32):
        ang = 2 * math.pi * k / 32.0 + r[300 + k] * 0.4
        dist = 520 + r[340 + k] * 420
        js.append("tl.fromTo('#%s-d%d', { opacity: 0, x: %d, y: %d }, { opacity: 1, x: 0, y: 0, duration: 0.42, ease: 'power2.in', immediateRender: false }, %.3f);"
                  % (bid, k, int(math.cos(ang) * dist * 1.3), int(math.sin(ang) * dist * 0.7), ta + 0.04 + r[380 + k % 20] * 0.08))
        js.append("tl.to('#%s-d%d', { opacity: 0, duration: 0.12 }, %.3f);" % (bid, k, ta + 0.5))
    js += [
        "tl.fromTo('#%s-pr', { opacity: 0, scale: 1.12, filter: 'blur(22px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.42, ease: 'expo.out' }, %.3f);" % (bid, ta + 0.32),
        "tl.fromTo('#%s-lab', { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power3.out' }, %.3f);" % (bid, ta + 0.4),
        "tl.to('#%s-tx .se-ch', { opacity: 1, duration: 0.01, stagger: %.3f }, %.3f);" % (bid, SE_PASO, tip),
        "tl.set('#%s-cu', { opacity: 1 }, %.3f);" % (bid, env - 0.06),
        "tl.fromTo('#%s-gof', { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: 0.22, ease: 'back.out(2)' }, %.3f);" % (bid, env),
        "tl.fromTo('#%s-pr', { scale: 1 }, { scale: 1.03, duration: 0.25, ease: 'power2.out', immediateRender: false }, %.3f);" % (bid, env),
        "tl.to(['#%s-pr', '#%s-lab', '#%s-gl'], { opacity: 0, y: -24, duration: 0.2, ease: 'power2.in' }, %.3f);" % (bid, bid, bid, t_out - 0.22),
    ]
    return CSS_SIN_EDITOR + inner, js


# ------------------------------------------------------------------ tres golpes seguidos («como esta, esta o esta»)

DOC = {
    "ventana": "SKILL.md · editor-youtube",
    "kicker": "LA SKILL DE EDICIÓN",
    "titulo": "Grabar para que el corte funcione",
    "antes": "¿Te trabaste? Pausá unos dos segundos y repetí la oración entera desde la primera palabra.",
    "frase": "Gana la última toma.",
    "despues": ["Sonido: silencio por defecto. Un sonido se gana su lugar si algo en pantalla lo haría.",
                "Acá se frena: el render 4K final sale recién con el OK sobre la preview."],
}

PREVIEW = {
    "url": "localhost:3002 · preview de HyperFrames",
    "titulo": "El pizarrón <em>del video</em>",
    "cartas": [("code", "El repo", "el código original"), ("folder", "Sus archivos", "dónde vive cada cosa"), ("bolt", "Lo que hace", "cómo se conecta todo")],
    "tiempo": "00:12 / 01:05",
}


def resalta(id_, t_in, marca, t_out, doc=None, anchor="-"):
    """Un documento a cuadro completo; en `marca` un marcador violeta resalta la frase clave (no la subraya), el resto se apaga
    y la cámara se acerca. `doc`: dict con las claves de DOC (por defecto, reglas reales de esta skill)."""
    return {"type": "resalta", "id": id_, "in": round(t_in, 2), "marca": round(marca, 2), "out": round(t_out, 2),
            "doc": dict(DOC, **(doc or {})), "anchor": anchor}


def preview_vivo(id_, t_in, t_out, preview=None, anchor="-"):
    """El navegador con la preview entra girando en 3D; adentro, tres tarjetas aparecen, se conectan y la tercera se enciende,
    con la barra de reproducción corriendo. `preview`: dict con las claves de PREVIEW (íconos de las cartas: claves de ICONOS o
    «folder»; en el título, <em> va en violeta)."""
    return {"type": "preview_vivo", "id": id_, "in": round(t_in, 2), "out": round(t_out, 2),
            "preview": dict(PREVIEW, **(preview or {})), "anchor": anchor}


def crudo_video(id_, t_in, resultado, t_out, crudo, video, pasos=("Cortes", "Sonido", "Animación"),
                etiquetas=("Un crudo", "Un video"), anchor="-"):
    """Un cuadro real del crudo (con sus retomas marcadas) se abre en tres pasos y llega al video terminado, que se enciende
    en violeta y arranca en `resultado`. crudo, video: imágenes en public/ (JPEG chico: HyperFrames no acepta más de 2 MB)."""
    return {"type": "crudo_video", "id": id_, "in": round(t_in, 2), "res": round(resultado, 2), "out": round(t_out, 2),
            "crudo": crudo, "video": video, "pasos": list(pasos), "etiquetas": list(etiquetas), "anchor": anchor}


CSS_GOLPES = """
<style>
  .rd-cam { position:absolute; left:0; top:0; width:1920px; height:1080px; }
  .rd-w { position:absolute; left:260px; top:110px; width:1400px; height:860px; border-radius:30px; background:rgba(14,18,28,.92);
    border:2px solid rgba(255,255,255,.16); box-shadow:0 50px 120px rgba(0,0,0,.6); opacity:0; overflow:hidden; }
  .rd-bar { height:64px; display:flex; align-items:center; gap:12px; padding-left:28px; border-bottom:2px solid rgba(255,255,255,.08); background:rgba(255,255,255,.03); }
  .rd-bar i { width:16px; height:16px; border-radius:50%; background:rgba(255,255,255,.26); }
  .rd-bar b { margin-left:20px; padding:8px 18px; border-radius:10px; background:rgba(255,255,255,.07); font-weight:600; font-size:24px; color:rgba(255,255,255,.8); }
  .rd-body { padding:64px 96px 0 96px; }
  .rd-k { font-weight:700; font-size:22px; letter-spacing:.2em; color:rgba(255,255,255,.45); margin-bottom:18px; }
  .rd-h { font-weight:700; font-size:54px; line-height:1.15; color:#fff; letter-spacing:-.01em; margin-bottom:34px; }
  .rd-p { font-weight:500; font-size:40px; line-height:1.5; color:rgba(255,255,255,.74); margin-bottom:30px; }
  .rd-hl { display:inline-block; margin-top:6px; font-weight:700; color:#fff; padding:2px 10px; margin-left:-10px; border-radius:8px;
    background-image:linear-gradient(90deg, #B794FF, #B794FF); background-repeat:no-repeat; background-size:0% 100%;
    -webkit-box-decoration-break:clone; box-decoration-break:clone; }

  .pv-st { position:absolute; inset:0; perspective:1900px; }
  .pv-w { position:absolute; left:290px; top:120px; width:1340px; height:820px; border-radius:30px; background:rgba(10,13,22,.95);
    border:2px solid rgba(255,255,255,.18); box-shadow:0 60px 140px rgba(0,0,0,.65); overflow:hidden; opacity:0; transform-style:preserve-3d; }
  .pv-bar { height:66px; display:flex; align-items:center; gap:12px; padding-left:28px; border-bottom:2px solid rgba(255,255,255,.08); background:rgba(255,255,255,.03); }
  .pv-bar i { width:16px; height:16px; border-radius:50%; } .pv-bar i:nth-child(1){background:#ff5f57} .pv-bar i:nth-child(2){background:#febc2e} .pv-bar i:nth-child(3){background:#28c840}
  .pv-bar b { margin-left:20px; padding:9px 22px; border-radius:999px; background:rgba(255,255,255,.07); font-weight:500; font-size:24px; color:rgba(255,255,255,.78); }
  .pv-t { position:absolute; left:0; right:0; top:128px; text-align:center; font-weight:700; font-size:56px; color:#fff; letter-spacing:-.01em; opacity:0; }
  .pv-t em { font-style:normal; color:#B794FF; }
  .pv-c { position:absolute; top:290px; width:320px; height:230px; border-radius:24px; background:rgba(255,255,255,.06); border:2px solid rgba(255,255,255,.2);
    box-shadow:0 26px 60px rgba(0,0,0,.45); display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; opacity:0; }
  .pv-c svg { width:64px; height:64px; } .pv-c svg path { fill:none; stroke:#fff; stroke-width:3.5; stroke-linecap:round; stroke-linejoin:round; }
  .pv-c b { font-weight:700; font-size:38px; color:#fff; line-height:1; } .pv-c span { font-weight:500; font-size:24px; color:rgba(255,255,255,.6); }
  .pv-ln { position:absolute; left:0; top:0; width:1340px; height:820px; }
  .pv-ln line { stroke:rgba(255,255,255,.45); stroke-width:4; stroke-linecap:round; stroke-dasharray:120; stroke-dashoffset:120; }
  .pv-pl { position:absolute; left:40px; right:40px; bottom:34px; height:76px; border-radius:18px; background:rgba(255,255,255,.05); border:2px solid rgba(255,255,255,.1);
    display:flex; align-items:center; gap:24px; padding:0 28px; }
  .pv-pl svg { width:30px; height:30px; } .pv-pl svg path { fill:#fff; }
  .pv-tc { font-family:'DM Sans', sans-serif; font-weight:600; font-size:24px; color:rgba(255,255,255,.7); width:150px; }
  .pv-tk { position:relative; flex:1; height:8px; border-radius:4px; background:rgba(255,255,255,.14); }
  .pv-fi { position:absolute; left:0; top:0; bottom:0; width:0%; border-radius:4px; background:#B794FF; box-shadow:0 0 14px rgba(183,148,255,.7); }
  .pv-sh { position:absolute; top:-200px; bottom:-200px; width:260px; left:-400px; transform:rotate(18deg);
    background:linear-gradient(90deg, transparent, rgba(255,255,255,.12), transparent); }

  .cv-st { position:absolute; inset:0; }
  .cv-f { position:absolute; width:500px; height:281px; border-radius:24px; overflow:hidden; border:3px solid rgba(255,255,255,.4);
    box-shadow:0 30px 80px rgba(0,0,0,.55); opacity:0; }
  .cv-f img { width:100%; height:100%; object-fit:cover; display:block; }
  .cv-f.raw img { filter:saturate(.35) brightness(.7); }
  .cv-rs { position:absolute; left:0; right:0; bottom:0; height:30px; background:rgba(0,0,0,.55); display:flex; gap:4px; padding:8px 10px; }
  .cv-rs i { height:14px; border-radius:3px; background:rgba(255,255,255,.4); } .cv-rs i.r { background:#FFB904; }
  .cv-pb { position:absolute; left:0; bottom:0; height:8px; width:0%; background:#B794FF; box-shadow:0 0 14px rgba(183,148,255,.8); }
  .cv-py { position:absolute; left:50%; top:50%; width:96px; height:96px; margin:-48px 0 0 -48px; border-radius:50%; background:rgba(0,0,0,.5);
    border:3px solid rgba(255,255,255,.85); display:flex; align-items:center; justify-content:center; }
  .cv-py svg { width:40px; height:40px; margin-left:6px; } .cv-py path { fill:#fff; }
  .cv-lb { position:absolute; width:500px; text-align:center; font-weight:700; font-size:44px; color:#fff; opacity:0; }
  .cv-p { position:absolute; left:810px; width:300px; height:96px; border-radius:999px; background:rgba(255,255,255,.06); border:2px solid rgba(183,148,255,.85);
    box-shadow:0 0 34px rgba(183,148,255,.3); display:flex; align-items:center; justify-content:center; gap:14px; font-weight:700; font-size:40px; color:#fff; opacity:0; }
  .cv-p i { width:16px; height:16px; border-radius:50%; background:#B794FF; box-shadow:0 0 10px #B794FF; }
  .cv-ln { position:absolute; left:0; top:0; width:1920px; height:1080px; }
  .cv-ln path { fill:none; stroke-width:5; stroke-linecap:round; stroke-dasharray:700; stroke-dashoffset:700; }
  .cv-ln .a { stroke:#B794FF; filter:drop-shadow(0 0 8px rgba(183,148,255,.7)); }
  .cv-ln .b { stroke:#9B6BFF; filter:drop-shadow(0 0 8px rgba(155,107,255,.8)); }
</style>
"""

_PLAY = '<svg viewBox="0 0 64 64"><path d="M18 10v44l38-22z"/></svg>'
_CARPETA = "M6 16h18l6 6h28v30H6z"


def _resalta_html(b):
    bid, t_in, tm, t_out = b["id"], b["in"], b["marca"], b["out"]
    d = b.get("doc") or DOC
    despues = "".join('<div class="rd-p" id="%s-p%d">%s</div>' % (bid, i + 2, p) for i, p in enumerate(d["despues"]))
    inner = ('<div class="rd-cam" id="%s-cam"><div class="rd-w" id="%s-w"><div class="rd-bar"><i></i><i></i><i></i><b>%s</b></div>'
             '<div class="rd-body"><div class="rd-k" id="%s-k">%s</div><div class="rd-h" id="%s-h">%s</div>'
             '<div class="rd-p"><span id="%s-a">%s</span><br><span class="rd-hl" id="%s-hl">%s</span></div>%s</div></div></div>'
             % (bid, bid, d["ventana"], bid, d["kicker"], bid, d["titulo"], bid, d["antes"], bid, d["frase"], despues))
    resto = "[%s]" % ", ".join("'#%s-%s'" % (bid, k) for k in ["k", "h", "a"] + ["p%d" % (i + 2) for i in range(len(d["despues"]))])
    js = [
        "tl.fromTo('#%s-w', { opacity: 0, y: 60, rotationX: 8, scale: .94 }, { opacity: 1, y: 0, rotationX: 0, scale: 1, duration: 0.5, ease: 'power3.out' }, %.3f);" % (bid, t_in),
        "tl.fromTo('#%s-cam', { y: 30 }, { y: -30, duration: %.3f, ease: 'none' }, %.3f);" % (bid, max(0.4, tm - t_in), t_in),
        "tl.to('#%s-hl', { backgroundSize: '100%% 100%%', color: '#160a33', duration: 0.42, ease: 'power2.inOut' }, %.3f);" % (bid, tm),
        "tl.to(%s, { opacity: 0.28, duration: 0.4, ease: 'power2.out' }, %.3f);" % (resto, tm + 0.1),
        "tl.to('#%s-hl', { boxShadow: '0 0 40px rgba(183,148,255,0.55)', duration: 0.4 }, %.3f);" % (bid, tm + 0.3),
        "tl.to('#%s-cam', { scale: 1.1, transformOrigin: '960px 540px', duration: 0.7, ease: 'power3.inOut' }, %.3f);" % (bid, tm + 0.12),
        "tl.to('#%s-cam', { scale: 1.13, duration: %.3f, ease: 'none' }, %.3f);" % (bid, max(0.3, t_out - tm - 1.1), tm + 0.82),
        "tl.fromTo('#%s-hl', { scale: 1 }, { scale: 1.16, transformOrigin: '0%% 50%%', duration: 0.5, ease: 'back.out(1.6)', immediateRender: false }, %.3f);" % (bid, tm + 0.3),
        "tl.to('#%s-w', { opacity: 0, duration: 0.22, ease: 'power2.in' }, %.3f);" % (bid, t_out - 0.24),
    ]
    return inner, js


def _preview_vivo_html(b):
    bid, t_in, t_out = b["id"], b["in"], b["out"]
    pv = b.get("preview") or PREVIEW
    cartas = pv["cartas"][:3]
    xs = [110, 510, 910]
    cs = ""
    for i, (ic, t, s) in enumerate(cartas):
        d = _CARPETA if ic == "folder" else ICONOS[ic]
        cs += ('<div class="pv-c" id="%s-c%d" style="left:%dpx"><svg viewBox="0 0 64 64"><path d="%s"/></svg><b>%s</b><span>%s</span></div>'
               % (bid, i, xs[i], d, t, s))
    lns = "".join('<line id="%s-l%d" x1="%d" y1="405" x2="%d" y2="405"/>' % (bid, i, xs[i] + 330, xs[i + 1] - 10) for i in range(2))
    inner = ('<div class="pv-st"><div class="pv-w" id="%s-w"><div class="pv-bar"><i></i><i></i><i></i><b>%s</b></div>'
             '<div class="pv-t" id="%s-t">%s</div><svg class="pv-ln" viewBox="0 0 1340 820">%s</svg>%s'
             '<div class="pv-pl">%s<div class="pv-tc" id="%s-tc">%s</div><div class="pv-tk"><div class="pv-fi" id="%s-fi"></div></div></div>'
             '<div class="pv-sh" id="%s-sh"></div></div></div>' % (bid, pv["url"], bid, pv["titulo"], lns, cs, _PLAY, bid, pv["tiempo"], bid, bid))
    d = t_out - t_in
    js = [
        "tl.fromTo('#%s-w', { opacity: 0, rotationY: -34, rotationX: 12, x: 320, z: -260 }, { opacity: 1, rotationY: -13, rotationX: 5, x: 0, z: 0, duration: 0.6, ease: 'power3.out' }, %.3f);" % (bid, t_in),
        "tl.to('#%s-w', { rotationY: -4, rotationX: 2, duration: %.3f, ease: 'power1.inOut' }, %.3f);" % (bid, max(0.4, d - 0.85), t_in + 0.6),
        "tl.fromTo('#%s-t', { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power2.out' }, %.3f);" % (bid, t_in + 0.25),
        "tl.fromTo('#%s-fi', { width: '8%%' }, { width: '64%%', duration: %.3f, ease: 'none' }, %.3f);" % (bid, d, t_in),
        "tl.fromTo('#%s-sh', { x: 0 }, { x: 2100, duration: 0.9, ease: 'power2.inOut' }, %.3f);" % (bid, t_in + 0.35),
        "tl.to('#%s-c2', { borderColor: 'rgba(155,107,255,0.95)', backgroundColor: 'rgba(155,107,255,0.10)', boxShadow: '0 0 60px rgba(155,107,255,0.55), 0 26px 60px rgba(0,0,0,0.45)', duration: 0.35, ease: 'power2.out' }, %.3f);" % (bid, t_in + 1.05),
        "tl.to('#%s-c2 svg path', { stroke: '#9B6BFF', duration: 0.35 }, %.3f);" % (bid, t_in + 1.05),
        "tl.to('#%s-w', { opacity: 0, z: -120, duration: 0.24, ease: 'power2.in' }, %.3f);" % (bid, t_out - 0.26),
    ]
    for i in range(3):
        js.append("tl.fromTo('#%s-c%d', { opacity: 0, y: 40, scale: .82 }, { opacity: 1, y: 0, scale: 1, duration: 0.42, ease: 'back.out(1.8)' }, %.3f);" % (bid, i, t_in + 0.38 + 0.16 * i))
    for i in range(2):
        js.append("tl.to('#%s-l%d', { strokeDashoffset: 0, duration: 0.25, ease: 'power2.out' }, %.3f);" % (bid, i, t_in + 0.62 + 0.16 * i))
    return inner, js


def _crudo_video_html(b):
    bid, t_in, tr, t_out = b["id"], b["in"], b["res"], b["out"]
    ys = [330, 492, 654]                  # centros de las píldoras: 378, 540, 702
    nombres = (b.get("pasos") or ["Cortes", "Sonido", "Animación"])[:3]
    et = b.get("etiquetas") or ["Un crudo", "Un video"]
    retomas = [(60, ""), (24, "r"), (46, ""), (20, "r"), (70, ""), (18, "r"), (52, ""), (30, "r"), (64, "")]
    rs = "".join('<i class="%s" style="width:%dpx"></i>' % (c, w) for w, c in retomas)
    pills = "".join('<div class="cv-p" id="%s-p%d" style="top:%dpx"><i></i>%s</div>' % (bid, i, y, n) for i, (y, n) in enumerate(zip(ys, nombres)))
    paths = ""
    for i, y in enumerate(ys):
        cy = y + 48
        paths += '<path class="a" id="%s-la%d" d="M600 540 C 700 540, 700 %d, 806 %d"/>' % (bid, i, cy, cy)
        paths += '<path class="b" id="%s-lb%d" d="M1114 %d C 1220 %d, 1220 540, 1316 540"/>' % (bid, i, cy, cy)
    inner = ('<div class="cv-st" id="%s-st"><svg class="cv-ln" viewBox="0 0 1920 1080">%s</svg>'
             '<div class="cv-f raw" id="%s-a" style="left:96px;top:400px"><img src="%s" alt="" /><div class="cv-rs">%s</div></div>'
             '<div class="cv-lb" id="%s-la" style="left:96px;top:708px">%s</div>%s'
             '<div class="cv-f" id="%s-b" style="left:1320px;top:400px"><img src="%s" alt="" /><div class="cv-py" id="%s-py">%s</div><div class="cv-pb" id="%s-pb"></div></div>'
             '<div class="cv-lb" id="%s-lv" style="left:1320px;top:708px">%s</div></div>'
             % (bid, paths, bid, b["crudo"], rs, bid, et[0], pills, bid, b["video"], bid, _PLAY, bid, bid, et[1]))
    js = [
        "tl.fromTo('#%s-st', { scale: 1 }, { scale: 1.04, transformOrigin: '960px 540px', duration: %.3f, ease: 'none' }, %.3f);" % (bid, t_out - t_in, t_in),
        "tl.fromTo('#%s-a', { opacity: 0, x: -60, rotation: -3 }, { opacity: 1, x: 0, rotation: -2, duration: 0.42, ease: 'power3.out' }, %.3f);" % (bid, t_in),
        "tl.fromTo('#%s-la', { opacity: 0, y: 12 }, { opacity: 0.85, y: 0, duration: 0.3 }, %.3f);" % (bid, t_in + 0.12),
        "tl.fromTo('#%s-b', { opacity: 0, scale: .86, rotation: 3 }, { opacity: 1, scale: 1, rotation: 2, duration: 0.42, ease: 'back.out(1.6)' }, %.3f);" % (bid, tr - 0.3),
        "tl.fromTo('#%s-lv', { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.3 }, %.3f);" % (bid, tr - 0.2),
        "tl.to('#%s-b', { borderColor: 'rgba(155,107,255,1)', boxShadow: '0 0 70px rgba(155,107,255,0.6), 0 30px 80px rgba(0,0,0,0.55)', duration: 0.3, ease: 'power2.out' }, %.3f);" % (bid, tr),
        "tl.to('#%s-py', { scale: 0.6, opacity: 0, duration: 0.3, ease: 'power2.in' }, %.3f);" % (bid, tr + 0.08),
        "tl.fromTo('#%s-pb', { width: '0%%' }, { width: '100%%', duration: %.3f, ease: 'none' }, %.3f);" % (bid, max(0.3, t_out - tr - 0.1), tr + 0.1),
        "tl.to('#%s-st', { opacity: 0, duration: 0.22, ease: 'power2.in' }, %.3f);" % (bid, t_out - 0.24),
    ]
    for i in range(3):
        js.append("tl.to('#%s-la%d', { strokeDashoffset: 0, duration: 0.32, ease: 'power2.out' }, %.3f);" % (bid, i, t_in + 0.25 + 0.07 * i))
        js.append("tl.fromTo('#%s-p%d', { opacity: 0, scale: .7 }, { opacity: 1, scale: 1, duration: 0.34, ease: 'back.out(2)' }, %.3f);" % (bid, i, t_in + 0.48 + 0.11 * i))
        js.append("tl.to('#%s-lb%d', { strokeDashoffset: 0, duration: 0.3, ease: 'power2.inOut' }, %.3f);" % (bid, i, tr - 0.55 + 0.06 * i))
    return inner, js


# ------------------------------------------------------------------ neón y final

def _semilla(n, s=7):
    """Pseudoaleatorio fijo (el render tiene que ser igual cada vez)."""
    out, x = [], s
    for _ in range(n):
        x = (x * 1103515245 + 12345) % 2147483648
        out.append(x / 2147483648.0)
    return out


def neon_trio(id_, t_in, t_out, items, anchor="-"):
    """Tres íconos de línea neón que se dibujan solos, cada uno con su palabra que se enfoca, sobre negro con partículas.
    items: [(texto, hora, ícono, color)] con ícono en corte|sonido|animacion y color cyan|violet (el tono «cyan» de la skill es
    hoy el violeta claro del acento principal; «violet», el violeta del segundo tono). Del texto, la segunda palabra va en color."""
    return {"type": "neon_trio", "id": id_, "in": round(t_in, 2), "out": round(t_out, 2),
            "items": [[a, round(b, 2), c, d] for a, b, c, d in items], "anchor": anchor}


def final_nivel(id_, t_in, t_out, palabras, imagenes, anchor="-"):
    """El cierre de la apertura: una pared 3D de cuadros reales del video avanza hacia cámara, la frase se enfoca palabra por palabra
    y la última estalla en partículas con una onda de luz. palabras: [(texto, hora, línea 0|1, destacada)]."""
    return {"type": "final_nivel", "id": id_, "in": round(t_in, 2), "out": round(t_out, 2),
            "palabras": [[a, round(b, 2), c, d] for a, b, c, d in palabras], "imgs": imagenes, "anchor": anchor}


NEON = {
    "corte": ['<circle cx="30" cy="30" r="12"/>', '<circle cx="30" cy="70" r="12"/>', '<path d="M39 38 L88 66"/>', '<path d="M39 62 L88 34"/>',
              '<path d="M6 50 H18"/>', '<path d="M94 50 H100"/>'],
    "sonido": ['<path d="M6 50 H14"/>', '<path d="M22 38 V62"/>', '<path d="M32 24 V76"/>', '<path d="M42 34 V66"/>', '<path d="M52 12 V88"/>',
               '<path d="M62 28 V72"/>', '<path d="M72 40 V60"/>', '<path d="M82 46 V54"/>', '<path d="M90 50 H96"/>'],
    "animacion": ['<path d="M12 80 C 40 80, 46 22, 88 22"/>', '<path d="M12 72 L20 80 L12 88 L4 80 Z"/>', '<path d="M88 14 L96 22 L88 30 L80 22 Z"/>',
                  '<path d="M50 50 L58 58 L50 66 L42 58 Z"/>', '<path d="M8 96 H96"/>'],
}

CSS_NEON = """
<style>
  .nt-st { position:absolute; inset:0; }
  .nt-gl { position:absolute; width:1100px; height:1100px; border-radius:50%; opacity:0;
    background:radial-gradient(circle, rgba(183,148,255,.20), rgba(183,148,255,0) 62%); }
  .nt-gl.v { background:radial-gradient(circle, rgba(155,107,255,.26), rgba(155,107,255,0) 62%); }
  .nt-dot { position:absolute; width:5px; height:5px; border-radius:50%; background:rgba(226,212,255,.75); box-shadow:0 0 8px rgba(200,170,255,.9); }
  .nt-col { position:absolute; top:250px; width:520px; display:flex; flex-direction:column; align-items:center; gap:46px; }
  .nt-ic { width:290px; height:290px; overflow:visible; }
  .nt-ic * { fill:none; stroke-width:3.4; stroke-linecap:round; stroke-linejoin:round; stroke-dasharray:1; stroke-dashoffset:1; }
  .nt-col.cyan .nt-ic * { stroke:#B794FF; } .nt-col.violet .nt-ic * { stroke:#B08CFF; }
  .nt-col.cyan .nt-ic { filter:drop-shadow(0 0 10px rgba(183,148,255,.9)) drop-shadow(0 0 30px rgba(183,148,255,.5)); }
  .nt-col.violet .nt-ic { filter:drop-shadow(0 0 10px rgba(155,107,255,1)) drop-shadow(0 0 34px rgba(155,107,255,.6)); }
  .nt-w { font-weight:700; font-size:64px; color:#fff; line-height:1; letter-spacing:-.01em; opacity:0; white-space:nowrap; }
  .nt-w em { font-style:normal; } .nt-col.cyan .nt-w em { color:#B794FF; } .nt-col.violet .nt-w em { color:#B08CFF; }

  .fn-st { position:absolute; inset:0; overflow:hidden; background:#03040a; }
  .fn-gl { position:absolute; width:1400px; height:1400px; border-radius:50%; opacity:0; }
  .fn-gl.v { left:-420px; top:180px; background:radial-gradient(circle, rgba(155,107,255,.42), rgba(155,107,255,0) 60%); }
  .fn-gl.c { left:960px; top:-620px; background:radial-gradient(circle, rgba(183,148,255,.32), rgba(183,148,255,0) 60%); }
  .fn-3d { position:absolute; inset:0; perspective:1500px; }
  .fn-pl { position:absolute; left:50%; top:50%; width:0; height:0; transform-style:preserve-3d; }
  .fn-f { position:absolute; width:420px; height:236px; border-radius:18px; overflow:hidden; border:2px solid rgba(255,255,255,.28);
    box-shadow:0 20px 60px rgba(0,0,0,.6); }
  .fn-f img { width:100%; height:100%; object-fit:cover; display:block; filter:brightness(.62) saturate(1.1); }
  .fn-vg { position:absolute; inset:0; background:radial-gradient(ellipse 62% 52% at 50% 50%, rgba(3,4,10,.86), rgba(3,4,10,.35) 70%, rgba(3,4,10,.75)); }
  .fn-tx { position:absolute; left:0; right:0; top:330px; text-align:center; }
  .fn-l { display:block; line-height:1.08; white-space:nowrap; }
  .fn-l0 { font-weight:700; font-size:118px; color:#fff; letter-spacing:-.02em; }
  .fn-l1 { font-weight:700; font-size:156px; color:#fff; letter-spacing:-.025em; margin-top:6px; }
  .fn-w { display:inline-block; opacity:0; margin:0 .12em; text-shadow:0 0 30px rgba(255,255,255,.25); }
  .fn-w.hi { background:linear-gradient(100deg, #B794FF 10%, #B08CFF 90%); -webkit-background-clip:text; background-clip:text; color:transparent;
    text-shadow:none; filter:drop-shadow(0 0 26px rgba(183,148,255,.65)) drop-shadow(0 0 60px rgba(155,107,255,.55)); }
  .fn-sw { position:absolute; top:300px; height:480px; width:320px; left:-500px; transform:skewX(-18deg);
    background:linear-gradient(90deg, transparent, rgba(255,255,255,.22), transparent); mix-blend-mode:screen; }
  .fn-rg { position:absolute; left:1250px; top:550px; width:40px; height:40px; margin:-20px 0 0 -20px; border-radius:50%;
    border:4px solid rgba(183,148,255,.95); box-shadow:0 0 40px rgba(183,148,255,.8), inset 0 0 30px rgba(155,107,255,.7); opacity:0; }
  .fn-p { position:absolute; left:1250px; top:550px; width:8px; height:8px; margin:-4px 0 0 -4px; border-radius:50%; opacity:0; }
  .fn-p.c { background:#e2d4ff; box-shadow:0 0 12px #B794FF; } .fn-p.v { background:#d6c4ff; box-shadow:0 0 12px #9B6BFF; }
</style>
"""


def _neon_trio_html(b):
    bid, t_in, t_out = b["id"], b["in"], b["out"]
    r = _semilla(120, 11)
    dots = "".join('<div class="nt-dot" id="%s-d%d" style="left:%dpx;top:%dpx;opacity:%.2f"></div>'
                   % (bid, k, int(r[3 * k] * 1920), int(r[3 * k + 1] * 1080), 0.15 + 0.5 * r[3 * k + 2]) for k in range(36))
    cols, js = "", []
    xs = [140, 700, 1260]
    for i, (texto, at, ic, color) in enumerate(b["items"]):
        partes = texto.split(" ", 1)
        palabra = '%s <em>%s</em>' % (partes[0], partes[1]) if len(partes) > 1 else texto
        cols += ('<div class="nt-col %s" id="%s-c%d" style="left:%dpx"><svg class="nt-ic" viewBox="0 0 100 100">%s</svg><div class="nt-w" id="%s-w%d">%s</div></div>'
                 % (color, bid, i, xs[i], "".join(p.replace("/>", ' pathLength="1"/>') for p in NEON[ic]), bid, i, palabra))
        js.append("tl.to('#%s-c%d .nt-ic > *', { strokeDashoffset: 0, duration: 0.7, ease: 'power2.inOut', stagger: 0.05 }, %.3f);" % (bid, i, at - 0.12))
        js.append("tl.fromTo('#%s-c%d .nt-ic', { scale: .82, y: 20 }, { scale: 1, y: 0, duration: 0.6, ease: 'power3.out' }, %.3f);" % (bid, i, at - 0.12))
        js.append("tl.fromTo('#%s-w%d', { opacity: 0, filter: 'blur(16px)', y: 14, scale: 1.08 }, "
                  "{ opacity: 1, filter: 'blur(0px)', y: 0, scale: 1, duration: 0.5, ease: 'power3.out' }, %.3f);" % (bid, i, at))
        if i > 0:
            js.append("tl.to('#%s-c%d', { opacity: 0.5, duration: 0.35 }, %.3f);" % (bid, i - 1, at))
    ult = b["items"][-1][1]
    js.append("tl.to('#%s-c0, #%s-c1', { opacity: 1, duration: 0.35 }, %.3f);" % (bid, bid, ult + 0.7))
    glows = ('<div class="nt-gl" id="%s-g0" style="left:-80px;top:-300px"></div><div class="nt-gl v" id="%s-g1" style="left:900px;top:320px"></div>' % (bid, bid))
    inner = '<div class="nt-st" id="%s-st">%s%s%s</div>' % (bid, glows, dots, cols)
    js += [
        "tl.to('#%s-g0', { opacity: 1, duration: 0.6 }, %.3f);" % (bid, t_in),
        "tl.to('#%s-g1', { opacity: 1, duration: 0.6 }, %.3f);" % (bid, ult - 0.2),
        "tl.fromTo('#%s-st', { scale: 1 }, { scale: 1.06, transformOrigin: '960px 520px', duration: %.3f, ease: 'none' }, %.3f);" % (bid, t_out - t_in, t_in),
        "tl.to('#%s-st', { opacity: 0, duration: 0.22, ease: 'power2.in' }, %.3f);" % (bid, t_out - 0.24),
    ]
    for k in range(36):
        js.append("tl.to('#%s-d%d', { y: %d, x: %d, duration: %.3f, ease: 'none' }, %.3f);"
                  % (bid, k, -60 - int(r[80 + k % 40] * 90), int((r[40 + k] - 0.5) * 60), t_out - t_in, t_in))
    return inner, js


def _final_nivel_html(b):
    bid, t_in, t_out = b["id"], b["in"], b["out"]
    imgs = b["imgs"]
    frames, k = "", 0
    for fila in range(4):
        for col in range(5):
            x = (col - 2) * 460 - 210 + (fila % 2) * 120
            y = (fila - 1.5) * 276 - 118
            frames += '<div class="fn-f" style="left:%dpx;top:%dpx"><img src="%s" alt="" /></div>' % (x, y, imgs[k % len(imgs)])
            k += 1
    lineas = ["", ""]
    js = []
    for i, (texto, at, ln, hi) in enumerate(b["palabras"]):
        lineas[ln] += '<span class="fn-w%s" id="%s-w%d">%s</span>' % (" hi" if hi else "", bid, i, texto)
        if hi:
            js.append("tl.fromTo('#%s-w%d', { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.55, ease: 'expo.out' }, %.3f);" % (bid, i, at - 0.08))
            golpe = at
        else:
            js.append("tl.fromTo('#%s-w%d', { opacity: 0, y: 26, filter: 'blur(18px)' }, "
                      "{ opacity: 1, y: 0, filter: 'blur(0px)', duration: 0.45, ease: 'power3.out' }, %.3f);" % (bid, i, at - 0.06))
    r = _semilla(240, 23)
    parts = ""
    for p in range(56):
        ang = 2 * math.pi * (p / 56.0) + r[p] * 0.3
        dist = 380 + r[60 + p] * 520
        parts += '<div class="fn-p %s" id="%s-p%d"></div>' % ("c" if p % 2 else "v", bid, p)
        js.append("tl.fromTo('#%s-p%d', { opacity: 1, x: 0, y: 0, scale: %.2f }, { opacity: 0, x: %d, y: %d, scale: .3, duration: %.2f, ease: 'power3.out', immediateRender: false }, %.3f);"
                  % (bid, p, 0.8 + r[120 + p] * 1.2, int(math.cos(ang) * dist * 1.25), int(math.sin(ang) * dist * 0.75), 0.9 + r[150 + p] * 0.5, golpe + 0.02))
    texto = ('<div class="fn-tx" id="%s-tx"><span class="fn-l fn-l0">%s</span><span class="fn-l fn-l1">%s</span></div>' % (bid, lineas[0], lineas[1]))
    inner = ('<div class="fn-st" id="%s-st"><div class="fn-gl v" id="%s-gv"></div><div class="fn-gl c" id="%s-gc"></div>'
             '<div class="fn-3d"><div class="fn-pl" id="%s-pl">%s</div></div><div class="fn-vg"></div>%s<div class="fn-rg" id="%s-rg"></div>%s'
             '<div class="fn-sw" id="%s-sw"></div></div>' % (bid, bid, bid, bid, frames, parts, bid, texto, bid))
    d = t_out - t_in
    js = [
        "tl.fromTo('#%s-pl', { rotationX: 30, rotationZ: -10, z: -1500, opacity: 0 }, { rotationX: 22, rotationZ: -5, z: -420, opacity: 1, duration: %.3f, ease: 'power2.out' }, %.3f);"
        % (bid, max(0.6, golpe - t_in - 0.02), t_in),
        "tl.to('#%s-gv', { opacity: 1, duration: 0.8 }, %.3f);" % (bid, t_in),
        "tl.to('#%s-gc', { opacity: 1, duration: 0.8 }, %.3f);" % (bid, t_in + 0.4),
        "tl.fromTo('#%s-tx', { scale: 0.96 }, { scale: 1.03, transformOrigin: '960px 540px', duration: %.3f, ease: 'none' }, %.3f);" % (bid, d, t_in),
    ] + js + [
        "tl.fromTo('#%s-rg', { opacity: 1, scale: 1 }, { opacity: 0, scale: 46, duration: 0.9, ease: 'power2.out', immediateRender: false }, %.3f);" % (bid, golpe + 0.02),
        "tl.fromTo('#%s-sw', { x: 0 }, { x: 2600, duration: 0.8, ease: 'power2.inOut' }, %.3f);" % (bid, golpe + 0.15),
        "tl.to('#%s-pl', { z: -260, duration: 0.5, ease: 'power3.out' }, %.3f);" % (bid, golpe),
        "tl.to('#%s-gv, #%s-gc', { scale: 1.25, duration: 0.6, ease: 'power2.out' }, %.3f);" % (bid, bid, golpe),
    ]
    return inner, js


# ------------------------------------------------------------------ lente de puntos

def lente(id_, t_in, cierre, t_out, cx=960, cy=440, anchor="-"):
    """Marco de puntos violeta alrededor de la cámara: entra desde los bordes y encuadra al presentador;
    desde `cierre` el anillo se cierra sobre (cx, cy) hasta dejar el cuadro en negro en `t_out`, donde arranca lo que sigue."""
    return {"type": "lente", "id": id_, "in": round(t_in, 2), "cierre": round(cierre, 2), "out": round(t_out, 2), "cx": cx, "cy": cy, "anchor": anchor}


LENTE_JS = """
        const __B_cv = document.getElementById('__B-cv'), __B_g = __B_cv.getContext('2d'), __B_p = { t: __IN };
        function __B_draw(t) {
          const g = __B_g, CX = __CX, CY = __CY, IN = __IN, CI = __CI, OUT = __OUT;
          const cl = (v) => Math.max(0, Math.min(1, v)), lerp = (a, b, k) => a + (b - a) * k;
          g.clearRect(0, 0, 1920, 1080);
          const a = cl((t - IN) / 0.35);
          let R;
          if (t < IN + 0.7) { const k = cl((t - IN) / 0.7); R = lerp(1500, 860, 1 - Math.pow(1 - k, 3)); }
          else if (t < CI) { R = 860 - 50 * cl((t - IN - 0.7) / (CI - IN - 0.7)) + 14 * Math.sin((t - IN) * 3.1); }
          else { const k = cl((t - CI) / (OUT - CI - 0.08)); R = (810 + 14 * Math.sin((CI - IN) * 3.1)) * (1 - Math.pow(k, 2.2)); }
          const cerrando = t >= CI ? cl((t - CI) / 0.18) : 0;
          // base oscura violeta afuera del anillo; al cerrarse, negro total
          g.save(); g.beginPath(); g.rect(0, 0, 1920, 1080); g.arc(CX, CY, Math.max(0, R), 0, 6.2832, true);
          const base = g.createRadialGradient(CX, CY, Math.max(0, R), CX, CY, R + 420);
          base.addColorStop(0, 'rgba(18,8,40,' + (0.25 * a + 0.75 * cerrando).toFixed(3) + ')');
          base.addColorStop(1, 'rgba(6,3,16,' + (0.9 * a + 0.1 * cerrando).toFixed(3) + ')');
          g.fillStyle = base; g.fill('evenodd'); g.restore();
          // tinte de luz violeta adentro del borde
          const tint = g.createRadialGradient(CX, CY, Math.max(0, R * 0.5), CX, CY, Math.max(1, R + 1));
          tint.addColorStop(0, 'rgba(155,107,255,0)'); tint.addColorStop(1, 'rgba(140,90,255,' + (0.42 * a).toFixed(3) + ')');
          g.fillStyle = tint; g.beginPath(); g.arc(CX, CY, Math.max(1, R + 1), 0, 6.2832); g.fill();
          // trama de puntos: grandes sobre el borde, medianos hacia afuera
          g.globalCompositeOperation = 'lighter';
          const STEP = 15, W = 150;
          for (let y = STEP / 2; y < 1080; y += STEP) for (let x = STEP / 2; x < 1920; x += STEP) {
            const u = (Math.hypot(x - CX, y - CY) - R) / W; if (u < -1.5) continue;
            const pico = Math.exp(-u * u * 2.0), I = (u < 0 ? pico : Math.max(pico, 0.42 * Math.exp(-u * 0.25))) * a;
            const r = 7.0 * I * (0.9 + 0.1 * Math.sin(x * 0.045 + y * 0.03 + t * 5)); if (r < 0.6) continue;
            const w = cl(pico);
            g.fillStyle = 'rgb(' + Math.round(lerp(110, 196, w)) + ',' + Math.round(lerp(60, 150, w)) + ',255)';
            g.beginPath(); g.arc(x, y, r, 0, 6.2832); g.fill();
          }
          g.globalCompositeOperation = 'source-over';
          if (t >= OUT - 0.08) { g.fillStyle = '#03040a'; g.fillRect(0, 0, 1920, 1080); }
        }
        tl.fromTo(__B_p, { t: __IN }, { t: __OUT, duration: __DUR, ease: 'none', onUpdate: () => __B_draw(__B_p.t) }, __IN);"""


def _lente_html(b):
    bid = b["id"]
    js = (LENTE_JS.replace("__B", bid.replace("-", "_")).replace("'%s_cv'" % bid.replace("-", "_"), "'%s-cv'" % bid)
           .replace("__IN", "%.3f" % b["in"]).replace("__CI", "%.3f" % b["cierre"]).replace("__OUT", "%.3f" % b["out"])
           .replace("__DUR", "%.3f" % (b["out"] - b["in"])).replace("__CX", str(b["cx"])).replace("__CY", str(b["cy"])))
    inner = '<canvas id="%s-cv" width="1920" height="1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px"></canvas>' % bid
    return inner, [js.strip()]

