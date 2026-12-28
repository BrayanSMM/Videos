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

import argparse
import json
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
def scene_duration(text: str) -> float:
    words = len(text.split())
    return round(max(14.0, min(24.0, words / 2.5 + 2.5)), 2)


CATALOG = ROOT / "series" / "episodes.json"
SCENES: list[str] = []
EPISODE_ID = 1
EPISODE_TITLE = ""


def run(command: list[str], *, input_text: str | None = None) -> None:
    subprocess.run(command, cwd=ROOT, input=input_text, text=True, check=True)


def main() -> int:
    global SCENES, EPISODE_ID, EPISODE_TITLE, FINAL_VIDEO
    parser = argparse.ArgumentParser(description="Genera un episodio de MENTE FLASH STUDIO.")
    parser.add_argument("--episode", type=int, default=1, choices=range(1, 13), help="Número de episodio (1-12).")
    args = parser.parse_args()
    if not CATALOG.exists():
        print(f"ERROR: No encuentro el catálogo {CATALOG}", file=sys.stderr)
        return 1
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    selected = next((item for item in catalog["episodes"] if item["id"] == args.episode), None)
    if selected is None or len(selected.get("scenes", [])) != 4:
        print("ERROR: El episodio debe tener exactamente cuatro escenas.", file=sys.stderr)
        return 1
    EPISODE_ID = selected["id"]
    EPISODE_TITLE = selected["title"]
    SCENES = selected["scenes"]
    scene_durations = [scene_duration(scene) for scene in SCENES]
    scene_frames = [round(seconds * FPS) for seconds in scene_durations]
    total_seconds = sum(scene_durations)
    FINAL_VIDEO = OUTPUT / f"episodio-{EPISODE_ID:02d}.mp4"
    print(f"\nMENTE FLASH STUDIO — Episodio {EPISODE_ID}: {EPISODE_TITLE}\n")
    if shutil.which("ffmpeg") is None:
        print("ERROR: FFmpeg no está disponible en PATH.", file=sys.stderr)
        return 1
    OUTPUT.mkdir(exist_ok=True)
    props_file = OUTPUT / "episode-props.json"
    image_root = ROOT / "public" / "images" / f"episode-{EPISODE_ID:02d}"
    image_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    scene_images = []
    for scene_number in range(1, len(SCENES) + 1):
        scene_folder = image_root / f"scene-{scene_number:02d}"
        files = sorted(
            path for path in scene_folder.iterdir()
            if path.is_file() and path.suffix.lower() in image_extensions
        ) if scene_folder.exists() else []
        scene_images.append([
            path.relative_to(ROOT / "public").as_posix() for path in files
        ])
    props_file.write_text(
        json.dumps({"sceneDurations": scene_frames, "sceneImages": scene_images}),
        encoding="utf-8"
    )
    shot_count = sum(len(items) for items in scene_images)
    print(f"Imágenes encontradas: {shot_count} en {image_root}")
    if shot_count == 0:
        print("AVISO: No hay imágenes instaladas todavía. Se mostrará el fondo de reserva.")
    print(f"Duración calculada: {total_seconds:.1f} segundos. Renderizando la base visual...")
    run(["npx.cmd", "remotion", "render", "src/index.ts", "MenteFlashDemo", str(VIDEO.relative_to(ROOT)), f"--props={props_file.relative_to(ROOT).as_posix()}"])
    segment_files: list[Path] = []

    for index, paragraph in enumerate(SCENES, start=1):
        duration = scene_durations[index - 1]
        raw_wav = OUTPUT / f"narracion-escena-{index}-raw.wav"
        fixed_wav = OUTPUT / f"narracion-escena-{index}.wav"
        print(f"Generando narración de la escena {index}/4...")
        run([
            sys.executable, "-m", "piper_tts",
            "-m", MODEL,
            "-f", str(raw_wav),
            "--", paragraph,
        ])
        # Cada bloque ocupa el tiempo calculado para su escena.
        run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_wav),
            "-af", f"apad=pad_dur={duration},atrim=duration={duration}",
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

    print(f"\\nLISTO: {FINAL_VIDEO} ({total_seconds:.1f} segundos)")
    print("Subtítulos karaoke: cada palabra se resalta al pronunciarse, usando sus tiempos detectados.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as error:
        print(f"ERROR al ejecutar un programa externo: {error}", file=sys.stderr)
        raise SystemExit(error.returncode or 1)
