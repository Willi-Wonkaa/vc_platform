from functools import lru_cache
import hashlib
from pathlib import Path

from django import template
from django.conf import settings
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.utils.safestring import mark_safe

register = template.Library()


@lru_cache(maxsize=128)
def _asset_revision(filename, mtime_ns, size):
    """Reuse a digest until file metadata changes, without reading it on every page."""
    return hashlib.sha256(Path(filename).read_bytes()).hexdigest()[:12]


@register.simple_tag
def versioned_static(name):
    """Keep debug asset URLs content-versioned too; production already uses a manifest."""
    url = static(name)
    if settings.DEBUG:
        filename = finders.find(name)
        if filename:
            try:
                stat = Path(filename).stat()
                revision = _asset_revision(filename, stat.st_mtime_ns, stat.st_size)
                return url + ('&' if '?' in url else '?') + 'v=' + revision
            except OSError:
                pass  # Keep the normal static URL if a file disappears during deployment.
    return url


@register.filter
def getattribute(obj, attr):
    return getattr(obj, attr, '')


_CHIP_PALETTE = ['c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7']


@register.filter
def chip_color(value):
    """Стабильный CSS-класс цвета чипа по значению.

    Повторяет алгоритм из base.html (chipColorClass), чтобы серверные и
    клиентские чипы совпадали по цвету. Ключ — id варианта (как в <option value>).
    """
    h = 0
    for ch in str(value):
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return 'cat-chip--' + _CHIP_PALETTE[h % len(_CHIP_PALETTE)]


_EVENT_STATUS_PILL = {
    'upcoming': 'success',
    'ongoing': 'info',
    'passed': 'warning',
    'finished': 'neutral',
}


@register.inclusion_tag('blog/partials/_event_status_pill.html')
def event_status_pill(event):
    """Статус-пилюля мероприятия по вычисляемому статусу (по датам дней), а не по
    хранимому event_status — см. Event.compute_status."""
    status = event.compute_status()
    return {
        'pill_class': _EVENT_STATUS_PILL.get(status, 'neutral'),
        'label': event.compute_status_display(),
    }


@register.filter
def has_open_shift(shifts):
    """True, если хотя бы одна смена в списке имеет открытый набор — recruit_status
    теперь хранится на смене (EventShift), а не на мероприятии целиком."""
    return any(s.recruit_status == 'open' for s in shifts)


_DOW_RU = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']


def _fmt_day(d):
    # dd.mm.yy (день недели) — год показываем двумя цифрами (11.09.26), чтобы было
    # видно год мероприятия, но компактно.
    return f'{d.day:02d}.{d.month:02d}.{d.year % 100:02d} ({_DOW_RU[d.weekday()]})'


@register.simple_tag
def event_date_range(first_day, last_day):
    """dd.mm.yy (день недели) — для одного дня; dd.mm.yy (день недели) - dd.mm.yy
    (день недели) для периода. Пусто, если у мероприятия нет ни одной смены."""
    if not first_day:
        return '—'
    if not last_day or first_day == last_day:
        return _fmt_day(first_day)
    return f'{_fmt_day(first_day)} - {_fmt_day(last_day)}'


@register.simple_tag
def star_rating(rating, scale=10):
    """Просто n штук ⭐ — round(rating) эмодзи-звёзд подряд, никаких пустых, половинок,
    градиентов и прочей CSS-магии."""
    try:
        rating = float(rating)
    except (TypeError, ValueError):
        rating = 0
    count = max(0, min(round(rating), scale))
    return '⭐' * count


@register.simple_tag
def experience_copy_json(experience, share_url):
    """JSON-конфиг для «Скопировать опыт» (initExperienceCopy в misc.js): total_count,
    ссылка на публичный опыт и список системных мероприятий (id/title/role) для выбора
    топ-3 и выделения ролей. Кладётся внутрь <script type="application/json"> — экранируем
    только `<` (закрытие тега), остальное json.dumps даёт валидным."""
    import json

    events = [
        {'id': item['event_id'], 'title': item['title'], 'role': item.get('role') or 'volunteer'}
        for item in experience['items']
        if item['kind'] == 'system'
    ]
    payload = {
        'total': experience['total_count'],
        'url': share_url,
        'events': events,
    }
    # </script> внутри значений сломал бы разметку — экранируем '<' в безопасную форму.
    raw = json.dumps(payload, ensure_ascii=False).replace('<', '\\u003c')
    return mark_safe(raw)


@register.inclusion_tag('blog/partials/_position_pool_datalist.html')
def position_pool_datalist():
    """<datalist id="position-pool"> — типовые позиции пула как подсказки названия."""
    from blog.services.position_pool import pool_choices
    return {'position_pool': pool_choices()}


@register.filter
def num(value):
    """Дробные числа на странице — до 2 знаков без хвостовых нулей (formatting.fmt_num)."""
    from blog.services.formatting import fmt_num
    return fmt_num(value)


@register.filter
def position_title(event):
    """«Мероприятие, функция, позиция» — position_pool.position_full_title."""
    from blog.services.position_pool import position_full_title
    return position_full_title(event)


@register.filter
def tg_link(value):
    """Ник Telegram → `<a href="https://t.me/ник">@ник</a>`; нет ника — «—» (REQ-UI-001)."""
    from django.utils.html import format_html
    from blog.services.formatting import DASH, tg_username
    name = tg_username(value)
    if not name:
        return DASH
    return format_html('<a href="https://t.me/{}" target="_blank" rel="noopener noreferrer" '
                       'class="tg-link">@{}</a>', name, name)


@register.filter
def tg_at(value):
    """Ник Telegram текстом: '@ник' или «—» (для PDF и мест, где ссылка не нужна)."""
    from blog.services.formatting import DASH, tg_handle
    return tg_handle(value) or DASH


PIE_COLORS = {  # (часть, остаток) — классическая спокойная палитра, одинаковая в светлой/тёмной теме
    'arrived': ('#4472C4', '#C9CED6'),
    'ate': ('#ED7D31', '#C9CED6'),
}


@register.simple_tag
def pie_chart(title, part_label, part, rest_label, whole, tone='arrived'):
    """REQ-EVT-006: круговая диаграмма «часть / остаток» — два сектора с белым разделителем,
    в секторе подпись и процент; заголовок и «n из m» под ней. Цвета — inline style, чтобы
    оформление (minecraft и т. п.) не перекрашивало SVG."""
    import math
    from django.utils.html import escape
    part, whole = int(part or 0), int(whole or 0)
    part = max(0, min(part, whole))
    fill_part, fill_rest = PIE_COLORS.get(tone, PIE_COLORS['arrived'])
    cx = cy = 100
    r = 92
    out = [f'<figure class="pie-chart" title="{escape(title)}: {part} из {whole}">',
           f'<figcaption class="pie-chart-title">{escape(title)}</figcaption>',
           '<svg viewBox="0 0 200 200" role="img" aria-label="' + escape(f'{title}: {part} из {whole}') + '">']
    if whole == 0:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:{fill_rest}"></circle>'
                   f'<text x="{cx}" y="{cy}" class="pie-label pie-label--dark" text-anchor="middle" dominant-baseline="central">нет данных</text>')
    else:
        slices = [(part_label, part, fill_part, 'light'), (rest_label, whole - part, fill_rest, 'dark')]
        full = [s for s in slices if s[1] == whole]
        if full:
            label, value, color, ink = full[0]
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:{color}"></circle>'
                       f'<text x="{cx}" y="{cy - 8}" class="pie-label pie-label--{ink}" text-anchor="middle">{escape(label)}</text>'
                       f'<text x="{cx}" y="{cy + 14}" class="pie-label pie-label--{ink} pie-label--pct" text-anchor="middle">100%</text>')
        else:
            angle = -math.pi / 2
            for label, value, color, ink in slices:
                if value <= 0:
                    continue
                sweep = 2 * math.pi * value / whole
                x1, y1 = cx + r * math.cos(angle), cy + r * math.sin(angle)
                x2, y2 = cx + r * math.cos(angle + sweep), cy + r * math.sin(angle + sweep)
                large = 1 if sweep > math.pi else 0
                out.append(f'<path d="M{cx},{cy} L{x1:.2f},{y1:.2f} A{r},{r} 0 {large} 1 {x2:.2f},{y2:.2f} Z" '
                           f'style="fill:{color};stroke:#fff;stroke-width:2"></path>')
                mid = angle + sweep / 2
                lx, ly = cx + r * 0.58 * math.cos(mid), cy + r * 0.58 * math.sin(mid)
                pct = round(value * 100 / whole)
                out.append(f'<text x="{lx:.1f}" y="{ly - 6:.1f}" class="pie-label pie-label--{ink}" text-anchor="middle">{escape(label)}</text>'
                           f'<text x="{lx:.1f}" y="{ly + 12:.1f}" class="pie-label pie-label--{ink} pie-label--pct" text-anchor="middle">{pct}%</text>')
                angle += sweep
    out.append('</svg>')
    out.append(f'<div class="pie-chart-sub mono">{part} из {whole}</div></figure>')
    return mark_safe(''.join(out))
