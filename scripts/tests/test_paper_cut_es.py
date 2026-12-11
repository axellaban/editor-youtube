"""paper-cut.py en castellano rioplatense (adaptación al castellano): marcadores, muletillas y acentos."""
import os, unittest
from .helpers import load, run, scratch, write


def palabras(frases, paso=0.35, pausa=1.2):
    """Una lista de oraciones -> transcript de palabras con tiempos sintéticos."""
    out, t = [], 0.5
    for f in frases:
        for w in f.split():
            out.append({"text": w, "start": round(t, 3), "end": round(t + 0.3, 3)})
            t += paso
        t += pausa
    return {"words": out}, t + 1.0


class PaperCutCastellano(unittest.TestCase):
    def cortar(self, frases):
        d = scratch(self)
        tr, dur = palabras(frases)
        p = write(os.path.join(d, "transcript-raw.json"), tr)
        r = run("paper-cut.py", "--transcript", p, "--duration", "%.2f" % dur, "--out-dir", d)
        self.assertEqual(r.returncode, 0, r.stderr)
        return [x["text"] for x in load(os.path.join(d, "cut-list.json"))["removed"] if not x["reason"].startswith("silence")]

    def test_corta_eso_saca_el_marcador_y_la_frase_anterior(self):
        quitadas = self.cortar(["Arranqué con un bot de Telegram.", "Cortá eso.", "Arranqué con un bot en WhatsApp que anda."])
        self.assertIn("Arranqué con un bot de Telegram.", quitadas)
        self.assertIn("Cortá eso.", quitadas)
        self.assertNotIn("Arranqué con un bot en WhatsApp que anda.", quitadas)

    def test_te_lo_repito_es_relato_no_retoma(self):
        quitadas = self.cortar(["El cliente pagó la primera cuota.", "Te lo repito: el costo inicial fue cero."])
        self.assertEqual(quitadas, [])

    def test_de_nuevo_solo_marca_retoma(self):
        quitadas = self.cortar(["Mañana subo el tablero terminado.", "De nuevo.", "Hoy armé la planilla de costos."])
        self.assertIn("De nuevo.", quitadas)
        self.assertIn("Mañana subo el tablero terminado.", quitadas)

    def test_retoma_con_acentos_gana_la_ultima(self):
        quitadas = self.cortar(["La demo está lista en Vercel.", "La demo está lista en Vercel desde ayer."])
        self.assertEqual(quitadas, ["La demo está lista en Vercel."])

    def test_muletilla_al_principio_pierde_contra_la_toma_limpia(self):
        quitadas = self.cortar(["Mostré el tablero completo.", "Bueno, mostré el tablero completo."])
        self.assertEqual(quitadas, ["Bueno, mostré el tablero completo."])


if __name__ == "__main__":
    unittest.main()
