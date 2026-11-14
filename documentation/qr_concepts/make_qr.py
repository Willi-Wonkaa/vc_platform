"""QR-коды в айдентике Бегового сообщества (по мотивам gd_concept.jpg):
тонкие скруглённые «линии» вместо квадратов, воздух между модулями, в центре —
чистое поле с монограммой «БС». Только чёрный и белый, без подписей.

Запуск: python make_qr.py [url]      (нужны qrcode и Pillow)
"""
import sys
from pathlib import Path

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw, ImageFilter, ImageOps

URL = sys.argv[1] if len(sys.argv) > 1 else "https://t.me/runc_vc_bot"
OUT = Path(__file__).parent
EMBLEM = OUT / "images (2).jpg"

BLACK, WHITE = (17, 17, 17), (255, 255, 255)
MIN_VERSION = 5      # 37×37: окно 9×9 под монограмму = 6% площади при коррекции 30%
PX = 64              # px на модуль при отрисовке; итог уменьшается вдвое (сглаживание)
QUIET = 4            # поля, модулей
HOLE = 9             # сторона окна под монограмму, модулей (нечётная)
T = .78              # толщина линии в долях модуля


def matrix():
    q = qrcode.QRCode(version=MIN_VERSION, error_correction=ERROR_CORRECT_H, border=0)
    q.add_data(URL)
    q.make(fit=True)
    return q.get_matrix()


def monogram(side):
    """Маска монограммы «БС» (255 = краска) без кругового текста эмблемы."""
    g = ImageOps.invert(Image.open(EMBLEM).convert("L")).point(lambda v: 255 if v > 128 else 0)
    w, h = g.size
    px = g.load()
    seen = [[False] * w for _ in range(h)]
    keep = Image.new("L", (w, h), 0)
    kp = keep.load()
    for y0 in range(h):
        for x0 in range(w):
            if not px[x0, y0] or seen[y0][x0]:
                continue
            comp, stack = [], [(x0, y0)]
            seen[y0][x0] = True
            while stack:
                x, y = stack.pop()
                comp.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny] and not seen[ny][nx]:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            if len(comp) > 1200:            # буквы по кругу мельче — отбрасываем
                for x, y in comp:
                    kp[x, y] = 255
    keep = keep.crop(keep.getbbox())
    w, h = keep.size
    s = side / max(w, h)
    big = keep.resize((int(w * s * 2), int(h * s * 2)), Image.BICUBIC)
    big = big.filter(ImageFilter.GaussianBlur(side / 150)).point(lambda v: 255 if v > 128 else 0)
    return big.resize((int(w * s), int(h * s)), Image.LANCZOS)


def render(links, dark):
    """links: 'both' — модули сливаются в линии по обеим осям, 'lanes' — только по горизонтали."""
    m = matrix()
    n = len(m)
    size = (n + 2 * QUIET) * PX
    off = QUIET * PX
    lo, hi = (n - HOLE) // 2, (n + HOLE) // 2
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    h = T * PX / 2

    def eye(r, c):
        return (r < 7 and c < 7) or (r < 7 and c >= n - 7) or (r >= n - 7 and c < 7)

    def on(r, c):
        if not (0 <= r < n and 0 <= c < n) or eye(r, c) or (lo <= r < hi and lo <= c < hi):
            return False
        return bool(m[r][c])

    def ctr(r, c):
        return off + (c + .5) * PX, off + (r + .5) * PX

    for r in range(n):
        for c in range(n):
            if not on(r, c):
                continue
            x, y = ctr(r, c)
            d.ellipse([x - h, y - h, x + h, y + h], fill=255)
            if on(r, c + 1):
                d.rectangle([x, y - h, x + PX, y + h], fill=255)
            if links == "both":
                if on(r + 1, c):
                    d.rectangle([x - h, y, x + h, y + PX], fill=255)
                if on(r, c + 1) and on(r + 1, c) and on(r + 1, c + 1):
                    d.rectangle([x, y, x + PX, y + PX], fill=255)

    g = (1 - T) / 2 * PX                     # глаза той же «толщины», что и линии
    for er, ec in ((0, 0), (0, n - 7), (n - 7, 0)):
        x, y = off + ec * PX, off + er * PX
        d.rounded_rectangle([x + g, y + g, x + 7 * PX - g, y + 7 * PX - g], radius=1.9 * PX, fill=255)
        d.rounded_rectangle([x + PX + g, y + PX + g, x + 6 * PX - g, y + 6 * PX - g], radius=1.1 * PX, fill=0)
        d.rounded_rectangle([x + 2 * PX, y + 2 * PX, x + 5 * PX, y + 5 * PX], radius=.85 * PX, fill=255)

    logo = monogram(int((HOLE - 1.5) * PX))
    mask.paste(logo, ((size - logo.width) // 2, (size - logo.height) // 2))

    fg, bg = (WHITE, BLACK) if dark else (BLACK, WHITE)
    img = Image.new("RGB", (size, size), bg)
    img.paste(Image.new("RGB", (size, size), fg), (0, 0), mask)
    return img.resize((size // 2, size // 2), Image.LANCZOS)


VARIANTS = (("qr_1_lines", "both", False), ("qr_2_lanes", "lanes", False), ("qr_3_night", "both", True))

if __name__ == "__main__":
    for name, links, dark in VARIANTS:
        render(links, dark).save(OUT / f"{name}.png")
        print("ok", name)
