"""Удаление мероприятия менеджером — через архив на сутки.

Чтобы мероприятие нельзя было потерять случайно: «Удалить» (с подтверждением примером)
переносит его в архив — оно пропадает из списков, бота и рассылок; в «Настройки → Архив
мероприятий» его можно вернуть. Через 24 часа архив очищается окончательно."""
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from blog.models import EventGroup, Event, EventShift, Participation
from blog.services import event_archive
from . import factories as f
from .react_payloads import payload


class EventArchiveTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.group = EventGroup.objects.create(title='Осенний забег')
        self.position = f.make_event(title='Волонтёры финиша', event_group=self.group)
        self.shift = f.make_shift(self.position)
        self.volunteer = f.make_user()
        f.make_participation(self.volunteer, self.shift, hours=4)

    def archive(self):
        return event_archive.archive_event_group(self.manager, self.group)

    def test_archived_event_disappears_everywhere(self):
        self.archive()
        self.assertFalse(EventGroup.objects.filter(pk=self.group.pk).exists())
        self.assertFalse(Event.objects.filter(pk=self.position.pk).exists())
        self.client.force_login(self.manager)
        self.assertNotContains(self.client.get(reverse('event_list')), 'Осенний забег')
        self.assertEqual(self.client.get(reverse('event_group_detail', args=[self.group.pk])).status_code, 404)

    def test_nothing_is_deleted_while_in_archive(self):
        self.archive()
        self.assertTrue(EventGroup.all_objects.filter(pk=self.group.pk).exists())
        self.assertTrue(EventShift.objects.filter(pk=self.shift.pk).exists())
        self.assertTrue(Participation.objects.filter(event_day=self.shift).exists())

    def test_restore_brings_everything_back(self):
        self.archive()
        event_archive.restore_event_group(self.manager, EventGroup.all_objects.get(pk=self.group.pk))
        self.assertTrue(EventGroup.objects.filter(pk=self.group.pk).exists())
        self.assertTrue(Event.objects.filter(pk=self.position.pk).exists())

    def test_purge_deletes_only_after_a_day(self):
        self.archive()
        self.assertEqual(event_archive.purge_expired(now=timezone.now() + timedelta(hours=23)), 0)
        self.assertTrue(EventGroup.all_objects.filter(pk=self.group.pk).exists())
        self.assertEqual(event_archive.purge_expired(now=timezone.now() + timedelta(hours=25)), 1)
        self.assertFalse(EventGroup.all_objects.filter(pk=self.group.pk).exists())
        self.assertFalse(Event.all_objects.filter(pk=self.position.pk).exists())
        self.volunteer.refresh_from_db()
        self.assertEqual(self.volunteer.total_hours, 0)  # агрегаты пересчитаны

    def test_volunteer_cannot_archive(self):
        from django.core.exceptions import PermissionDenied
        with self.assertRaises(PermissionDenied):
            event_archive.archive_event_group(self.volunteer, self.group)


class EventArchiveViewsTests(TestCase):
    def setUp(self):
        self.manager = f.make_manager()
        self.group = EventGroup.objects.create(title='Ночной забег')
        self.client.force_login(self.manager)

    def delete_with_captcha(self):
        url = reverse('event_group_delete', args=[self.group.pk])
        self.client.get(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        answer = self.client.session[f'captcha_event_group_delete_{self.group.pk}']
        return self.client.post(url, {'captcha_answer': answer})

    def test_delete_button_on_event_page(self):
        page = self.client.get(reverse('event_group_detail', args=[self.group.pk]))
        self.assertContains(page, reverse('event_group_delete', args=[self.group.pk]))

    def test_wrong_captcha_keeps_event(self):
        url = reverse('event_group_delete', args=[self.group.pk])
        self.client.get(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        # Пример x+y из чисел −10…10: заведомо неверный ответ — правильный + 1
        # (константа вроде −1 иногда совпадала с правильным, тест падал случайно).
        wrong = self.client.session[f'captcha_event_group_delete_{self.group.pk}'] + 1
        self.client.post(url, {'captcha_answer': str(wrong)})
        self.assertTrue(EventGroup.objects.filter(pk=self.group.pk).exists())

    def test_delete_moves_to_archive_listed_in_settings(self):
        self.delete_with_captcha()
        self.assertFalse(EventGroup.objects.filter(pk=self.group.pk).exists())
        self.assertContains(self.client.get(reverse('settings')), reverse('event_archive'))
        archive = self.client.get(reverse('event_archive'))
        row = payload(self, archive)['rows'][0]
        self.assertEqual(row['name'], 'Ночной забег')
        self.assertEqual(row['restoreUrl'], reverse('event_archive_restore', args=[self.group.pk]))

    def test_restore_from_archive_page(self):
        self.delete_with_captcha()
        self.client.post(reverse('event_archive_restore', args=[self.group.pk]))
        self.assertTrue(EventGroup.objects.filter(pk=self.group.pk).exists())

    def test_volunteer_has_no_archive_access(self):
        self.client.force_login(f.make_user())
        self.assertNotEqual(self.client.get(reverse('event_archive')).status_code, 200)
