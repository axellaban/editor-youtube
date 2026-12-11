"""Piezas propias (scripts/piezas.py): que se materialicen en HTML/JS y que la cámara de los world no corte objetos."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import piezas  # noqa: E402


class TestMaterializar(unittest.TestCase):
    def test_piezas_salen_de_beats(self):
        sb = {"beats": [
            piezas.equipo(0.0, 4.0, 3, intro=True),
            piezas.tag(2, 4, "Mi estilo", 4.0, 7.0),
            piezas.mosaico("mo", ["img/a.png", "img/b.png", "img/c.png", "img/d.png"], 0.2, 5.0),
            piezas.controles("ct", "Antes de entregar", [("Resolución", "3840 × 2160", 1.0), ("Volumen", "−14 LUFS", 2.0)], 0.5, 4.0),
            {"type": "line", "id": "l1", "text": "Una frase", "em": [1], "in": 0, "out": 2},
        ]}
        piezas.materializar(sb)
        self.assertEqual([b["type"] for b in sb["beats"]], ["line"])
        for cosa in ("host-mapa3", "host-tg2", "host-mo", "host-ct", "ct-r"):
            self.assertIn(cosa, sb["raw_html"])
        self.assertIn("tl.", sb["raw_js"])

    def test_nuevos_suben_despues(self):
        b = piezas.equipo(0.0, 6.0, 8, nuevos_at=3.0, total=9)
        sb = {"beats": [b]}
        piezas.materializar(sb)
        self.assertIn("3.000", sb["raw_js"])


class TestCamara(unittest.TestCase):
    def mundo(self):
        return {"type": "world", "id": "w", "in": 0.0, "out": 8.0, "title": "Un título",
                "nodes": [{"id": "a", "kind": "card", "x": 500, "y": 600, "w": 400, "h": 300},
                          {"id": "b", "kind": "card", "x": 1420, "y": 600, "w": 400, "h": 300}],
                "cam": [[0.0, 960, 540, 1.0], [1.0, 560, 600, 1.6, 1.0]]}

    def test_ningun_objeto_cortado(self):
        b = self.mundo()
        piezas.encuadrar(b)
        cajas = [piezas._caja(n) for n in b["nodes"]]
        for c in b["cam"]:
            self.assertTrue(piezas._pose_limpia(cajas, c[1], c[2], c[3], 0, m=0, techo=0) or c[3] <= 1.0001)
            hw, hh = 960.0 / c[3], 540.0 / c[3]
            self.assertTrue(hw - 0.5 <= c[1] <= 1920 - hw + 0.5 and hh - 0.5 <= c[2] <= 1080 - hh + 0.5)

    def test_ventana_entera(self):
        b = self.mundo()
        b["window"] = {"x": 140, "y": 110, "w": 1640, "h": 860, "title": "Ventana"}
        piezas.ventana_entera(b)
        self.assertEqual(b["cam"][0][3], 1.0)
        self.assertLessEqual(b["cam"][1][3], 1.05)

    def test_ecuacion_en_orden(self):
        w = piezas.ecuacion("eq", [("A", 1.0, ""), ("÷", 2.0, "op"), ("B", 1.5, ""), ("=", 3.0, "op"), ("C", 4.0, "em")], 0.5, 6.0, "-")
        cartas = [n for n in w["nodes"] if n["kind"] == "card"]
        self.assertEqual([n["label"] for n in cartas], ["A", "B", "C"])
        self.assertLess(cartas[0]["x"], cartas[1]["x"])
        self.assertIn("lit", cartas[2])


class TestLint(unittest.TestCase):
    def test_avisa_frase_larga(self):
        sb = {"beats": [{"type": "line", "id": "l", "text": "una dos tres cuatro cinco seis siete ocho", "em": [0]}]}
        self.assertTrue(piezas.lint("s", sb))


if __name__ == "__main__":
    unittest.main()
