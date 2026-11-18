# D:/Git/get_qr — мой QR-код

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Триггер | `/get_qr` |
| Хендлер | `cmd_get_qr` (`tg_bot/handlers/common.py:27`) |
| Тексты | `templates_text/common/qr_caption.txt`<br>`templates_text/common/qr_need_start.txt`<br>`templates_text/common/qr_send_failed.txt` |
| Проверки доступа | — |
| Кнопки ведут в | — |
| Пути CJM | [Волонтёр — Telegram-бот @runc_vc_bot](../journeys/volunteer-bot.html) — «Личный QR-код» |

> Фото QR доступно сразу после первого появления telegram_id в БД.
<!-- generated:end -->

## Зачем

Получить личный QR для отметки на смене в штабе или у тимлида.

## Что видит пользователь

Фото QR с подписью «Твой личный QR-код. Покажи его в штабе — так отметиться на смене быстрее всего.» Без записи в базе — «Сначала нажми /start». Если фото не отправилось — ссылка на [QR на сайте](../pages/personal_qr.md).

## Бизнес-правила

- Срабатывает и на текст «QR код», «QR-код», «QR code», «📱 QR код».
- После первой загрузки запоминается `file_id` Telegram — повторная отправка без загрузки.
- Таймаут загрузки фото — 90 с.

## UX: известные проблемы и идеи

- Нет.
