#!/usr/bin/env python3
"""transcribir.py: transcripción palabra por palabra en castellano rioplatense con Whisper large-v3 (MLX, local).

Reemplaza a `npx hyperframes transcribe --engine parakeet`, el transcriptor de la skill original: Whisper large-v3
transcribe bien el castellano rioplatense. Necesita `pip install mlx-whisper` (Mac con Apple Silicon). Escribe el mismo
formato que leen paper-cut, hand-cut, edge-audit, dead-air, beat-check y phrase-times:

    {"language": "es", "model": "...", "duration": 123.4, "words": [{"text": "Hola,", "start": 0.52, "end": 0.81}, ...]}

Uso (desde la raíz del proyecto, con el Python que tiene mlx_whisper):
  python3 .claude/skills/editor-youtube/scripts/transcribir.py --audio W/audio-raw.wav --out W/transcript-raw.json
  [--prompt "Claude Code, HyperFrames, Peverelli"]  nombres propios que Whisper tiene que escribir bien
  [--txt]                                           además, W/<nombre>.txt con una línea por segmento y su tiempo

El audio conviene en WAV mono 16 kHz (ffmpeg -vn -acodec pcm_s16le -ar 16000 -ac 1).
"""
import argparse, json, os, sys

ap = argparse.ArgumentParser()
ap.add_argument("--audio", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--prompt", default="Claude Code, HyperFrames, IA.")
ap.add_argument("--model", default="mlx-community/whisper-large-v3-mlx")
ap.add_argument("--language", default="es")
ap.add_argument("--txt", action="store_true")
a = ap.parse_args()

try:
    import mlx_whisper
except ImportError as e:
    # Dos causas conocidas: el Python no lo tiene (pip install mlx-whisper) o el sandbox no deja ver la GPU
    # («No Metal device available»): en ese caso correrlo fuera del sandbox.
    sys.exit("no se pudo cargar mlx_whisper: %s" % e)

res = mlx_whisper.transcribe(a.audio, path_or_hf_repo=a.model, language=a.language, word_timestamps=True,
                             condition_on_previous_text=False, temperature=0.0, initial_prompt=a.prompt)
words, lines = [], []
for s in res.get("segments", []):
    for w in s.get("words", []):
        t = w["word"].strip()
        if not t:
            continue
        words.append({"text": t, "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3),
                      "p": round(float(w.get("probability", 0)), 2)})
    lines.append("[%8.2f - %8.2f] %s" % (s["start"], s["end"], s["text"].strip()))

os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
dur = words[-1]["end"] if words else 0.0
json.dump({"language": a.language, "model": a.model, "duration": dur, "words": words},
          open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if a.txt:
    open(os.path.splitext(a.out)[0] + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
low = sum(1 for w in words if w["p"] < 0.4)
print("OK %d palabras, %.1f s, %d con probabilidad < 0.40 (revisalas en los bordes) -> %s" % (len(words), dur, low, a.out))
