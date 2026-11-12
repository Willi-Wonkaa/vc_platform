"""Роутер БД: архив удалённых аккаунтов (AccountArchive) живёт в отдельной БД `archive`,
всё остальное — в `default` (blog/services/account_archive.py)."""

ARCHIVE_MODELS = {'accountarchive'}


class ArchiveRouter:
    def _is_archive(self, model):
        return model._meta.model_name in ARCHIVE_MODELS

    def db_for_read(self, model, **hints):
        return 'archive' if self._is_archive(model) else None

    def db_for_write(self, model, **hints):
        return 'archive' if self._is_archive(model) else None

    def allow_relation(self, obj1, obj2, **hints):
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if db == 'archive':
            # В архивную БД — только таблица архива; RunPython без модели — не туда.
            return app_label == 'blog' and model_name in ARCHIVE_MODELS
        return model_name not in ARCHIVE_MODELS
