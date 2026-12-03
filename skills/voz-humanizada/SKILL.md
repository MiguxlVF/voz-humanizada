---
name: voz-humanizada
description: "Trigger: humanize TTS voice, natural narration, synthetic voice sounds robotic, voz más natural, narración humanizada. Make synthetic narration sound human (MiguxlVF method)."
license: MIT
metadata:
  author: "MiguxlVF"
  version: "1.0"
---

## Activation Contract

Load when the user wants synthetic narration (TTS) that sounds more natural, fresher or less robotic, or wants to design a custom narration voice from preset voices.

## Hard Rules

- Never clone or imitate a real person's voice without that person's consent; a reference voice guides measured style values only (pace, pause length, pitch, brightness), never its timbre or recording.
- The user must accept the voice engine's model licence themselves before first use (see README requirements); never accept it for them.
- Breath clips come only from the user's own recordings.
- Verify every generated file: transcribe it and compare word by word with the source text before delivering.

## Decision Gates

| Situation | Action |
|---|---|
| Voice sounds rushed | Lower `speed_pattern` toward 175–185 words per minute |
| Pauses feel mechanical | Vary `pause_after_sentence` and `pause_after_clause` values |
| Voice sounds dull | Raise the 3–5 kHz bands in `post_chain` |
| Voice sounds flat | Raise `timbre_a` toward the more expressive preset (values above 1 extrapolate) |
| Sounds too deep or too high | Adjust `pitch_factor` (1.06 is about one semitone) |
| User gave a reference voice | Measure it with `assets/analiza_voz.py` and move only these numbers toward it |

## Execution Steps

1. Copy `assets/receta-ejemplo.json` and set `voice_a`, `voice_b`, blend and pace.
2. Generate: `python assets/humanizar.py <recipe.json> "<text or .txt>" <out.wav>`.
3. Measure with `python assets/analiza_voz.py name=<out.wav>`; compare with any reference.
4. Change one group of values per round and generate 2–3 variants for the user to choose.
5. Transcribe the chosen file and confirm the text is complete.

## Output Contract

Return the audio file path, the recipe used, the measured pitch, melody range, brightness and words per minute, and the transcription check result.

## References

- `references/metodo.md` — why each technique works and how to tune it.
- `assets/receta-ejemplo.json` — every recipe field with neutral values.
