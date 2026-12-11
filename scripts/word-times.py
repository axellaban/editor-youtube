#!/usr/bin/env python3
"""word-times.py: kinetic lines. Gives every `line` beat of a storyboard the time each of its words is said (`words_at`),
so compose.py lands each word on the voice: its letters slide in from the right out of a blur, staggered.

A line word is matched to the transcript in order, inside the beat's window (in - 0.5 s to out), fuzzy on case,
accents and punctuation. A word the voice does not say verbatim (Whisper spelling, a paraphrase) lands 0.14 s after the
one before it. Times are pulled 0.04 s ahead of the voice, kept in order and inside the beat. Lines with `shimmer`
keep the word-level entrance and are skipped. Without `words_at`, compose.py staggers the words 0.14 s apart.

Usage: python3 word-times.py --transcript W/transcript.json --storyboard videos/<p>/storyboard.json [--offset T] [--dry]
  --offset T   the project starts T seconds into the transcript's timeline (a section cut out of a longer edit)
  --dry        print the times, do not write the storyboard
"""
import argparse, json, re, unicodedata

ap = argparse.ArgumentParser()
ap.add_argument("--transcript", required=True)
ap.add_argument("--storyboard", required=True)
ap.add_argument("--offset", type=float, default=0.0)
ap.add_argument("--dry", action="store_true")


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ]", "", s)


def words_at(beat, words, offset=0.0, gap=0.14, lead=0.04, window=12):
    """Times (relative to the project) for each word of `beat["text"]`; `words` = [{text, start, end}] of the transcript."""
    t_in, t_out = float(beat["in"]), float(beat["out"])
    voice = [w for w in words if t_in - 0.5 <= float(w["start"]) - offset <= t_out]
    keys, j, times = [norm(w["text"]) for w in voice], 0, []
    for w in beat["text"].split(" "):
        k = norm(w)
        hit = next((i for i in range(j, min(len(voice), j + window)) if keys[i] == k), None) if k else None
        if hit is None:
            times.append(None)
        else:
            times.append(float(voice[hit]["start"]) - offset)
            j = hit + 1
    last = t_in + 0.05 - gap
    for i, h in enumerate(times):
        h = last + gap if h is None else max(h - lead, last + 0.06)
        times[i] = last = round(min(max(h, t_in + 0.05), t_out - 0.5), 3)
    return times


def main():
    a = ap.parse_args()
    d = json.load(open(a.transcript, encoding="utf-8"))
    words = d["words"] if isinstance(d, dict) and "words" in d else d
    sb = json.load(open(a.storyboard, encoding="utf-8"))
    n = 0
    for b in sb.get("beats", []):
        if b.get("type") != "line" or b.get("shimmer"):
            continue
        b["words_at"] = words_at(b, words, a.offset)
        n += 1
        print("%-8s %-40s %s" % (b["id"], b["text"][:40], " ".join("%.2f" % t for t in b["words_at"])))
    if not a.dry:
        json.dump(sb, open(a.storyboard, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d line(s) %s" % (n, "(dry run)" if a.dry else "written"))


if __name__ == "__main__":
    main()
