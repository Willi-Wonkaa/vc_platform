"""Foreground supervisor for the local web server and Telegram polling bot.

Ctrl+C stops all owned processes. --noreload prevents detached reloader workers.
"""
import os
import signal
import subprocess
import sys
import threading
import time

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


def _raise_interrupt(signum, frame):
    raise KeyboardInterrupt


def _stop_process(process):
    if process.poll() is not None:
        process.wait()
        return
    if os.name == 'nt':
        # A Windows venv's python.exe can launch a child Python. Stop that too.
        subprocess.run(
            ['taskkill', '/PID', str(process.pid), '/T', '/F'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
            check=False,
        )
    else:
        process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


class Command(BaseCommand):
    help = 'Веб и Telegram-бот в одном окне; Ctrl+C останавливает оба сервиса.'

    def add_arguments(self, parser):
        parser.add_argument('addrport', nargs='?', default='127.0.0.1:8000')
        mode = parser.add_mutually_exclusive_group()
        mode.add_argument('--no-web', action='store_true', help='Только Telegram-бот.')
        mode.add_argument('--web-only', action='store_true', help='Только сайт, токен не нужен.')
        parser.add_argument(
            '--gunicorn', action='store_true',
            help='Прод на Linux: сайт под gunicorn вместо runserver (на Windows недоступно).',
        )
        parser.add_argument('--workers', type=int, default=2, help='Число воркеров gunicorn.')

    def handle(self, *args, **options):
        if not options['web_only'] and not settings.TG_BOT_TOKEN:
            raise CommandError('TG_BOT_TOKEN не задан в .env. Для сайта используйте --web-only.')
        if options['gunicorn'] and os.name == 'nt':
            raise CommandError('--gunicorn работает только на Linux; на Windows сайт идёт через runserver.')
        manage = [sys.executable, str(settings.BASE_DIR / 'manage.py')]
        commands = []
        if not options['no_web']:
            if options['gunicorn']:
                commands.append(('gunicorn', [
                    sys.executable, '-m', 'gunicorn', 'myproject.wsgi:application',
                    '--bind', options['addrport'], '--workers', str(options['workers']),
                    '--timeout', '120',
                ]))
            else:
                commands.append(('runserver', [*manage, 'runserver', options['addrport'], '--noreload']))
        if not options['web_only']:
            commands.append(('run_bot', [*manage, 'run_bot']))
        processes = []
        previous_handlers = {}
        try:
            # Windows terminals also use Ctrl+Break; handle it with the same cleanup.
            if os.name == 'nt':
                import ctypes
                ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False)
                for sig in (signal.SIGINT, signal.SIGBREAK):
                    previous_handlers[sig] = signal.signal(sig, signal.default_int_handler)
            elif threading.current_thread() is threading.main_thread():
                # systemd останавливает сервис SIGTERM'ом — гасим детей так же, как по Ctrl+C.
                previous_handlers[signal.SIGTERM] = signal.signal(signal.SIGTERM, _raise_interrupt)
            for name, cmd in commands:
                self.stdout.write(self.style.SUCCESS(f'Запускаю {name}…'))
                process = subprocess.Popen(cmd, cwd=settings.BASE_DIR)
                processes.append((name, process))
            self.stdout.write('Остановка всей системы: Ctrl+C в этом окне.')
            while True:
                for name, process in processes:
                    exit_code = process.poll()
                    if exit_code is not None:
                        raise CommandError(f'{name} завершился (код {exit_code}). Сервисы остановлены.')
                time.sleep(0.25)
        except KeyboardInterrupt:
            self.stdout.write('Останавливаю систему…')
        finally:
            try:
                # Ignore repeated console interrupts while reaping child processes.
                for sig in previous_handlers:
                    signal.signal(sig, signal.SIG_IGN)
                for _, process in reversed(processes):
                    _stop_process(process)
                self.stdout.write('Система остановлена.')
            finally:
                for sig, handler in previous_handlers.items():
                    signal.signal(sig, handler)
