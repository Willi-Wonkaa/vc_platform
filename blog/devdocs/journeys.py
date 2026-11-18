"""Пути пользователя (CJM): единая схема, валидация, перенос старых деревьев, сборка HTML.

Источник истины — ``documentation/journeys/<slug>.json``. Схема:

    {"title", "subtitle", "role", "channel": "web"|"bot",
     "nodes": [{"id", "title", "kind": root|stage|leaf|warn…, "emo": fuck|ok|wow,
                "anchor": {"url": "<url-name>"} | {"bot": "/команда или callback"},
                "code", "screen", "menu": [...], "why", "fix", "bot", "status",
                "note", "page": "pages/<url-name>.md", "screenshot", "reviewed": "YYYY-MM-DD"}],
     "edges": [{"from", "to", "action", "kind", "note"}]}

HTML для просмотра генерируется (``manage.py docs build``) и движком
``documentation/journeys/engine/cjm-tree.js`` рисуется как дерево.
"""
import json
from pathlib import Path

from django.urls import Resolver404, resolve

EMOTIONS = ("fuck", "ok", "wow")
ROLES = ("guest", "volunteer", "staff_volunteer", "team_leader", "manager", "tech_admin", "event")
# notify — оповещения, которые приходят пользователю (бот, письма), как отдельный путь.
CHANNELS = ("web", "bot", "notify")
CHANNEL_LABELS = {"web": "сайт", "bot": "Telegram-бот", "notify": "оповещения"}
_WORST = {"fuck": 0, "ok": 1, "wow": 2}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(data, path):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")


def validate(data, url_names, bot_names=None, notify_names=None):
    """Список ошибок дерева; пустой — дерево валидно. ``bot_names`` — триггеры бота (devdocs.bot)."""
    errs = []
    if data.get("role") not in ROLES:
        errs.append(f"неизвестная роль «{data.get('role')}» (допустимы {', '.join(ROLES)})")
    if data.get("channel") not in CHANNELS:
        errs.append(f"неизвестный канал «{data.get('channel')}» (web|bot)")
    ids = set()
    for n in data.get("nodes", []):
        nid = n.get("id")
        if not nid or not n.get("title"):
            errs.append(f"узел без id/title: {n}")
        if nid in ids:
            errs.append(f"дубль id узла «{nid}»")
        ids.add(nid)
        if n.get("emo") and n["emo"] not in EMOTIONS:
            errs.append(f"узел «{nid}»: эмоция «{n['emo']}» не из {EMOTIONS}")
        url = (n.get("anchor") or {}).get("url")
        if url and url not in url_names:
            errs.append(f"узел «{nid}»: URL «{url}» не существует в коде")
        bot = (n.get("anchor") or {}).get("bot")
        if bot and bot_names is not None and bot not in bot_names:
            errs.append(f"узел «{nid}»: в боте нет триггера «{bot}»")
        notify = (n.get("anchor") or {}).get("notify")
        if notify and notify_names is not None and notify not in notify_names:
            errs.append(f"узел «{nid}»: оповещения «{notify}» нет в каталоге (devdocs.notifications)")
    for e in data.get("edges", []):
        for end in ("from", "to"):
            if e.get(end) not in ids:
                errs.append(f"переход {e.get('from')}→{e.get('to')}: нет узла «{e.get(end)}»")
    return errs


def _anchor_for(code, channel):
    if not isinstance(code, str) or not code.strip():
        return None
    code = code.strip()
    if channel == "bot" and code.startswith("/"):
        return {"bot": code.split()[0]}
    if channel == "web" and code.startswith("/"):
        probe = code.split("?")[0]
        for a, b in (("<token>", "x"), ("<", ""), (">", "")):
            probe = probe.replace(a, b)
        for cand in (probe, code.split("?")[0].replace("<id>", "1").replace("<pk>", "1")):
            try:
                m = resolve(cand)
                if m.url_name:
                    return {"url": f"{m.namespace}:{m.url_name}" if m.namespace else m.url_name}
            except Resolver404:
                continue
    return None


def convert_legacy(old, role, channel):
    """Старые форматы (cjm/, cjm-bot/, cjm-volunteer/) → единая схема.

    В старых веб-деревьях эмоция стояла на переходе — переносим её на экран,
    куда он ведёт (худшую из входящих), why/feel → why, wow → fix.
    """
    nodes = []
    for n in old.get("nodes", []):
        m = {k: v for k, v in n.items() if k not in ("desc",)}
        if n.get("desc") and not n.get("screen"):
            m["screen"] = n["desc"]
        anchor = _anchor_for(n.get("code"), channel)
        if anchor:
            m["anchor"] = anchor
        nodes.append(m)
    by_id = {n["id"]: n for n in nodes}
    edges = []
    for e in old.get("edges", []):
        ne = {k: v for k, v in e.items() if k not in ("emotion", "label", "why", "feel", "wow")}
        if e.get("label") and not e.get("action"):
            ne["action"] = e["label"]
        tgt = by_id.get(e.get("to"))
        if tgt is not None:
            emo = e.get("emotion")
            if emo in _WORST and (tgt.get("emo") not in _WORST or _WORST[emo] < _WORST[tgt["emo"]]):
                tgt["emo"] = emo
            why = " ".join(x for x in (e.get("why"), e.get("feel")) if x)
            if why:
                tgt["why"] = f"{tgt['why']} {why}".strip() if tgt.get("why") else why
            if e.get("wow"):
                tgt["fix"] = f"{tgt['fix']} {e['wow']}".strip() if tgt.get("fix") else e["wow"]
        edges.append(ne)
    out = {"title": old.get("title", ""), "subtitle": old.get("subtitle", ""),
           "role": role, "channel": channel, "nodes": nodes, "edges": edges}
    return out


_PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="stylesheet" href="engine/cjm-tree.css">
</head>
<body>
  <!-- СГЕНЕРИРОВАНО `manage.py docs build` из {slug}.json — не редактировать -->
  <div class="cjm-app">
    <div class="cjm-topbar">
      <div><h1>{title}</h1><div class="sub"></div></div>
      <div class="cjm-legend">
        <span class="chip"><span class="emo">😤</span><b>fuck</b></span>
        <span class="chip"><span class="emo">🙂</span><b>ok</b></span>
        <span class="chip"><span class="emo">🤩</span><b>wow</b></span>
      </div>
      <nav class="cjm-nav"><a href="index.html">← Все деревья</a>{nav}</nav>
    </div>
    <div class="cjm-stage-wrap">
      <svg id="stage" xmlns="http://www.w3.org/2000/svg"></svg>
      <div class="cjm-hint">Двойной клик по узлу — экран, эмоция, как сделать wow и ссылка на описание страницы. Тяни — панорама · колесо — зум.</div>
      <div class="cjm-controls">
        <button id="zoom-in" title="Приблизить">+</button>
        <button id="zoom-out" title="Отдалить">−</button>
        <button id="zoom-fit" class="wide" title="Вписать в экран">Вписать</button>
      </div>
    </div>
  </div>
  <script src="data/{slug}.js"></script>
  <script src="engine/cjm-tree.js"></script>
</body>
</html>
"""

ROLE_LABELS = {"guest": "Гость", "volunteer": "Волонтёр", "staff_volunteer": "Волонтёр штаба",
               "team_leader": "Тимлид",
               "manager": "Менеджер", "tech_admin": "Техадмин", "event": "Мероприятие"}


def build(src_dir, out_dir=None, dry_run=False):
    """JSON → data/<slug>.js, <slug>.html, index.html (навигация) и overview.md (страница портала).

    Возвращает список изменённых файлов (при ``dry_run`` ничего не пишет).
    """
    from .markers import write_if_changed
    src_dir = Path(src_dir)
    out_dir = Path(out_dir or src_dir)
    changed = []
    trees = [(f.stem, load(f)) for f in sorted(src_dir.glob("*.json"))]
    pages_dir = src_dir.parent / "pages"
    for slug, data in trees:
        data = json.loads(json.dumps(data))
        for n in data.get("nodes", []):
            url = (n.get("anchor") or {}).get("url")
            if url and not n.get("page") and (pages_dir / f"{url.replace(':', '.')}.md").exists():
                n["page"] = f"pages/{url.replace(':', '.')}.md"
        write_if_changed(out_dir / "data" / f"{slug}.js",
                         "// СГЕНЕРИРОВАНО из ../" + slug + ".json — не редактировать\nwindow.CJM_DATA = "
                         + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", dry_run, changed)
        active = ' class="active"'  # не в f-строке: обратный слэш в выражении — SyntaxError в Python 3.10 (CI)
        nav = "".join(
            f'<a href="{s}.html"{active if s == slug else ""}>'
            f'{ROLE_LABELS.get(d.get("role"), d.get("role"))} · {CHANNEL_LABELS.get(d.get("channel"), "")}</a>'
            for s, d in trees)
        write_if_changed(out_dir / f"{slug}.html",
                         _PAGE.format(title=data.get("title", slug), slug=slug, nav=nav), dry_run, changed)
    md_rows, pains, unanchored = [], [], 0
    for slug, d in trees:
        nodes = d.get("nodes", [])
        emos = [n.get("emo") for n in nodes]
        role = ROLE_LABELS.get(d.get("role"), d.get("role"))
        channel = CHANNEL_LABELS.get(d.get("channel"), d.get("channel"))
        bound = sum(1 for n in nodes if n.get("anchor"))
        unanchored += len(nodes) - bound
        md_rows.append(f"| {role} | {channel} | [{d.get('title', slug)}]({slug}.html) | {len(nodes)} "
                       f"| {bound}/{len(nodes)} | {emos.count('fuck')} | {emos.count('wow')} |")
        for n in nodes:
            if n.get("emo") == "fuck":
                why = (n.get("why") or "—").replace("|", "\\|").replace("\n", " ")
                fix = (n.get("fix") or "—").replace("|", "\\|").replace("\n", " ")
                pains.append(f"| [{d.get('title', slug)}]({slug}.html) | {n.get('title')} | {why} | {fix} |")
    md = ["# Пути пользователей (CJM)", "",
          "<!-- СГЕНЕРИРОВАНО `manage.py docs sync` из journeys/*.json — не редактировать -->", "",
          "Деревья открываются интерактивно: двойной клик по узлу — экран, эмоция, как сделать wow "
          "и ссылка на описание страницы. Править — JSON-файл дерева (схема — в `blog/devdocs/journeys.py`, "
          "процесс — [docs-system.md](../docs-system.md)).", "",
          "| Роль | Канал | Дерево | Экранов | Привязано к коду | 😤 | 🤩 |", "|---|---|---|---|---|---|---|",
          *md_rows, "", f"Экранов без привязки к коду: **{unanchored}** — их актуальность не проверяется "
          "автоматически, привяжи `anchor`.", "",
          "## 😤 Где болит — все экраны с эмоцией fuck", "",
          "| Дерево | Экран | Почему | Как сделать wow |", "|---|---|---|---|", *pains, ""]
    write_if_changed(out_dir / "overview.md", "\n".join(md), dry_run, changed)
    links = "".join(
        f'<tr><td>{ROLE_LABELS.get(d.get("role"), d.get("role"))}</td>'
        f'<td>{CHANNEL_LABELS.get(d.get("channel"), "")}</td>'
        f'<td><a href="{s}.html">{d.get("title", s)}</a></td>'
        f'<td>{len(d.get("nodes", []))}</td>'
        f'<td>{sum(1 for n in d.get("nodes", []) if n.get("emo") == "fuck")}</td></tr>' for s, d in trees)
    write_if_changed(
        out_dir / "index.html",
        '<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Пути пользователей</title><link rel="stylesheet" href="engine/cjm-tree.css"></head>'
        '<body class="cjm-index"><!-- СГЕНЕРИРОВАНО `manage.py docs sync` — не редактировать -->'
        '<h1>Пути пользователей (CJM)</h1>'
        '<p>Сводка «где болит» и привязка к коду — <a href="overview.md">overview.md</a> '
        '(в портале — раздел «Пути пользователей»).</p>'
        '<table><thead><tr><th>Роль</th><th>Канал</th><th>Дерево</th><th>Экранов</th><th>😤</th></tr></thead>'
        '<tbody>' + links + '</tbody></table></body></html>\n', dry_run, changed)
    return changed
