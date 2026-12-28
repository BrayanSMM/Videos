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
FINAL_VIDEO = OUTPUT / "episodio-01.mp4"
MODEL = "es_ES-davefx-medium"
FPS = 30
SCENE_SECONDS = 8.5

# Cada párrafo corresponde a una escena del episodio narrativo.
SCENES = [
    "A las tres y treinta y tres de la madrugada, el móvil de Daniel vibró. Un mensaje de un número desconocido iluminó la habitación.",
    "Decía: mañana no salgas de casa. Daniel soltó una risa nerviosa. Entonces llegó otro mensaje: soy tú, dentro de diez años.",
    "Pensó que era una broma, hasta que recibió una fotografía de su dormitorio. La imagen parecía tomada desde dentro de su propia casa.",
    "Daniel amplió la foto. Detrás de él había una silueta oscura. El teléfono vibró otra vez: no estás solo en casa.",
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

    print("Analizando la narración para obtener tiempos reales de cada palabra...")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("Falta faster-whisper. Instálalo con: python -m pip install faster-whisper", file=sys.stderr)
        return 1

    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segments, _info = model.transcribe(
        str(narration), language="es", word_timestamps=True, vad_filter=True
    )
    words = [word for segment in segments if segment.words for word in segment.words]
    if not words:
        print("ERROR: Whisper no ha detectado palabras en la narración.", file=sys.stderr)
        return 1

    # Agrupa pocas palabras por línea y anima el resaltado karaoke según el tiempo real de cada palabra.
    groups = []
    current = []
    for word in words:
        current.append(word)
        if len(current) >= 4 or word.word.strip().endswith((".", ",", "?", "!", ";", ":")):
            groups.append(current)
            current = []
    if current:
        groups.append(current)

    def ass_time(seconds: float) -> str:
        total = max(0, round(seconds * 100))
        hours, remainder = divmod(total, 360000)
        minutes, remainder = divmod(remainder, 6000)
        secs, centis = divmod(remainder, 100)
        return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"

    ass_lines = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080",
        "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,Arial,44,&H00FFFFFF,&H0000FFFF,&H00101018,&HCC080A16,-1,0,0,0,100,100,0,0,3,10,0,2,90,90,300,1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
    ]
    for group in groups:
        karaoke_text = []
        for item in group:
            duration_cs = max(1, round((item.end - item.start) * 100))
            safe_word = item.word.strip().replace("{", "").replace("}", "")
            karaoke_text.append(f"{{\\kf{duration_cs}}}{safe_word}")
        phrase = " ".join(karaoke_text)
        ass_lines.append(
            f"Dialogue: 0,{ass_time(group[0].start)},{ass_time(group[-1].end)},Default,,0,0,0,,{phrase}"
        )
    subtitle_file = OUTPUT / "subtitulos-sincronizados.ass"
    subtitle_file.write_text("\n".join(ass_lines) + "\n", encoding="utf-8-sig")

    print("Renderizando el vídeo con subtítulos sincronizados...")
    run([
        "ffmpeg", "-y", "-i", str(VIDEO), "-i", str(narration),
        "-vf", "subtitles=output/subtitulos-sincronizados.ass",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(FINAL_VIDEO)
    ])

    print(f"\\nLISTO: {FINAL_VIDEO}")
    print("Subtítulos karaoke: cada palabra se resalta al pronunciarse, usando sus tiempos detectados.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as error:
        print(f"ERROR al ejecutar un programa externo: {error}", file=sys.stderr)
        raise SystemExit(error.returncode or 1)
