"""Humanize synthetic narration (MiguxlVF method).

Blends two preset voices (timbre and rhythm separately), synthesizes phrase by phrase with a
slightly different pace for each one, inserts varied pauses and optional breath clips, then
applies pitch and EQ post-processing with ffmpeg.

Usage:
  python humanizar.py <recipe.json> "<text or path to .txt>" <out.wav>

Requirements: the voice engine package named in the recipe's `engine` field (with its model
licence accepted), numpy, soundfile, and ffmpeg built with the rubberband filter on PATH.
"""
import importlib
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf


def mix(a, b, w):
    """w = 1 is voice A, w = 0 is voice B; values past 1 push further toward A's character."""
    return (w * np.asarray(a) + (1 - w) * np.asarray(b)).astype(np.asarray(a).dtype)


def trim(x, sr, thresh=0.01, pad=0.03):
    """Remove the model's own leading and trailing silence so the recipe's pauses set the rhythm."""
    idx = np.where(np.abs(x) > thresh * np.abs(x).max())[0]
    if not len(idx):
        return x
    p = int(pad * sr)
    return x[max(0, idx[0] - p): idx[-1] + p]


def split_phrases(text, min_words_to_split):
    """Sentences end in . ! ? : and long ones are cut once at a comma for breathing room."""
    phrases = []
    for sent in (s.strip() for s in re.findall(r"[^.!?:]+[.!?:]?", text)):
        if not sent:
            continue
        if len(sent.split()) > min_words_to_split and "," in sent:
            third = len(sent) // 3
            cut = sent.index(",", third) if "," in sent[third:] else sent.index(",")
            phrases.append((sent[: cut + 1], False, sent))
            phrases.append((sent[cut + 1:].strip(), True, sent))
        else:
            phrases.append((sent, True, sent))
    return phrases  # (text, ends_sentence, full_sentence)


def main():
    recipe_path, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    r = json.load(open(recipe_path, encoding="utf-8"))
    text = open(src, encoding="utf-8").read().strip() if os.path.isfile(src) else src

    engine = importlib.import_module(r["engine"])  # the TTS package set in the recipe
    TTS, Style = engine.TTS, engine.Style
    tts = TTS(model=r["model"])
    sr = tts.sample_rate
    a, b = tts.get_voice_style(r["voice_a"]), tts.get_voice_style(r["voice_b"])
    style = Style(mix(a.ttl, b.ttl, r["timbre_a"]), mix(a.dp, b.dp, r["rhythm_a"]))

    breaths = []
    folder = r.get("breaths_dir")
    if folder:
        folder = os.path.join(os.path.dirname(os.path.abspath(recipe_path)), folder)
        gain = 10 ** (r.get("breath_gain_db", -14) / 20)
        for name in sorted(os.listdir(folder)):
            clip, clip_sr = sf.read(os.path.join(folder, name))
            if clip_sr == sr:
                breaths.append(np.asarray(clip, np.float32).reshape(-1) * gain)

    speeds = itertools.cycle(r["speed_pattern"])
    sent_pauses = itertools.cycle(r["pause_after_sentence"])
    clause_pauses = itertools.cycle(r["pause_after_clause"])
    out, breath_i, last_sentence = [], 0, None
    for phrase, ends_sentence, sentence in split_phrases(text, r.get("split_over_words", 14)):
        starts_long_sentence = sentence is not last_sentence and len(sentence.split()) >= r.get("breath_min_words", 8)
        if breaths and out and starts_long_sentence:
            out.append(breaths[breath_i % len(breaths)])
            out.append(np.zeros(int(0.06 * sr), np.float32))
            breath_i += 1
        last_sentence = sentence
        wav, _ = tts.synthesize(phrase, voice_style=style, total_steps=r.get("steps", 24),
                                speed=next(speeds), silence_duration=0.1, lang=r.get("lang", "es"))
        out.append(trim(np.asarray(wav, np.float32).reshape(-1), sr))
        pause = next(sent_pauses) if ends_sentence else next(clause_pauses)
        out.append(np.zeros(int(pause * sr), np.float32))

    raw = os.path.join(tempfile.mkdtemp(), "raw.wav")
    sf.write(raw, np.concatenate(out), sr)
    chain = f"rubberband=pitch={r.get('pitch_factor', 1.0)}:formant=preserved,{r['post_chain']}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", chain, "-ar", "44100", dst], check=True)
    os.remove(raw)
    print("saved", dst)


if __name__ == "__main__":
    main()
