"""Crea los íconos de la app (PNG) con el logo completo sobre fondo azul.
Uso: python herramientas/crear_iconos.py <logo.png|webp con transparencia>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

GAME = Path(__file__).resolve().parent.parent
logo = Image.open(sys.argv[1]).convert("RGBA")
logo = logo.crop(logo.getbbox())

def background(size):
    # mismo azul de la portada: claro en el centro, más oscuro en los bordes
    bg = Image.new("RGBA", (size, size), (11, 95, 214, 255))
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([size * .05, size * .0, size * .95, size * .9], fill=(92, 200, 255, 255))
    return Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(size * .18)))

def icon(size, fill):
    """fill = qué fracción del ícono ocupa el logo (lo más ancho)."""
    img = background(size)
    scale = fill * size / max(logo.size)
    l = logo.resize((round(logo.width * scale), round(logo.height * scale)), Image.LANCZOS)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow.alpha_composite(Image.new("RGBA", l.size, (0, 20, 70, 110)).copy(), (0, 0))
    x, y = (size - l.width) // 2, (size - l.height) // 2
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.paste((0, 25, 80, 90), (x, y + size // 60), l)
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(size / 80)))
    img.alpha_composite(l, (x, y))
    return img.convert("RGB")

out = GAME / "icons"
icon(192, .90).save(out / "icon-192.png", optimize=True)
icon(512, .90).save(out / "icon-512.png", optimize=True)
icon(512, .72).save(out / "icon-maskable-512.png", optimize=True)   # Android recorta en círculo: margen extra
icon(180, .88).save(out / "apple-touch-icon.png", optimize=True)    # iPhone / iPad
print("ok")
