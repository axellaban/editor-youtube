"""Piezas de la apertura (scripts/piezas_intro.py) y frases cinéticas (scripts/word-times.py)."""
import importlib.util
import os
import re
import sys
import unittest

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AQUI)
import piezas  # noqa: E402
import piezas_intro as pi  # noqa: E402

_spec = importlib.util.spec_from_file_location("word_times", os.path.join(AQUI, "word-times.py"))
wt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wt)


def apertura():
    return [
        pi.sin_editor("se", 3.2, 4.9, 6.2),
        pi.neon_trio("nt", 6.15, 9.5, [("Cada corte", 6.3, "corte", "cyan"), ("Cada sonido", 7.3, "sonido", "cyan"),
                                       ("Cada animación", 8.1, "animacion", "violet")]),
        pi.resalta("g1", 9.6, 10.15, 12.0, doc={"frase": "Mi regla clave."}),
        pi.preview_vivo("g2", 12.0, 13.9, preview={"titulo": "Mi <em>pizarrón</em>"}),
        pi.crudo_video("g3", 13.9, 15.35, 15.85, "img/crudo.jpg", "img/video.jpg", pasos=("Uno", "Dos", "Tres")),
        pi.lente("ln", 35.0, 37.4, 37.9),
        pi.final_nivel("fn", 37.8, 40.4, [("Tus", 38.2, 0, False), ("videos,", 38.5, 0, False), ("nivel", 39.7, 1, True)],
                       ["img/muro-0.jpg", "img/muro-1.jpg"]),
        {"type": "line", "id": "l1", "text": "Una frase", "em": [1], "in": 0, "out": 2},
    ]


class TestApertura(unittest.TestCase):
    def test_se_materializan(self):
        sb = {"beats": apertura()}
        piezas.materializar(sb)
        self.assertEqual([b["type"] for b in sb["beats"]], ["line"])
        for cosa in ("host-se", "host-nt", "host-g1", "host-g2", "host-g3", "host-ln", "host-fn", "ln-cv"):
            self.assertIn(cosa, sb["raw_html"])
        self.assertIn("ln_draw", sb["raw_js"])

    def test_textos_propios(self):
        sb = {"beats": apertura()}
        piezas.materializar(sb)
        for texto in ("Mi regla clave.", "Mi <em>pizarrón</em>", ">Uno<"):
            self.assertIn(texto, sb["raw_html"])
        tipeado = "".join(re.findall(r'<span class="se-ch">(.*?)</span>', sb["raw_html"]))
        self.assertEqual(tipeado, pi.SE_PEDIDO)

    def test_css_una_vez(self):
        sb = {"beats": apertura()}
        piezas.materializar(sb)
        self.assertEqual(sb["raw_html"].count(".rd-cam {"), 1)
        self.assertEqual(sb["raw_html"].count(".nt-st {"), 1)

    def test_determinista(self):
        a, b = {"beats": apertura()}, {"beats": apertura()}
        piezas.materializar(a)
        piezas.materializar(b)
        self.assertEqual(a["raw_js"], b["raw_js"])
        self.assertNotIn("Math.random", a["raw_js"])

    def test_sin_mover_espaciado(self):
        sb = {"beats": apertura()}
        piezas.materializar(sb)
        self.assertIsNone(re.search(r"letterSpacing\s*:", sb["raw_js"]))

    def test_tipeo_y_envio(self):
        b = pi.sin_editor("se", 3.2, 4.9, 6.2, pedido="Hola")
        self.assertGreater(b["tipeo"], b["tacha"])
        self.assertAlmostEqual(b["envio"], round(b["tipeo"] + 4 * pi.SE_PASO + 0.06, 2))


class TestWordTimes(unittest.TestCase):
    VOZ = [{"text": "El", "start": 21.24, "end": 21.4}, {"text": "sistema", "start": 21.54, "end": 22.0},
           {"text": "ejecutó", "start": 21.88, "end": 22.4}, {"text": "todo.", "start": 22.64, "end": 22.9}]

    def test_cada_palabra_con_la_voz(self):
        t = wt.words_at({"text": "El sistema ejecutó todo", "in": 21.14, "out": 23.1}, self.VOZ)
        self.assertEqual(t, [21.2, 21.5, 21.84, 22.6])

    def test_palabra_que_no_se_dice(self):
        t = wt.words_at({"text": "El sistema hizo todo", "in": 21.14, "out": 23.1}, self.VOZ)
        self.assertAlmostEqual(t[2], round(t[1] + 0.14, 3))
        self.assertEqual(t, sorted(t))

    def test_offset(self):
        t = wt.words_at({"text": "El sistema", "in": 1.14, "out": 3.1}, self.VOZ, offset=20.0)
        self.assertEqual(t[:2], [1.2, 1.5])


if __name__ == "__main__":
    unittest.main()
