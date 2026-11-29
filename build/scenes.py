"""
Illustrated Italian scenes (original SVG art, same cartoon style as build/pietro.py), used as backdrops on
carousel covers, Reel hooks/ctas and Stories (owner request 28 Nov 2026: more visual posts).

    im = scenes.render("cafe", width=1080, height=700)     # RGBA
    name = scenes.pick("Where is the station?")            # theme text -> scene name

Scenes: cafe, station, street, pharmacy, restaurant, christmas, newyear, cinema, piazza.
No photos or third-party images: every pixel is drawn here.
"""

import io
import math
import random
import re
import subprocess
from functools import lru_cache

from PIL import Image

W, H = 1080, 700
LN = 'stroke="#2A1A14" stroke-width="3" stroke-linejoin="round"'
TERRA, OCHRE, PINK, SAND, CREAMY = "#D9774B", "#E8B04B", "#E9A08B", "#E6CFA5", "#F3E2C0"
GREEN, ROOF, STONE, NAVY, BLUE, GOLD, RED = "#4E7A4C", "#B5532F", "#CDBFA6", "#0B214B", "#053581", "#E3A93B", "#C43E34"

KEYWORDS = [
    ("christmas", r"christmas|natale|panettone|pandoro|vigilia|holiday|santo stefano"),
    ("newyear", r"new year|capodanno|buon anno|countdown|midnight"),
    ("station", r"station|train|ticket|binario|platform|stazione|travel"),
    ("pharmacy", r"pharmacy|farmacia|doctor|medicine"),
    ("restaurant", r"restaurant|bill|conto|table|dinner|pizza|pasta|menu|waiter|booking"),
    ("cafe", r"caf|coffee|bar\b|barista|cornetto|cappuccino|espresso|breakfast"),
    ("cinema", r"cinema|tonight|plans|evening|weekend|movie"),
    ("street", r"direction|left|right|straight|where is|scusi|excuse|street|lost|map"),
]


def pick(text):
    t = (text or "").lower()
    for name, rx in KEYWORDS:
        if re.search(rx, t):
            return name
    return "piazza"


def sky(night=False):
    if night:
        stops = '<stop offset="0" stop-color="#0B214B"/><stop offset="1" stop-color="#28457E"/>'
    else:
        stops = '<stop offset="0" stop-color="#BFD9F2"/><stop offset="1" stop-color="#F4EBDA"/>'
    s = f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient></defs>'
    s += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    if night:
        rnd = random.Random(3)
        for _ in range(40):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, 330), rnd.uniform(1.2, 2.8)
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#FFF4D6" opacity="{rnd.uniform(.5, 1):.2f}"/>'
    else:
        for cx, cy, sc in ((180, 110, 1.0), (760, 70, 0.8), (980, 150, 0.6)):
            s += (f'<g transform="translate({cx},{cy}) scale({sc})" fill="#FFFFFF" opacity="0.85">'
                  '<ellipse cx="0" cy="0" rx="70" ry="26"/><ellipse cx="-40" cy="8" rx="44" ry="20"/>'
                  '<ellipse cx="44" cy="8" rx="50" ry="20"/></g>')
    return s


def window(x, y, w, h, shutters=True, lit=False):
    glass = "#FFE7A3" if lit else "#9EC3E6"
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{glass}" {LN}/>'
    s += f'<line x1="{x + w / 2}" y1="{y}" x2="{x + w / 2}" y2="{y + h}" stroke="#2A1A14" stroke-width="2"/>'
    if shutters:
        for sx in (x - w * 0.42, x + w):
            s += f'<rect x="{sx:.0f}" y="{y}" width="{w * 0.42:.0f}" height="{h}" fill="{GREEN}" {LN}/>'
            for k in range(1, 5):
                yy = y + h * k / 5
                s += f'<line x1="{sx:.0f}" y1="{yy:.0f}" x2="{sx + w * 0.42:.0f}" y2="{yy:.0f}" stroke="#2F5230" stroke-width="2"/>'
    s += f'<rect x="{x - 6}" y="{y + h}" width="{w + 12}" height="8" fill="{CREAMY}" {LN}/>'
    return s


def building(x, w, top, color, floors=3, night=False, seed=0):
    rnd = random.Random(seed)
    s = f'<rect x="{x}" y="{top}" width="{w}" height="{H - top}" fill="{color}" {LN}/>'
    s += f'<rect x="{x - 8}" y="{top - 14}" width="{w + 16}" height="18" fill="{ROOF}" {LN}/>'
    cols = max(1, int(w // 110))
    gap = w / cols
    fh = (H - 140 - top) / floors
    for f in range(floors):
        for c in range(cols):
            wx, wy = x + gap * c + gap / 2 - 18, top + 30 + f * fh
            s += window(wx, wy, 36, min(62, fh - 30), True, night and rnd.random() < 0.6)
    return s


def street_ground(color=STONE):
    s = f'<rect x="0" y="{H - 120}" width="{W}" height="120" fill="{color}" {LN}/>'
    for k in range(14):
        s += f'<line x1="{k * 80}" y1="{H - 120}" x2="{k * 80 - 30}" y2="{H}" stroke="#B9AA8F" stroke-width="2"/>'
    s += f'<line x1="0" y1="{H - 60}" x2="{W}" y2="{H - 60}" stroke="#B9AA8F" stroke-width="2"/>'
    return s


def awning(x, y, w, a="#FFFFFF", b=RED, n=8):
    s = ""
    sw = w / n
    for i in range(n):
        s += f'<rect x="{x + i * sw:.0f}" y="{y}" width="{sw:.0f}" height="56" fill="{a if i % 2 else b}"/>'
        s += f'<path d="M{x + i * sw:.0f},{y + 56} a{sw / 2:.0f},{sw / 3:.0f} 0 0 0 {sw:.0f},0 Z" fill="{a if i % 2 else b}" {LN}/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="56" fill="none" {LN}/>'
    return s


def cup(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})">'
            f'<ellipse cx="0" cy="40" rx="46" ry="10" fill="#FFFFFF" {LN}/>'
            f'<path d="M-30,0 L30,0 L24,38 L-24,38 Z" fill="#FFFFFF" {LN}/>'
            f'<path d="M30,8 C48,8 48,28 26,30" fill="none" {LN}/>'
            '<ellipse cx="0" cy="2" rx="28" ry="5" fill="#6B3E1E"/>'
            '<path d="M-8,-12 C-14,-24 -2,-30 -8,-42 M8,-12 C2,-24 14,-30 8,-42" stroke="#FFFFFF" '
            'stroke-width="4" fill="none" stroke-linecap="round" opacity="0.9"/></g>')


def cafe():
    s = f'<rect width="{W}" height="{H}" fill="#F6E7CC"/>'
    s += '<rect x="0" y="0" width="1080" height="250" fill="#EBD3AC"/>'
    for k in range(9):                                       # wall tiles
        s += f'<rect x="{k * 120}" y="250" width="120" height="120" fill="{"#F3F0E8" if k % 2 else "#DDE7F0"}" stroke="#C9C2B4" stroke-width="2"/>'
    s += f'<rect x="60" y="60" width="300" height="170" rx="10" fill="#8BB6DA" {LN}/>'  # window
    s += '<line x1="210" y1="60" x2="210" y2="230" stroke="#2A1A14" stroke-width="3"/>'
    s += awning(40, 40, 340, "#FFFFFF", GREEN, 8)
    s += f'<rect x="640" y="90" width="300" height="150" rx="12" fill="#2B3350" {LN}/>'  # menu board
    for i, w in enumerate((200, 160, 220, 140)):
        s += f'<rect x="670" y="{115 + i * 30}" width="{w}" height="10" rx="5" fill="#F3E2C0"/>'
    s += f'<rect x="450" y="160" width="150" height="190" rx="14" fill="#C9CED6" {LN}/>'   # espresso machine
    s += f'<rect x="465" y="175" width="120" height="50" rx="8" fill="#E9ECF1" {LN}/>'
    for gx in (495, 555):
        s += f'<rect x="{gx - 10}" y="235" width="20" height="40" fill="#2A1A14"/>'
    s += f'<rect x="0" y="370" width="{W}" height="70" fill="#7A4A2A" {LN}/>'               # counter top
    s += f'<rect x="0" y="440" width="{W}" height="{H - 440}" fill="#A0643C" {LN}/>'
    for k in range(6):
        s += f'<rect x="{30 + k * 180}" y="470" width="150" height="200" rx="10" fill="#B9774A" stroke="#7A4A2A" stroke-width="3"/>'
    s += cup(240, 318) + cup(820, 318, 0.9)
    s += (f'<g transform="translate(620,330)"><path d="M-60,30 C-50,-20 50,-20 60,30 Z" fill="#E9B26B" {LN}/>'
          '<path d="M-30,18 C-20,0 20,0 30,18" stroke="#B8793A" stroke-width="4" fill="none"/></g>')  # cornetto
    return s


def station():
    s = sky()
    s += f'<rect x="0" y="180" width="{W}" height="300" fill="#E8DCC6" {LN}/>'           # station hall
    for k in range(6):
        x = 40 + k * 180
        s += f'<path d="M{x},480 L{x},300 A70,70 0 0 1 {x + 140},300 L{x + 140},480 Z" fill="#CFE2F3" {LN}/>'
    s += f'<rect x="330" y="200" width="420" height="80" rx="10" fill="#1E2433" {LN}/>'       # departures board
    for i in range(3):
        s += f'<rect x="350" y="{214 + i * 20}" width="230" height="10" fill="#F2C14E"/>'
        s += f'<rect x="600" y="{214 + i * 20}" width="120" height="10" fill="#FFFFFF"/>'
    s += f'<circle cx="900" cy="240" r="42" fill="#FFFFFF" {LN}/><line x1="900" y1="240" x2="900" y2="212" stroke="#2A1A14" stroke-width="4"/><line x1="900" y1="240" x2="920" y2="248" stroke="#2A1A14" stroke-width="4"/>'
    s += f'<rect x="0" y="480" width="{W}" height="40" fill="#BDB4A4" {LN}/>'               # platform edge
    s += f'<rect x="0" y="500" width="{W}" height="12" fill="{GOLD}"/>'
    # train
    s += f'<rect x="120" y="380" width="940" height="160" rx="40" fill="#E8EDF2" {LN}/>'
    s += f'<rect x="120" y="470" width="940" height="22" fill="{RED}"/>'
    for k in range(7):
        s += f'<rect x="{180 + k * 125}" y="405" width="90" height="50" rx="10" fill="#7FA9D1" {LN}/>'
    s += f'<rect x="0" y="540" width="{W}" height="{H - 540}" fill="#8F8678" {LN}/>'
    for k in range(0, W, 60):
        s += f'<rect x="{k}" y="600" width="40" height="14" fill="#6B6358"/>'
    s += '<line x1="0" y1="590" x2="1080" y2="590" stroke="#4A453E" stroke-width="6"/><line x1="0" y1="640" x2="1080" y2="640" stroke="#4A453E" stroke-width="6"/>'
    return s


def street():
    s = sky()
    s += building(-20, 300, 160, OCHRE, 3, seed=1) + building(280, 260, 210, PINK, 3, seed=2)
    s += building(540, 280, 140, TERRA, 4, seed=3) + building(820, 280, 190, CREAMY, 3, seed=4)
    s += street_ground()
    s += f'<rect x="512" y="300" width="14" height="300" fill="#3D3D3D" {LN}/>'               # signpost
    for i, (txt_w, d, col) in enumerate(((180, 1, BLUE), (160, -1, "#2E7D4F"), (190, 1, RED))):
        y = 320 + i * 62
        x0 = 526 if d > 0 else 512 - txt_w
        tip = x0 + txt_w + 26 if d > 0 else x0 - 26
        s += (f'<path d="M{x0},{y} L{x0 + txt_w if d > 0 else x0 + txt_w},{y} L{tip if d > 0 else x0 + txt_w},{y} " fill="none"/>')
        pts = (f"{x0},{y} {x0 + txt_w},{y} {x0 + txt_w + 26},{y + 22} {x0 + txt_w},{y + 44} {x0},{y + 44}" if d > 0 else
               f"{x0 + txt_w},{y} {x0},{y} {x0 - 26},{y + 22} {x0},{y + 44} {x0 + txt_w},{y + 44}")
        s += f'<polygon points="{pts}" fill="{col}" {LN}/>'
        for k in range(3):
            s += f'<rect x="{x0 + 20 + k * 44}" y="{y + 17}" width="34" height="10" rx="5" fill="#FFFFFF" opacity="0.9"/>'
    return s


def pharmacy():
    s = sky()
    s += building(-20, 360, 150, CREAMY, 3, seed=5) + building(700, 400, 170, PINK, 3, seed=6)
    s += f'<rect x="340" y="200" width="360" height="400" fill="#F7F4EE" {LN}/>'
    s += f'<rect x="380" y="330" width="280" height="270" fill="#BFE0CF" {LN}/>'
    s += f'<rect x="490" y="400" width="60" height="200" fill="#8DBFA6" {LN}/>'
    s += f'<rect x="360" y="230" width="320" height="70" rx="10" fill="#2E8B57" {LN}/>'
    for k in range(5):
        s += f'<rect x="{390 + k * 52}" y="256" width="36" height="16" rx="8" fill="#FFFFFF"/>'
    s += f'<g transform="translate(760,250)"><rect x="-22" y="-62" width="44" height="124" fill="#2ECC71" {LN}/><rect x="-62" y="-22" width="124" height="44" fill="#2ECC71" {LN}/><rect x="-62" y="-20" width="124" height="40" fill="#2ECC71"/></g>'
    s += street_ground()
    return s


def restaurant():
    s = f'<rect width="{W}" height="{H}" fill="#F3E3C6"/>'
    s += f'<rect x="0" y="0" width="{W}" height="330" fill="#E7C9A0"/>'
    for x in (120, 540, 960):                                     # warm lamps
        s += f'<line x1="{x}" y1="0" x2="{x}" y2="80" stroke="#2A1A14" stroke-width="3"/><path d="M{x - 50},130 L{x + 50},130 L{x + 30},80 L{x - 30},80 Z" fill="{GOLD}" {LN}/><ellipse cx="{x}" cy="150" rx="70" ry="22" fill="#FFE7A3" opacity="0.6"/>'
    s += f'<rect x="680" y="170" width="260" height="140" rx="8" fill="#7FA9D1" {LN}/><path d="M680,240 L940,240 M810,170 L810,310" stroke="#2A1A14" stroke-width="3"/>'
    for k in range(4):                                            # wine shelf
        s += f'<rect x="{150 + k * 46}" y="210" width="26" height="80" rx="10" fill="{["#6E1E2E", "#2E5B2E", "#6E1E2E", "#8A6A2E"][k]}" {LN}/>'
    s += f'<rect x="120" y="290" width="240" height="14" fill="#7A4A2A" {LN}/>'
    s += f'<rect x="0" y="380" width="{W}" height="{H - 380}" fill="#FFFFFF" {LN}/>'           # checked tablecloth
    for i in range(0, W, 60):
        for j in range(380, H, 60):
            if (i // 60 + j // 60) % 2 == 0:
                s += f'<rect x="{i}" y="{j}" width="60" height="60" fill="#D9534F" opacity="0.85"/>'
    s += f'<ellipse cx="420" cy="500" rx="150" ry="52" fill="#FFFFFF" {LN}/><ellipse cx="420" cy="494" rx="96" ry="30" fill="#F2C56B"/>'
    for k in range(6):
        s += f'<path d="M{350 + k * 26},486 C{360 + k * 26},470 {372 + k * 26},500 {382 + k * 26},484" stroke="#E0A84A" stroke-width="5" fill="none"/>'
    s += f'<circle cx="440" cy="488" r="9" fill="{RED}"/><circle cx="400" cy="498" r="7" fill="{RED}"/><path d="M380,480 l10,-8 l8,9 z" fill="#3C8D4A"/>'
    s += f'<path d="M700,420 L760,420 L750,500 C745,520 715,520 710,500 Z" fill="#8E1F33" {LN}/><line x1="730" y1="515" x2="730" y2="580" stroke="#2A1A14" stroke-width="5"/><ellipse cx="730" cy="584" rx="34" ry="8" fill="#FFFFFF" {LN}/>'
    s += f'<rect x="880" y="400" width="34" height="140" rx="16" fill="#1F4D2B" {LN}/><rect x="888" y="370" width="18" height="36" fill="#1F4D2B" {LN}/>'
    return s


def christmas():
    s = f'<rect width="{W}" height="{H}" fill="#F4E6CF"/>'
    s += f'<rect x="80" y="70" width="360" height="300" rx="12" fill="#21345F" {LN}/>'         # window with snow
    rnd = random.Random(7)
    for _ in range(40):
        s += f'<circle cx="{rnd.uniform(90, 430):.0f}" cy="{rnd.uniform(80, 360):.0f}" r="{rnd.uniform(2, 5):.1f}" fill="#FFFFFF"/>'
    s += '<path d="M260,70 L260,370 M80,220 L440,220" stroke="#2A1A14" stroke-width="5"/>'
    for k in range(12):                                            # string lights
        x = 40 + k * 90
        s += f'<circle cx="{x}" cy="{40 + 18 * math.sin(k)}" r="10" fill="{[RED, GOLD, "#3C8D4A", "#7FA9D1"][k % 4]}" {LN}/>'
    s += '<path d="M0,40 C200,70 400,20 600,50 C800,80 950,30 1080,50" stroke="#2A1A14" stroke-width="2" fill="none"/>'
    for i, (w, y) in enumerate(((120, 120), (170, 220), (220, 330))):   # tree
        s += f'<polygon points="800,{y - 60} {800 - w},{y + 90} {800 + w},{y + 90}" fill="#2E7D4F" {LN}/>'
    s += f'<rect x="780" y="440" width="40" height="50" fill="#7A4A2A" {LN}/>'
    s += (f'<polygon points="800,30 812,62 846,62 818,82 828,114 800,94 772,114 782,82 754,62 788,62" fill="{GOLD}" {LN}/>')
    for x, y, c in ((760, 200, RED), (840, 260, GOLD), (730, 330, GOLD), (860, 370, RED), (800, 300, "#7FA9D1")):
        s += f'<circle cx="{x}" cy="{y}" r="14" fill="{c}" {LN}/>'
    s += f'<rect x="0" y="500" width="{W}" height="{H - 500}" fill="#A0643C" {LN}/>'
    for x, w, c in ((640, 110, RED), (900, 90, "#3C6FB4"), (980, 80, GOLD)):               # gifts
        s += f'<rect x="{x}" y="{500 - w * 0.8:.0f}" width="{w}" height="{w * 0.8:.0f}" fill="{c}" {LN}/><rect x="{x + w / 2 - 8:.0f}" y="{500 - w * 0.8:.0f}" width="16" height="{w * 0.8:.0f}" fill="#FFFFFF"/>'
    s += (f'<g transform="translate(260,560)"><path d="M-90,40 L90,40 L80,-30 L-80,-30 Z" fill="#F2C56B" {LN}/>'
          f'<path d="M-84,-30 C-70,-90 70,-90 84,-30 Z" fill="#B87333" {LN}/><rect x="-92" y="20" width="184" height="24" fill="#FFFFFF" {LN}/></g>')
    return s


def newyear():
    s = sky(night=True)
    rnd = random.Random(11)
    for cx, cy, r, c in ((260, 170, 110, GOLD), (620, 120, 90, "#FF7B7F"), (880, 200, 100, "#8FD3FF"), (450, 240, 70, "#B8F28B")):
        for k in range(16):
            a = k * math.pi / 8
            s += (f'<line x1="{cx + r * 0.25 * math.cos(a):.0f}" y1="{cy + r * 0.25 * math.sin(a):.0f}" '
                  f'x2="{cx + r * math.cos(a):.0f}" y2="{cy + r * math.sin(a):.0f}" stroke="{c}" stroke-width="5" stroke-linecap="round"/>')
            s += f'<circle cx="{cx + r * 1.08 * math.cos(a):.0f}" cy="{cy + r * 1.08 * math.sin(a):.0f}" r="4" fill="{c}"/>'
    s += building(-20, 300, 380, "#3A3F5C", 2, night=True, seed=8) + building(280, 260, 420, "#4A3F5C", 2, night=True, seed=9)
    s += building(540, 300, 360, "#3F4A6A", 2, night=True, seed=10) + building(840, 260, 410, "#4B3B55", 2, night=True, seed=12)
    s += f'<rect x="0" y="600" width="{W}" height="100" fill="#2C2A3A" {LN}/>'
    for x, tilt in ((460, -14), (620, 14)):                       # toast
        s += (f'<g transform="translate({x},560) rotate({tilt})"><path d="M-16,-110 L16,-110 L13,-30 C10,-14 -10,-14 -13,-30 Z" '
              f'fill="#FFE7A3" {LN}/><line x1="0" y1="-18" x2="0" y2="30" stroke="#F3F3F3" stroke-width="6"/>'
              f'<ellipse cx="0" cy="32" rx="24" ry="6" fill="#F3F3F3" {LN}/>'
              '<circle cx="-4" cy="-80" r="3" fill="#FFFFFF"/><circle cx="4" cy="-60" r="2.5" fill="#FFFFFF"/></g>')
    return s


def cinema():
    s = sky(night=True)
    s += building(-20, 300, 260, "#5B4B6E", 3, night=True, seed=13) + building(780, 320, 240, "#4E5B7A", 3, night=True, seed=14)
    s += f'<rect x="280" y="170" width="500" height="430" fill="#8E2633" {LN}/>'
    s += f'<rect x="320" y="220" width="420" height="110" rx="10" fill="#FFF4D6" {LN}/>'
    for k in range(18):
        s += f'<circle cx="{332 + k * 23.5:.0f}" cy="214" r="7" fill="{GOLD}"/><circle cx="{332 + k * 23.5:.0f}" cy="336" r="7" fill="{GOLD}"/>'
    for i, w in enumerate((300, 240)):
        s += f'<rect x="{530 - w / 2:.0f}" y="{248 + i * 40}" width="{w}" height="20" rx="10" fill="#2A1A14"/>'
    s += f'<rect x="380" y="400" width="300" height="200" fill="#3A1520" {LN}/>'
    s += f'<rect x="420" y="430" width="100" height="170" fill="#F2C56B" opacity="0.8" {LN}/><rect x="540" y="430" width="100" height="170" fill="#F2C56B" opacity="0.8" {LN}/>'
    s += f'<rect x="0" y="600" width="{W}" height="100" fill="#3A3448" {LN}/>'
    s += (f'<g transform="translate(900,560)"><path d="M-40,-60 L40,-60 L30,40 L-30,40 Z" fill="#FFFFFF" {LN}/>'
          f'<path d="M-36,-60 L-28,40 M-12,-60 L-8,40 M12,-60 L8,40 M36,-60 L28,40" stroke="{RED}" stroke-width="8"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="16" fill="#FFF0C2" {LN}/>' for x, y in ((-26, -70), (0, -82), (26, -70), (-10, -96), (14, -94)))
          + '</g>')
    return s


def piazza():
    s = sky()
    s += building(-20, 280, 170, OCHRE, 3, seed=15) + building(800, 300, 160, PINK, 3, seed=16)
    s += f'<rect x="260" y="230" width="540" height="350" fill="#E6CFA5" {LN}/>'          # arcade (Roman arches)
    for k in range(4):
        x = 290 + k * 128
        s += f'<path d="M{x},580 L{x},400 A50,50 0 0 1 {x + 100},400 L{x + 100},580 Z" fill="#C9A26B" {LN}/>'
    s += f'<rect x="250" y="210" width="560" height="28" fill="{ROOF}" {LN}/>'
    s += street_ground(STONE)
    s += (f'<g transform="translate(540,600)"><ellipse cx="0" cy="40" rx="170" ry="34" fill="#BFD9F2" {LN}/>'
          f'<rect x="-22" y="-60" width="44" height="100" fill="#E6E0D4" {LN}/><ellipse cx="0" cy="-60" rx="60" ry="16" fill="#E6E0D4" {LN}/>'
          '<path d="M-10,-70 C-30,-110 -60,-90 -80,-60 M10,-70 C30,-110 60,-90 80,-60" stroke="#7FB8E6" stroke-width="6" fill="none" stroke-linecap="round"/></g>')
    return s


SCENES = {"cafe": cafe, "station": station, "street": street, "pharmacy": pharmacy, "restaurant": restaurant,
          "christmas": christmas, "newyear": newyear, "cinema": cinema, "piazza": piazza}


def svg(name):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{SCENES[name]()}</svg>'


@lru_cache(maxsize=64)
def backdrop(name, width, height, fade=160):
    """Scene scaled to width x height with its top edge fading to transparent, to sit under a slide's text."""
    im = render(name, width, height).copy()
    alpha = im.getchannel("A")
    for y in range(min(fade, height)):
        a = int(255 * (y / fade) ** 1.4)
        alpha.paste(a, (0, y, width, y + 1))
    im.putalpha(alpha)
    return im


@lru_cache(maxsize=64)
def render(name, width=1080, height=None):
    height = height or int(width * H / W)
    png = subprocess.run(["rsvg-convert", "-w", str(width), "-h", str(height), "-f", "png"],
                         input=svg(name).encode(), capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


if __name__ == "__main__":
    import sys
    names = list(SCENES)
    sheet = Image.new("RGB", (3 * 540, 3 * 350), "white")
    for k, n in enumerate(names):
        sheet.paste(render(n, 540, 350), ((k % 3) * 540, (k // 3) * 350))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/scenes.jpg", quality=90)


def flag_svg():
    """Waving Italian flag on a pole (original vector)."""
    def wave(x0, x1):
        return (f"M{x0},{40 + 10 * math.sin(x0 / 40)} "
                + " ".join(f"L{x},{40 + 10 * math.sin(x / 40)}" for x in range(x0, x1 + 1, 6))
                + " " + " ".join(f"L{x},{190 + 10 * math.sin(x / 40)}" for x in range(x1, x0 - 1, -6)) + " Z")
    stripes = "".join(f'<path d="{wave(a, b)}" fill="{c}"/>' for a, b, c in
                      ((24, 104, "#009246"), (104, 184, "#FFFFFF"), (184, 264, "#CE2B37")))
    edge = wave(24, 264)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 290 520">'
            f'<rect x="10" y="20" width="14" height="490" rx="7" fill="#8A6A3A" {LN}/>'
            f'<circle cx="17" cy="18" r="13" fill="{GOLD}" {LN}/>{stripes}'
            f'<path d="{edge}" fill="none" {LN}/></svg>')


@lru_cache(maxsize=8)
def flag(height):
    png = subprocess.run(["rsvg-convert", "-h", str(height), "-f", "png"], input=flag_svg().encode(),
                         capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")
