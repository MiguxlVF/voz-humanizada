# Voz humanizada

Método y skill de [MiguxlVF](https://github.com/MiguxlVF) para que la narración sintética suene humana. Funciona como skill para agentes de IA (Claude Code y compatibles) o directamente desde la terminal.

*The MiguxlVF method to make synthetic narration sound human, packaged as an AI agent skill. Instructions in English inside `SKILL.md`.*

## Qué hace

Un motor de voz lee todo igual: misma velocidad, mismas pausas, mismo sonido. Esta skill rompe esa uniformidad:

- Mezcla dos voces prediseñadas, separando el timbre del ritmo, para crear una voz propia.
- Genera frase por frase, con una velocidad un poco distinta en cada una.
- Usa pausas de distinta duración después de frases y comas.
- Agrega respiraciones reales antes de las frases largas (opcional, grabadas por vos).
- Ajusta tono y color con ecualización, para una voz clara y fresca.
- Mide la voz (tono, melodía, brillo) para ajustarla con números y no a ojo.

La explicación de cada técnica está en [`skills/voz-humanizada/references/metodo.md`](skills/voz-humanizada/references/metodo.md).

## Instalación

Copiá la carpeta `skills/voz-humanizada` a la carpeta de skills de tu agente (por ejemplo `~/.claude/skills/`).

Requisitos:

- El paquete de Python del motor de voz indicado en la receta (campos `engine` y `model` de `receta-ejemplo.json`), con la licencia de su modelo aceptada.
- `numpy` y `soundfile`.
- `ffmpeg` con el filtro `rubberband`.

## Uso directo

```bash
python skills/voz-humanizada/assets/humanizar.py skills/voz-humanizada/assets/receta-ejemplo.json "Tu texto aquí." salida.wav
python skills/voz-humanizada/assets/analiza_voz.py mi-voz=salida.wav
```

## Uso responsable

No uses esta skill para clonar ni imitar la voz de una persona real sin su permiso. Una voz de referencia sirve para medir estilo (velocidad, pausas, tono, brillo), no para copiar su timbre. Las voces generadas siguen las restricciones de la licencia del motor de voz, que prohíbe usarlas para engañar, suplantar a otras personas o desinformar.

## Licencia

El método y el código de esta skill son de MiguxlVF y tienen licencia MIT (ver `LICENSE`). El motor de voz se instala aparte, con su propia licencia, y no se incluye aquí.
