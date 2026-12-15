"""
Íconos de la app a partir del mapache (arte/originales/icono-mapache.png, 149 px con 1 px de borde blanco).
Genera:
  public/iconos/   icono-192, icono-512 (esquinas redondeadas), maskable-512 (a sangre, mapache en zona segura),
                   apple-touch-icon (180, a sangre) y favicon (48)
  tienda/icono-512.png                       ícono de Google Play (cuadrado a sangre, Play pone la máscara)
  android/app/src/main/res/mipmap-*/         ic_launcher, ic_launcher_round, ic_launcher_foreground (adaptable)
  android/app/src/main/res/values/ic_launcher_background.xml   color de fondo del ícono adaptable
Uso: python3 scripts/generar_iconos.py
"""
import os
from PIL import Image, ImageDraw

RAIZ = os.path.join(os.path.dirname(__file__), '..')
FUENTE = os.path.join(RAIZ, 'arte', 'originales', 'icono-mapache.png')
PUB = os.path.join(RAIZ, 'public', 'iconos')
RES = os.path.join(RAIZ, 'android', 'app', 'src', 'main', 'res')
TIENDA = os.path.join(RAIZ, 'tienda')

_f = Image.open(FUENTE).convert('RGBA')
ARTE = _f.crop((1, 1, _f.width - 1, _f.height - 1))   # sin el borde blanco


def media_borde(img: Image.Image) -> tuple:
    """Color medio de la franja exterior del arte (para el fondo del ícono adaptable)."""
    w, h = img.size
    px = [img.getpixel((x, y)) for x in range(w) for y in (0, 1, h - 2, h - 1)] + \
         [img.getpixel((x, y)) for y in range(h) for x in (0, 1, w - 2, w - 1)]
    return tuple(int(sum(p[i] for p in px) / len(px)) for i in range(3)) + (255,)


FONDO = media_borde(ARTE)


def arte(lado: int) -> Image.Image:
    return ARTE.resize((lado, lado), Image.LANCZOS)


def redondeado(img: Image.Image, radio: float) -> Image.Image:
    lado = img.width
    m = Image.new('L', (lado * 4, lado * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, lado * 4 - 1, lado * 4 - 1], radius=int(lado * 4 * radio), fill=255)
    out = img.copy()
    out.putalpha(m.resize((lado, lado), Image.LANCZOS))
    return out


def circular(img: Image.Image) -> Image.Image:
    lado = img.width
    m = Image.new('L', (lado * 4, lado * 4), 0)
    ImageDraw.Draw(m).ellipse([0, 0, lado * 4 - 1, lado * 4 - 1], fill=255)
    out = img.copy()
    out.putalpha(m.resize((lado, lado), Image.LANCZOS))
    return out


def con_margen(lado: int, escala: float, fondo) -> Image.Image:
    """Lienzo del color de fondo con el arte centrado ocupando `escala` del lado."""
    img = Image.new('RGBA', (lado, lado), fondo)
    a = arte(int(lado * escala))
    img.alpha_composite(a, ((lado - a.width) // 2, (lado - a.height) // 2))
    return img


os.makedirs(PUB, exist_ok=True)
os.makedirs(TIENDA, exist_ok=True)

# PWA / web
redondeado(arte(512), 0.22).save(os.path.join(PUB, 'icono-512.png'))
redondeado(arte(192), 0.22).save(os.path.join(PUB, 'icono-192.png'))
arte(512).save(os.path.join(PUB, 'maskable-512.png'))   # a sangre: el mapache cabe en la zona segura circular
arte(180).save(os.path.join(PUB, 'apple-touch-icon.png'))
redondeado(arte(48), 0.22).save(os.path.join(PUB, 'favicon.png'))

# Google Play (512, cuadrado a sangre)
arte(512).save(os.path.join(TIENDA, 'icono-512.png'))

# Android: legado (48 dp) y adaptable (108 dp)
for carpeta, lado in [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)]:
    d = os.path.join(RES, f'mipmap-{carpeta}')
    redondeado(arte(lado), 0.18).save(os.path.join(d, 'ic_launcher.png'))
    circular(arte(lado)).save(os.path.join(d, 'ic_launcher_round.png'))
    fg = Image.new('RGBA', (lado * 9 // 4, lado * 9 // 4), (0, 0, 0, 0))   # 108 dp
    a = arte(int(fg.width * 0.70))
    fg.alpha_composite(a, ((fg.width - a.width) // 2, (fg.height - a.height) // 2))
    fg.save(os.path.join(d, 'ic_launcher_foreground.png'))

with open(os.path.join(RES, 'values', 'ic_launcher_background.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#%02X%02X%02X</color>\n</resources>\n' % FONDO[:3])
print('listo; fondo adaptable #%02X%02X%02X' % FONDO[:3])
