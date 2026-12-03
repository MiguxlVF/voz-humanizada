# The humanization method

A text-to-speech engine reads every sentence at the same pace, with the same pauses and the same sound. People don't. Each step below removes one of those uniformities.

## 1. Blend two voices

The voice engine stores each preset voice as two parts: `ttl` (timbre, how it sounds) and `dp` (rhythm, how it paces). `humanizar.py` mixes them separately: `timbre_a` sets how much of voice A's timbre is used and `rhythm_a` how much of its rhythm. Values above 1 push past voice A, which exaggerates its character. That is useful when the more expressive voice still sounds too flat.

## 2. Synthesize phrase by phrase

The text is cut into sentences and long sentences are cut once more at a comma. Each phrase gets the next speed in `speed_pattern`. A pattern such as `[1.0, 1.05, 0.98, 1.03]` makes the voice speed up on easy phrases and slow down on others, as a speaker does. Professional voices measured for this method read at 125–190 words per minute; above about 200 a voice sounds rushed.

## 3. Pauses of different lengths

The model's own silences are trimmed and replaced by the recipe's pauses, which cycle through different values: longer after a sentence (about 0.35–0.45 s), shorter after a clause (about 0.15–0.25 s). Identical pauses are one of the clearest signs of a machine.

## 4. Real breaths (optional)

Short breath clips placed before long sentences add the small noise people make when they take air. Record your own: cut 0.3–0.4 s from a quiet gap in your recording, add 60 ms fades, and save them as 44.1 kHz mono WAV in a folder named in `breaths_dir`. Keep them quiet (`breath_gain_db` around -14).

## 5. Pitch and colour

`pitch_factor` shifts the pitch while keeping the formants, so the voice does not sound distorted (1.06 is about one semitone up, 0.94 one down). The `post_chain` EQ removes rumble below 90 Hz, cleans the 250–450 Hz area that sounds boxy, and adds presence at 3–5 kHz, which is what makes a voice sound clear and fresh. A light compressor and loudness normalisation to -16 LUFS finish it for video.

## 6. Measure instead of guessing

`analiza_voz.py` prints the median pitch, the melody range in semitones (10th to 90th percentile), the brightness (spectral centroid) and the energy of six bands. Measure a reference voice you like and move your recipe's numbers toward it, one group at a time. A reference guides style only: never copy another person's timbre.
