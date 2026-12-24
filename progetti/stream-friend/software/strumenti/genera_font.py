#!/usr/bin/env python3
"""Genera i font bitmap per lo sketch (formato Adafruit GFX) dai font Liberation
(metricamente equivalenti a Helvetica/Arial e Times, licenza SIL OFL).
Uso: python3 genera_font.py   (scrive font_*.h in ../stream_friend/)"""
import os
from PIL import Image, ImageDraw, ImageFont

DIR = "/usr/share/fonts/truetype/liberation/"
OUT = os.path.join(os.path.dirname(__file__), "..", "stream_friend")
# nome, file, pixel, primo, ultimo
FONTI = [
    ("FontParola56", "LiberationSans-Bold.ttf", 56, 0x20, 0x7E),
    ("FontParola50", "LiberationSans-Bold.ttf", 50, 0x20, 0x7E),
    ("FontParola44", "LiberationSans-Bold.ttf", 44, 0x20, 0x7E),
    ("FontParola40", "LiberationSans-Bold.ttf", 40, 0x20, 0x7E),
    ("FontParola34", "LiberationSans-Bold.ttf", 34, 0x20, 0x7E),
    ("FontFrase24", "LiberationSerif-Italic.ttf", 24, 0x20, 0xFF),
    ("FontFrase19", "LiberationSerif-Italic.ttf", 19, 0x20, 0xFF),
    ("FontPiccolo14", "LiberationSans-Bold.ttf", 14, 0x20, 0x7E),
]

def genera(nome, file, px, primo, ultimo):
    f = ImageFont.truetype(DIR + file, px)
    asc, desc = f.getmetrics()
    bitmap, glifi = bytearray(), []
    for cp in range(primo, ultimo + 1):
        ch = chr(cp)
        if 0x7F <= cp <= 0x9F:
            glifi.append((len(bitmap), 0, 0, 0, 0, 0)); continue
        adv = round(f.getlength(ch))
        l, t, r, b = f.getbbox(ch, anchor="ls")
        w, h = r - l, b - t
        off = len(bitmap)
        if w <= 0 or h <= 0 or ch == " ":
            glifi.append((off, 0, 0, adv, 0, 0)); continue
        img = Image.new("L", (w, h), 0)
        ImageDraw.Draw(img).text((-l, -t), ch, font=f, fill=255, anchor="ls")
        bits = [1 if p > 110 else 0 for p in img.tobytes()]
        for i in range(0, len(bits), 8):
            chunk = bits[i:i + 8] + [0] * (8 - len(bits[i:i + 8]))
            bitmap.append(int("".join(map(str, chunk)), 2))
        glifi.append((off, w, h, adv, l, t))
    y_adv = asc + desc
    s = [f"// Generato da strumenti/genera_font.py ({file}, {px}px). Non modificare a mano.",
         "#pragma once", "#include <Arduino_GFX_Library.h>",
         f"const uint8_t {nome}_Bitmaps[] PROGMEM = {{"]
    for i in range(0, len(bitmap), 16):
        s.append("  " + ", ".join(f"0x{x:02X}" for x in bitmap[i:i + 16]) + ",")
    s.append("};")
    s.append(f"const GFXglyph {nome}_Glyphs[] PROGMEM = {{")
    for g in glifi:
        s.append("  {%d, %d, %d, %d, %d, %d}," % g)
    s.append("};")
    s.append(f"const GFXfont {nome} PROGMEM = {{(uint8_t *){nome}_Bitmaps, (GFXglyph *){nome}_Glyphs, 0x{primo:02X}, 0x{ultimo:02X}, {y_adv}}};")
    open(os.path.join(OUT, f"{nome.lower()}.h"), "w").write("\n".join(s) + "\n")
    print(nome, len(bitmap), "byte")

for x in FONTI:
    genera(*x)
