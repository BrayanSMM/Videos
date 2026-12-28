"""Genera cuatro narraciones con Piper y las monta sobre el Short de Remotion.

Ejecutar desde la raíz del proyecto:
    python scripts/render_with_voice.py

Requisitos:
    python -m pip install piper-tts
    FFmpeg instalado y disponible en PATH
    Modelo es_ES-davefx-medium descargado en la raíz del proyecto
    output/mente-flash-demo.mp4 renderizado previamente
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output"
VIDEO = OUTPUT / "mente-flash-demo.mp4"
FINAL_VIDEO = OUTPUT / "mente-flash-con-voz.mp4"
MODEL = "es_ES-davefx-medium"
FPS = 30
SCENE_SECONDS = 7.5

# Cada párrafo corresponde a una de las cuatro escenas del vídeo.
SCENES = [
    "Tu cerebro puede aprender más rápido cuando participas activamente. No se trata de memorizar sin pensar, sino de comprender cada idea.",
    "Antes de leer un tema, mira el título y hazte preguntas. Así tu mente busca respuestas y presta más atención.",
    "Después, cierra el libro y explica lo aprendido con tus propias palabras. Si te atascas, vuelve a revisar esa parte.",
    "Por último, practica un poco cada día y repasa lo importante. Guarda este consejo y síguenos para aprender más.",
]


def run(command: list[str], *, input_text: str | None = None) -> None:
    subprocess.run(command, cwd=ROOT, input=input_text, text=True, check=True)


def main() -> int:
    if shutil.which("ffmpeg") is None:
        print("ERROR: FFmpeg no está disponible en PATH.", file=sys.stderr)
        return 1
    if not VIDEO.exists():
        print(f"ERROR: No encuentro {VIDEO}. Primero ejecuta npm.cmd run render:demo.", file=sys.stderr)
        return 1

    OUTPUT.mkdir(exist_ok=True)
    segment_files: list[Path] = []

    for index, paragraph in enumerate(SCENES, start=1):
        raw_wav = OUTPUT / f"narracion-escena-{index}-raw.wav"
        fixed_wav = OUTPUT / f"narracion-escena-{index}.wav"
        print(f"Generando narración de la escena {index}/4...")
        run([
            sys.executable, "-m", "piper_tts",
            "-m", MODEL,
            "-f", str(raw_wav),
            "--", paragraph,
        ])
        # Cada bloque ocupa exactamente 7,5 segundos, igual que su escena.
        run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", f"apad=pad_dur={SCENE_SECONDS},atrim=duration={SCENE_SECONDS}",
            "-ar", "22050", "-ac", "1",
            str(fixed_wav),
        ])
        segment_files.append(fixed_wav)

    concat_file = OUTPUT / "narracion-lista.txt"
    concat_file.write_text(
        "".join(f"file '{path.name}'\n" for path in segment_files),
        encoding="utf-8",
    )
    narration = OUTPUT / "narracion-completa.wav"
    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-c:a", "pcm_s16le", str(narration),
    ])

    print("Montando la narración sobre el vídeo...")
    run([
        "ffmpeg", "-y", "-i", str(VIDEO), "-i", str(narration),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", str(FINAL_VIDEO),
    ])

    print(f"\nLISTO: {FINAL_VIDEO}")
    print("La narración está dividida en cuatro bloques sincronizados con las cuatro escenas.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as error:
        print(f"ERROR al ejecutar un programa externo: {error}", file=sys.stderr)
        raise SystemExit(error.returncode or 1)
