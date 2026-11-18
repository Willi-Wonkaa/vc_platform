"""Поверхность поведения: то, что видит и может сделать пользователь.

Извлекается из живого кода без LLM: URL-маршруты (имя → путь → вьюха),
команды бота. Используется валидаторами CJM и паспортами страниц.
"""
from django.urls import URLPattern, URLResolver, get_resolver


def iter_urls():
    """[(name, route, 'module.qualname')] для всех именованных маршрутов."""
    out = []

    def walk(patterns, prefix, ns):
        for p in patterns:
            if isinstance(p, URLResolver):
                sub = f"{ns}{p.namespace}:" if p.namespace else ns
                walk(p.url_patterns, prefix + str(p.pattern), sub)
            elif isinstance(p, URLPattern) and p.name:
                cb = getattr(p.callback, "view_class", p.callback)
                out.append((ns + p.name, "/" + prefix + str(p.pattern),
                            f"{cb.__module__}.{cb.__qualname__}"))
    walk(get_resolver().url_patterns, "", "")
    return out


def url_names():
    return {name for name, _, _ in iter_urls()}
