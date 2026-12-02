"""Graba todas las frases del juego con voces neuronales de Microsoft (edge-tts).

Uso (desde la carpeta mini-universo):
    python herramientas/generar_voces.py

- Lee herramientas/frases.json  -> [["es", "¡Muy bien!"], ["en", "red"], ...]
  (sale de allPhrases() en index.html)
- Crea voz/<idioma>/<huella>.mp3. La huella es la misma que calcula fnv() en index.html.
- Salta los audios que ya existen; borra los que ya no se usan.
- Al final actualiza assets.js para que todo funcione sin internet.
Requiere: python -m pip install edge-tts
"""
import asyncio, json, struct, sys
from pathlib import Path
import edge_tts

GAME = Path(__file__).resolve().parent.parent
VOICES = {  # idioma -> (voz, velocidad, tono)
    "es": ("es-US-PalomaNeural", "+4%", "+16Hz"),   # Paloma B
    "en": ("en-US-AvaNeural", "-8%", "+4Hz"),
    "fr": ("fr-FR-DeniseNeural", "-8%", "+4Hz"),
}

def fnv(text):  # igual que fnv() en index.html (sobre unidades UTF-16)
    h = 2166136261
    data = text.strip().encode("utf-16-le")
    for (cu,) in struct.iter_unpack("<H", data):
        h = ((h ^ cu) * 16777619) & 0xFFFFFFFF
    return f"{h:08x}"

async def one(sem, lang, text, dest):
    voice, rate, pitch = VOICES[lang]
    async with sem:
        for attempt in range(3):
            try:
                await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(dest))
                return
            except Exception as e:
                if attempt == 2: print("ERROR", lang, text, e, flush=True)
                await asyncio.sleep(2)

async def main():
    phrases = json.loads((GAME / "herramientas" / "frases.json").read_text(encoding="utf-8"))
    wanted, jobs, sem = set(), [], asyncio.Semaphore(6)
    for lang, text in phrases:
        dest = GAME / "voz" / lang / f"{fnv(text)}.mp3"
        dest.parent.mkdir(parents=True, exist_ok=True)
        wanted.add(dest)
        if not (dest.exists() and dest.stat().st_size > 0):
            jobs.append(one(sem, lang, text, dest))
    print(f"{len(phrases)} frases, {len(jobs)} por grabar", flush=True)
    await asyncio.gather(*jobs)
    for old in (GAME / "voz").rglob("*.mp3"):
        if old not in wanted: old.unlink()
    update_assets()

def update_assets():
    files = sorted("./" + p.relative_to(GAME).as_posix() for p in
                   [*(GAME / "img").rglob("*.webp"), *(GAME / "sounds").glob("*.mp3"), *(GAME / "voz").rglob("*.mp3")])
    (GAME / "assets.js").write_text("self.ASSETS = " + json.dumps(files, indent=1) + ";\n", encoding="utf-8")
    print(len(files), "archivos en assets.js", flush=True)

if __name__ == "__main__":
    if "--solo-assets" in sys.argv: update_assets()
    else: asyncio.run(main())
