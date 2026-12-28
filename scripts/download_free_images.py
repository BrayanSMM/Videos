#!/usr/bin/env python3
"""Descarga planos gratuitos de Openverse para un episodio.

Cada archivo conserva autor, licencia y URL de origen en credits.json. Usa la API anónima gratuita de Openverse.
Revisa las licencias y el encaje visual antes de publicar el vídeo.
"""
import argparse
import json
import re
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "MenteFlashStudio/1.0 (educational video project)"}
ALLOWED = ("CC0", "Public domain", "CC BY", "CC BY-SA")

# Consultas descriptivas, no generativas. Se seleccionan según palabras de la escena.
RULES = [
    (("lluvia", "ventana", "madrugada", "noche"), ["rainy window at night", "dark apartment window rain", "night rain city window", "moody bedroom night"]),
    (("móvil", "telefono", "teléfono", "mensaje", "notificación"), ["smartphone glowing in dark room", "phone on bedside table at night", "close up smartphone in darkness", "person looking at phone at night"]),
    (("fotografía", "foto", "imagen", "cámara"), ["photograph in dark room", "camera view dark bedroom", "mysterious photograph close up", "dark room camera perspective"]),
    (("puerta", "cerradura", "pasillo", "mirilla"), ["dark apartment hallway door", "closed apartment door at night", "door peephole hallway", "shadow under door"]),
    (("silueta", "sombra", "detrás"), ["human silhouette dark hallway", "ominous shadow in room", "shadow behind frosted glass", "dark figure in doorway"]),
    (("espejo", "reflejo", "cristal"), ["mirror reflection dark bedroom", "person reflection mirror at night", "dark mirror interior", "reflection in window at night"]),
    (("escalera", "rellano", "edificio"), ["apartment building hallway night", "stairwell dim light", "apartment corridor night"]),
    (("cama", "dormitorio", "habitación"), ["dark bedroom at night", "bedroom window rain night", "empty bed dim room", "moody bedroom interior"]),
    (("calle", "exterior", "farola"), ["empty street at night rain", "wet city street night", "street lamp rain night"]),
]
FALLBACK = ["cinematic dark apartment interior", "rain at night city window", "moody empty hallway"]

def queries_for(scene):
    low = scene.lower()
    # Priorizar planos donde Daniel esté presente, no solo fotografías de objetos.
    chosen = [
        "young man dark hoodie in dim apartment at night",
        "young man looking at smartphone in dark bedroom",
        "man seen from behind in moody apartment interior",
    ]
    for words, queries in RULES:
        if any(w in low for w in words):
            chosen.extend(queries)
    return list(dict.fromkeys(chosen + FALLBACK))[:6]

def search_openverse(query, used):
    """Busca imágenes con licencias abiertas en Openverse (acceso anónimo gratuito)."""
    params = {
        "q": query,
        "page_size": 20,
        "license": "cc0,pdm,by,by-sa",
        "license_type": "commercial",
        "mature": "false",
    }
    req = Request("https://api.openverse.org/v1/images/?" + urlencode(params), headers=HEADERS)
    with urlopen(req, timeout=35) as response:
        data = json.load(response)
    candidates = []
    for item in data.get("results", []):
        title = item.get("title") or "Imagen sin título"
        if title in used:
            continue
        if (item.get("width") or 0) < 600 or (item.get("height") or 0) < 400:
            continue
        license_code = (item.get("license") or "").lower()
        if license_code not in ("cc0", "pdm", "by", "by-sa"):
            continue
        url = item.get("url") or item.get("thumbnail")
        if not url or not url.startswith("https://"):
            continue
        candidates.append({
            "title": title,
            "url": url,
            "source_url": item.get("foreign_landing_url") or item.get("detail_url"),
            "author": item.get("creator") or "Autor no indicado",
            "credit": item.get("attribution") or "",
            "license": f"{license_code.upper()} {item.get('license_version') or ''}".strip(),
            "license_url": item.get("license_url") or "",
            "width": item.get("width"),
            "height": item.get("height"),
        })
    return candidates

def main():
    parser = argparse.ArgumentParser(description="Descarga imágenes gratuitas de Openverse.")
    parser.add_argument("--episode", type=int, default=1, help="Número de episodio (1-12)")
    parser.add_argument("--limit", type=int, default=4, help="Máximo de imágenes por escena")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    catalog = json.loads((root / "series" / "episodes.json").read_text(encoding="utf-8"))
    episode = next((e for e in catalog["episodes"] if e["id"] == args.episode), None)
    if not episode:
        raise SystemExit(f"No existe el episodio {args.episode}.")
    used, credits = set(), []
    total = 0
    for scene_index, narration in enumerate(episode["scenes"], 1):
        folder = root / "public" / "images" / f"episode-{args.episode:02d}" / f"scene-{scene_index:02d}"
        folder.mkdir(parents=True, exist_ok=True)
        got = 0
        for query in queries_for(narration):
            try:
                results = search_openverse(query, used)
            except Exception as exc:
                print(f"Aviso al buscar en Openverse '{query}': {exc}")
                continue
            for item in results:
                if got >= args.limit:
                    break
                filename = f"shot-{got + 1:02d}"
                try:
                    req = Request(item["url"], headers=HEADERS)
                    with urlopen(req, timeout=45) as response:
                        content_type = response.headers.get("Content-Type", "").split(";")[0].lower()
                        payload = response.read()
                    if content_type not in ("image/jpeg", "image/png", "image/webp") or len(payload) < 20_000:
                        print(f"Saltada descarga que no es imagen válida: {item['title']} ({content_type})")
                        continue
                    valid = (
                        (content_type == "image/jpeg" and payload.startswith(bytes.fromhex("FFD8FF"))) or
                        (content_type == "image/png" and payload.startswith(bytes.fromhex("89504E470D0A1A0A"))) or
                        (content_type == "image/webp" and payload[:4] == b"RIFF" and payload[8:12] == b"WEBP")
                    )
                    if not valid:
                        print(f"Saltada descarga con formato inesperado: {item['title']}")
                        continue
                    ext = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}[content_type]
                    destination = folder / (filename + ext)
                    destination.write_bytes(payload)
                except Exception as exc:
                    print(f"No se pudo descargar {item['title']}: {exc}")
                    continue
                used.add(item["title"])
                item.update({"episode": args.episode, "scene": scene_index, "file": str(destination.relative_to(root)).replace("\\", "/")})
                credits.append(item)
                got += 1
                total += 1
                print(f"OK {item['file']} — {item['title']} [{item['license']}]")
            if got >= args.limit:
                break
            time.sleep(2.5)
        if got == 0:
            print(f"Sin imágenes válidas para escena {scene_index}; el render usará el fondo de reserva.")
    out = root / "public" / "images" / f"episode-{args.episode:02d}" / "credits.json"
    out.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\\nDescargas: {total}. Créditos y licencias: {out}")
    print("Revisa cada imagen y sus condiciones antes de publicar. No todas las fotos serán coherentes con el personaje.")

if __name__ == "__main__":
    main()
