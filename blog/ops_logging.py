"""Лог-обработчик → технический бот: ERROR из vc.* и django.request становится событием
«ошибка» (blog/services/ops_events.py). Модуль грузится вместе с настройками логирования,
поэтому всё тяжёлое импортируется лениво, внутри emit."""
import logging
import time


class OpsAlertHandler(logging.Handler):
    """Одинаковые ошибки — не чаще раза в 5 минут (иначе шторм сообщений)."""
    _last = {}

    def emit(self, record):
        if record.name.startswith('vc.web.ops') or record.name.startswith('vc.db'):
            return
        try:
            key = (record.name, record.getMessage()[:200])
            now = time.monotonic()
            if now - self._last.get(key, -1e9) < 300:
                return
            self._last[key] = now
            from blog.services import ops_events
            payload = {'type': 'log', 'logger': record.name, 'level': record.levelname}
            request = getattr(record, 'request', None)
            if request is not None and hasattr(request, 'META'):
                payload.update(ops_events.request_info(request))
            text = self.format(record)
            ops_events.emit('error', f'🔥 {record.levelname} [{record.name}]\n{text[-3000:]}', payload)
        except Exception:
            pass
