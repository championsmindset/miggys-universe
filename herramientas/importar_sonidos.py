"""Copia los sonidos de animales al juego y regenera assets.js (imágenes + sonidos).
Uso: python import_sounds.py <carpeta_sonidos> <carpeta_juego>"""
import sys, json, shutil, unicodedata
from pathlib import Path

src, game = Path(sys.argv[1]), Path(sys.argv[2])
dest = game / "sounds"; dest.mkdir(exist_ok=True)

def slug(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip().replace(" ", "-")

n = 0
for f in sorted(src.rglob("*.mp3")):
    shutil.copy2(f, dest / (slug(f.stem) + ".mp3")); n += 1
print(n, "sonidos copiados")

files = sorted("./" + p.relative_to(game).as_posix()
               for p in list((game / "img").rglob("*.webp")) + list(dest.glob("*.mp3")))
(game / "assets.js").write_text("self.ASSETS = " + json.dumps(files, indent=1) + ";\n", encoding="utf-8")
print(len(files), "archivos en assets.js")

# assets.js completo (imagenes + sonidos + voces)
import subprocess
subprocess.run([sys.executable, str(Path(__file__).parent / 'generar_voces.py'), '--solo-assets'])

