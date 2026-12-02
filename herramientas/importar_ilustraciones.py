"""Copia las ilustraciones de Descargas al juego: 512px, WebP con transparencia.
Uso: python import_art.py <carpeta_descargas> <carpeta_juego>"""
import sys, json, unicodedata
from pathlib import Path
from PIL import Image

src, game = Path(sys.argv[1]), Path(sys.argv[2])

def key(s):  # sin acentos, minúsculas, para comparar nombres de archivo
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

MAP = {  # palabra clave en el nombre del archivo -> destino
    "aguila": "letras/a-aguila", "burrito": "letras/b-burro", "conejito": "letras/c-conejo", "delfin": "letras/d-delfin",
    "elefantito": "letras/e-elefante", "foca": "letras/f-foca", "gatito": "letras/g-gato", "hipopotamo": "letras/h-hipopotamo",
    "iguana": "letras/i-iguana", "jirafa": "letras/j-jirafa", "koala": "letras/k-koala", "leon": "letras/l-leon",
    "monito": "letras/m-mono", "nutria": "letras/n-nutria", "nandu": "letras/n2-nandu", "osito": "letras/o-oso",
    "patito": "letras/p-pato", "quiya": "letras/q-quiya", "coipo": "letras/q-quiya", "raton": "letras/r-raton",
    "sapo": "letras/s-sapo", "tucan": "letras/t-tucan", "unicornio": "letras/u-unicornio", "vaquita": "letras/v-vaca",
    "wallab": "letras/w-wallabi", "escarabajo": "letras/x-xilofago", "xilofago": "letras/x-xilofago", "yegua": "letras/y-yegua",
    "cebra": "letras/z-zebra", "zebra": "letras/z-zebra",
    "nutria caricaturesca": "letras/q-quiya",   # la de dientes grandes es el quiyá (coipo)
    "poni": "letras/y-yegua", "canguro": "letras/w-wallabi", "vaca holstein": "letras/v-vaca",
    "caballete": "menu/pizarra",
    "abejorro": "animales/abeja", "buho": "animales/buho", "caballo": "animales/caballo",
    "cachorro dorado": "animales/perro", "cachorro lobo": "animales/lobo", "cerdito": "animales/cerdito",
    "corderito": "animales/oveja", "chirpiando": "animales/pollito", "gallo": "animales/gallo",
    "serpiente": "animales/serpiente",
    "altavoz": "ui/bocina", "flecha": "ui/siguiente", "microfono": "ui/microfono", "reproduccion": "ui/jugar",
    "xilofono": "ui/piano", "lupa": "ui/buscar", "dedo": "ui/contar", "casita": "ui/inicio",
    "ojos curiosos": "ui/explorar", "paleta": "ui/paleta", "trofeo": "ui/trofeo",
    "numeros sonrientes": "menu/numeros", "bloques abc": "menu/letras", "burbuja de mensaje": "menu/idiomas",
    "estrella kawaii": "menu/figuras", "globos brillantes": "menu/colores", "vaca": "menu/animales",
    "balon": "contar/pelota", "coche": "contar/carro", "estrellita": "contar/estrella", "flor": "contar/flor",
    "fresa": "contar/fresa", "globo azul": "contar/globo", "manzana": "contar/manzana", "mariposa": "contar/mariposa",
    "mariquita": "contar/mariquita", "pez": "contar/pez", "platano": "contar/platano", "alas abiertas": "contar/pollito",
}

done = []
for f in sorted(src.rglob("*.png")):
    k = key(f.stem)
    # si varias palabras coinciden, gana la más larga (la más específica: "vaca holstein" antes que "vaca")
    found = sorted((w for w in MAP if w in k), key=len, reverse=True)
    if len(found) > 1 and len(found[0]) > len(found[1]): found = found[:1]
    hits = sorted({MAP[w] for w in found})
    if len(hits) != 1:
        print("SIN ASIGNAR / AMBIGUO:", f.name, hits); continue
    dest = game / "img" / (hits[0] + ".webp")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        done.append(hits[0]); continue
    im = Image.open(f).convert("RGBA")
    im = im.crop(im.getbbox())                      # quita el margen transparente
    side = max(im.size); sq = Image.new("RGBA", (side, side))
    sq.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
    sq = sq.resize((512, 512), Image.LANCZOS)
    sq.save(dest, "WEBP", quality=84, method=4)
    done.append(hits[0])
print(len(done), "importadas")

# lista de imágenes para que el modo sin internet las guarde todas
files = sorted("./" + p.relative_to(game).as_posix() for p in (game / "img").rglob("*.webp"))
(game / "assets.js").write_text("self.ASSETS = " + json.dumps(files, indent=1) + ";\n", encoding="utf-8")
print(len(files), "en assets.js")

# assets.js completo (imagenes + sonidos + voces)
import subprocess
subprocess.run([sys.executable, str(Path(__file__).parent / 'generar_voces.py'), '--solo-assets'])

