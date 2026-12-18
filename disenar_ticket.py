#!/usr/bin/env python3
"""Dibuja el diseño del ticket impreso (COPA / REFRESCO O CERVEZA) y lo guarda como imagen
para la térmica (comandos ESC/POS GS v 0). Necesita Pillow (solo para regenerar el diseño;
el programa de tickets usa los .bin ya hechos y no necesita Pillow).
Uso: python3 disenar_ticket.py   ->  ticket_copa_top.bin, ticket_refresco_top.bin, ticket_pie.bin + vistas previas en preview/"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
W = 512
# "contorno": banda con borde grueso y letras negras (gasta menos calor, sale más nítida)
# "relleno": banda negra con letras blancas
BANDA = os.environ.get("BANDA", "contorno")
F = "/System/Library/Fonts/Supplemental/"
IMPACT = F + "Impact.ttf"
DIN = F + "DIN Alternate Bold.ttf"
FUT = (F + "Futura.ttc", 4)  # Condensed ExtraBold

def font(path, size):
    if isinstance(path, tuple): return ImageFont.truetype(path[0], size, index=path[1])
    return ImageFont.truetype(path, size)

def spaced(d, text, y, fnt, fill, track=0, cx=W // 2):
    """Texto centrado con espaciado entre letras."""
    ws = [d.textlength(c, font=fnt) for c in text]
    total = sum(ws) + track * (len(text) - 1)
    x = cx - total / 2
    for c, w in zip(text, ws):
        d.text((x, y), c, font=fnt, fill=fill); x += w + track
    return total

def diamond(d, cx, cy, r, fill=0):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill)

def martini(d, cx, cy, s, fill):
    """Copa de cóctel con aceituna. s = alto aprox."""
    k = s / 100
    top, bot = cy - 50 * k, cy + 50 * k
    d.polygon([(cx - 42 * k, top + 6 * k), (cx + 42 * k, top + 6 * k), (cx, cy + 12 * k)], fill=fill)
    d.rectangle([cx - 4 * k, cy + 10 * k, cx + 4 * k, bot - 6 * k], fill=fill)
    d.rounded_rectangle([cx - 26 * k, bot - 9 * k, cx + 26 * k, bot], radius=4 * k, fill=fill)
    # líquido (hueco) y palillo con aceituna
    bg = 255 if fill == 0 else 0
    d.polygon([(cx - 30 * k, top + 16 * k), (cx + 30 * k, top + 16 * k), (cx, cy - 2 * k)], fill=bg)
    d.line([(cx - 8 * k, top - 6 * k), (cx + 22 * k, top + 34 * k)], fill=bg if False else fill, width=max(2, int(3 * k)))
    d.ellipse([cx - 4 * k, cy - 20 * k, cx + 12 * k, cy - 4 * k], fill=fill)

def mug(d, cx, cy, s, fill):
    """Jarra de cerveza con espuma y asa."""
    k = s / 100
    bg = 255 if fill == 0 else 0
    x0, x1, y0, y1 = cx - 30 * k, cx + 22 * k, cy - 28 * k, cy + 46 * k
    d.rounded_rectangle([x0, y0, x1, y1], radius=6 * k, fill=fill)
    d.rounded_rectangle([x1 - 4 * k, cy - 14 * k, x1 + 24 * k, cy + 26 * k], radius=12 * k, outline=fill, width=max(3, int(7 * k)))
    for i in range(3):  # burbujas de espuma
        d.ellipse([x0 - 4 * k + i * 22 * k, y0 - 22 * k, x0 + 26 * k + i * 22 * k, y0 + 8 * k], fill=fill)
    for i in range(3):  # brillos del vaso
        xx = x0 + 10 * k + i * 15 * k
        d.rounded_rectangle([xx, cy - 8 * k, xx + 5 * k, cy + 34 * k], radius=2 * k, fill=bg)

def frame(d, h):
    d.rounded_rectangle([5, 5, W - 6, h - 6], radius=30, outline=0, width=6)
    d.rounded_rectangle([17, 17, W - 18, h - 18], radius=20, outline=0, width=2)
    for x in (30, W - 30):  # remates de las esquinas
        for y in (30, h - 30): diamond(d, x, y, 5)

def logo_img(width):
    src = Image.open(os.path.join(HERE, "assets", "logo-the-island-tarragona.png")).convert("RGBA")
    bgw = Image.new("RGBA", src.size, (255, 255, 255, 255)); bgw.alpha_composite(src)  # el PNG tiene transparencia
    im = ImageOps.autocontrast(bgw.convert("L"))
    ratio = width / im.width
    im = im.resize((width, int(im.height * ratio)), Image.LANCZOS)
    im = im.point(lambda p: 0 if p < 190 else 255)
    # TARRAGONA en el logo es de trazo fino hueco y se rompe al reducir: se reescribe en letra sólida
    y0 = int(im.height * 0.60); dd = ImageDraw.Draw(im)
    dd.rectangle([0, y0, im.width, im.height], fill=255)
    spaced(dd, "TARRAGONA", y0 - 1, font(FUT, round(33 * width / 340)), 0, track=max(3, round(5 * width / 340)), cx=im.width // 2)
    return im

def top(kind):
    """Ticket a ancho completo (512 puntos), contenido grande y poco alto para gastar poco papel."""
    big = kind == "copa"
    LOGO_W = 326
    logo_h = round(LOGO_W * 315 / 1000)
    y_cons = 22 + logo_h + 4                  # fila CONSUMICIONES
    banner_h = 108 if big else 140
    by0 = y_cons + 40
    y_c = by0 + banner_h + 4                  # "1 CONSUMICIÓN"
    H = y_c + 62 + 36
    im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
    frame(d, H)
    lg = logo_img(LOGO_W); im.paste(lg, ((W - lg.width) // 2, 22))
    fs = font(DIN, 31); t = spaced(d, "CONSUMICIONES", y_cons, fs, 0, track=7)
    for sgn in (-1, 1):
        x0 = W // 2 + sgn * (t / 2 + 14)
        d.line([(x0, y_cons + 17), (x0 + sgn * 42, y_cons + 17)], fill=0, width=3); diamond(d, x0 + sgn * 50, y_cons + 17, 5)
    # banda con borde grueso y letras negras
    bx0, bx1 = 28, W - 28
    d.rounded_rectangle([bx0, by0, bx1, by0 + banner_h], radius=22, outline=0, width=8)
    d.rounded_rectangle([bx0 + 13, by0 + 13, bx1 - 13, by0 + banner_h - 13], radius=14, outline=0, width=2)
    cy = by0 + banner_h // 2
    def centrado(txt, size, ycen):
        fnt = font(IMPACT, size); l, tt, r, bt = d.textbbox((0, 0), txt, font=fnt)
        d.text((W // 2 - (l + r) / 2, ycen - (tt + bt) / 2), txt, font=fnt, fill=0)
    if big:
        centrado("COPA", 98, cy)
        martini(d, bx0 + 62, cy, 70, 0); martini(d, bx1 - 62, cy, 70, 0)
    else:
        centrado("REFRESCO", 54, cy - 32); centrado("O CERVEZA", 54, cy + 32)
        mug(d, bx0 + 58, cy, 62, 0); mug(d, bx1 - 58, cy, 62, 0)
    spaced(d, "1 CONSUMICIÓN", y_c, font(FUT, 50), 0, track=3)
    return im

def pie():
    H = 150
    im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
    for x in range(10, W - 10, 18): d.line([(x, 8), (x + 9, 8)], fill=0, width=3)   # línea de corte
    d.rounded_rectangle([24, 22, W - 24, 92], radius=12, outline=0, width=4)
    sz = 40
    while sz > 18 and sum(d.textlength(c, font=font(FUT, sz)) for c in "VÁLIDO SOLO PARA ESTA NOCHE") + 3 * 26 > W - 70: sz -= 1
    spaced(d, "VÁLIDO SOLO PARA ESTA NOCHE", 24, font(FUT, sz), 0, track=3)
    spaced(d, "NO VÁLIDO OTRO DÍA", 62, font(DIN, 25), 0, track=3)
    spaced(d, "THE ISLAND TARRAGONA", 98, font(DIN, 22), 0, track=4)
    spaced(d, "¡DISFRUTA LA NOCHE!", 126, font(DIN, 18), 0, track=4)
    return im

ANCHO_FINAL = int(os.environ.get("ANCHO", "512"))  # puntos de ancho impresos (múltiplo de 8); 512 = tamaño grande

def reducir(im):
    """Reduce todo el diseño en proporción (mismo dibujo, menos papel)."""
    if ANCHO_FINAL >= W: return im
    h = round(im.height * ANCHO_FINAL / im.width)
    return im.resize((ANCHO_FINAL, h), Image.LANCZOS).point(lambda p: 0 if p < 140 else 255)

def to_escpos(im):
    """Imagen 1 bit -> GS v 0 en tiras de 128 filas (negro = 1)."""
    im = im.convert("1", dither=Image.NONE)
    if im.width % 8: raise ValueError("ancho no múltiplo de 8")
    bpr = im.width // 8; out = b""
    for y0 in range(0, im.height, 128):
        strip = im.crop((0, y0, im.width, min(y0 + 128, im.height)))
        data = bytes(255 - b for b in strip.tobytes())  # PIL: 1=blanco -> ESC/POS: 1=negro
        out += b"\x1d\x76\x30\x00" + bytes([bpr & 255, bpr >> 8, strip.height & 255, strip.height >> 8]) + data
    return out

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    for name, im in (("ticket_copa_top", reducir(top("copa"))), ("ticket_refresco_top", reducir(top("refresco"))), ("ticket_pie", reducir(pie()))):
        open(os.path.join(HERE, name + ".bin"), "wb").write(to_escpos(im))
        im.convert("1", dither=Image.NONE).save(os.path.join(HERE, "preview", name + ".png"))
        print(name, im.size)
