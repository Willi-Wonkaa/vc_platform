"""ОТКЛЮЧЕНО 2026-11-18 (не используется): ~8% кодов не читал сканер сайта (jsQR) —
вернулись к обычному QR (qr_attendance.personal_qr_png_for_token). Сохранено для доработки.

Отрисовка QR в айдентике Бегового сообщества (documentation/qr_concepts/qr_1_lines.png).

Тонкие скруглённые линии вместо квадратов: соседние тёмные модули сливаются по
горизонтали и вертикали, одиночные — точки; «глаза» со скруглением той же толщины; в
центре — окно HOLE×HOLE с монограммой «БС» (маска blog/assets/qr_monogram.png, вырезана
из эмблемы скриптом documentation/qr_concepts/make_qr.py). Только чёрный и белый.

Модули под окном теряются — это покрывает коррекция H (qr_attendance.qr_matrix).
Цвет в центре каждого модуля вне окна совпадает с матрицей — проверяет
test_qr_attendance.test_styled_qr_matches_matrix_outside_logo_window.
"""
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

BLACK, WHITE = (17, 17, 17), (255, 255, 255)
PX = 32          # px на модуль при отрисовке; итог уменьшается до SIZE (сглаживание)
QUIET = 4        # поля, модулей
HOLE = 9         # сторона окна под монограмму, модулей (нечётная)
T = .78          # толщина линии в долях модуля
SIZE = 720       # итоговая сторона PNG, px
STYLE_VERSION = '5-H'  # меняй при изменении картинки — сбросит кэш file_id в Telegram
MONOGRAM = Path(__file__).resolve().parent.parent / 'assets' / 'qr_monogram.png'


@lru_cache(maxsize=4)
def _monogram(side):
    mask = Image.open(MONOGRAM).convert('L')
    scale = side / max(mask.size)
    return mask.resize((max(1, int(mask.width * scale)), max(1, int(mask.height * scale))), Image.LANCZOS)


def render_png(matrix) -> bytes:
    """PNG по матрице QR (список строк из bool, без полей)."""
    n = len(matrix)
    size = (n + 2 * QUIET) * PX
    off = QUIET * PX
    lo, hi = (n - HOLE) // 2, (n + HOLE) // 2
    mask = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(mask)
    h = T * PX / 2

    def eye(r, c):
        return (r < 7 and c < 7) or (r < 7 and c >= n - 7) or (r >= n - 7 and c < 7)

    def on(r, c):
        if not (0 <= r < n and 0 <= c < n) or eye(r, c) or (lo <= r < hi and lo <= c < hi):
            return False
        return bool(matrix[r][c])

    for r in range(n):
        for c in range(n):
            if not on(r, c):
                continue
            x, y = off + (c + .5) * PX, off + (r + .5) * PX
            draw.ellipse([x - h, y - h, x + h, y + h], fill=255)
            if on(r, c + 1):
                draw.rectangle([x, y - h, x + PX, y + h], fill=255)
            if on(r + 1, c):
                draw.rectangle([x - h, y, x + h, y + PX], fill=255)
            if on(r, c + 1) and on(r + 1, c) and on(r + 1, c + 1):
                draw.rectangle([x, y, x + PX, y + PX], fill=255)

    g = (1 - T) / 2 * PX  # глаза той же «толщины», что и линии
    for er, ec in ((0, 0), (0, n - 7), (n - 7, 0)):
        x, y = off + ec * PX, off + er * PX
        draw.rounded_rectangle([x + g, y + g, x + 7 * PX - g, y + 7 * PX - g], radius=1.9 * PX, fill=255)
        draw.rounded_rectangle([x + PX + g, y + PX + g, x + 6 * PX - g, y + 6 * PX - g], radius=1.1 * PX, fill=0)
        draw.rounded_rectangle([x + 2 * PX, y + 2 * PX, x + 5 * PX, y + 5 * PX], radius=.85 * PX, fill=255)

    logo = _monogram(int((HOLE - 1.5) * PX))
    mask.paste(logo, ((size - logo.width) // 2, (size - logo.height) // 2))

    img = Image.new('RGB', (size, size), WHITE)
    img.paste(Image.new('RGB', (size, size), BLACK), (0, 0), mask)
    out = BytesIO()
    img.resize((SIZE, SIZE), Image.LANCZOS).save(out, format='PNG', optimize=True)
    return out.getvalue()
