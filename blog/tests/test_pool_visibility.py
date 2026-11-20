"""Пул заявок: подача из бота доходит до БД (без SynchronousOnlyOperation), подача с сайта
по правилу одного способа связи, заявки видны на странице мероприятия и на странице «Заявки»."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from asgiref.sync import async_to_sync
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.storage.memory import MemoryStorage
from django.urls import reverse

from blog.models import ApplicationPoolDay, ApplicationPoolRequest
from blog.services import application_pool as pool
from tg_bot.handlers import volunteer as h
from . import factories as f
from .test_application_pool import PoolBase


class BotPoolSubmitTests(PoolBase):
    def finish(self, days):
        state = FSMContext(MemoryStorage(), StorageKey(bot_id=1, chat_id=1, user_id=1))
        async_to_sync(state.update_data)(pool_group_id=self.group.pk, pool_days=[d.isoformat() for d in days])
        message = MagicMock()
        message.answer = AsyncMock()
        tg_user = SimpleNamespace(id=int(self.volunteer.telegram_id), username=self.volunteer.telegram_username)
        async_to_sync(h._finish_pool_request)(message, state, tg_user, '')
        return message

    def test_finish_in_async_handler_saves_request_and_answers(self):
        """REQ-BOT-006: «Пропустить» комментарий в боте — заявка сохраняется в БД, бот отвечает
        названием мероприятия (раньше падало SynchronousOnlyOperation на request.event_group)."""
        message = self.finish([self.a1.day, self.a2.day])
        request = ApplicationPoolRequest.objects.get(user=self.volunteer, event_group=self.group, status='active')
        self.assertEqual(request.source, 'bot')
        self.assertEqual(pool.request_day_list(request), [self.a1.day, self.a2.day])
        self.assertIn('Скорость', message.answer.call_args.args[0])

    def test_resubmit_from_bot_updates_existing_request(self):
        """REQ-BOT-006: повторная подача из бота (заявка уже есть — читается из БД) не падает."""
        self.submit(days=[self.a1.day])
        message = self.finish([self.a2.day])
        request = pool.my_request(self.volunteer, self.group)
        self.assertEqual(pool.request_day_list(request), [self.a2.day])
        self.assertIn('Скорость', message.answer.call_args.args[0])


class WebPoolContactRuleTests(PoolBase):
    def test_email_only_volunteer_can_submit_to_pool(self):
        """REQ-APP-002: в пул, как и на позицию, достаточно одного способа связи (здесь — email)."""
        user = f.make_user(phone='', telegram_username='', telegram_id='web:42', email='a@example.ru')
        self.client.force_login(user)
        response = self.client.post(reverse('pool_request_create', args=[self.group.pk]),
                                    {'days': [self.a1.day.isoformat()], 'comment': ''},
                                    HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertIn('redirect', response.json())
        self.assertIsNotNone(pool.my_request(user, self.group))


class PoolVisibleOnPagesTests(PoolBase):
    def setUp(self):
        super().setUp()
        self.submit(comment='Могу с утра')

    def test_event_page_shows_pool_table_to_team_lead_and_manager(self):
        """REQ-APP-005: на странице мероприятия под желающими — таблица «Заявки» из пула."""
        for viewer in (self.manager, self.tl):
            self.client.force_login(viewer)
            page = self.client.get(reverse('event_group_detail', args=[self.group.pk])).content.decode()
            self.assertIn('id="group-pool-table"', page)
            self.assertIn(self.volunteer.last_name, page)
            self.assertIn('Могу с утра', page)

    def test_event_page_hides_pool_table_from_volunteer(self):
        """REQ-APP-005: волонтёр чужих заявок не видит."""
        other = f.make_user()
        self.client.force_login(other)
        page = self.client.get(reverse('event_group_detail', args=[self.group.pk])).content.decode()
        self.assertNotIn('id="group-pool-table"', page)

    def test_pending_applications_lists_pool_requests(self):
        """REQ-APP-005: на странице «Заявки» менеджер видит заявки на мероприятия из пула."""
        self.client.force_login(self.manager)
        page = self.client.get(reverse('pending_applications')).content.decode()
        self.assertIn('Скорость', page)
        self.assertIn(self.volunteer.last_name, page)

    def test_take_from_event_page_returns_to_event_page(self):
        """REQ-APP-005: «Забрать» из карточки на странице мероприятия возвращает туда же."""
        self.client.force_login(self.tl)
        back = reverse('event_group_detail', args=[self.group.pk])
        request = pool.my_request(self.volunteer, self.group)
        response = self.client.post(reverse('pool_take', args=[self.group.pk]),
                                    {'request': request.pk, 'next': back})
        self.assertRedirects(response, back, fetch_redirect_response=False)
        days = ApplicationPoolDay.objects.filter(request=request)
        self.assertTrue(days.exists() and all(d.taken_at for d in days))


class PoolTableLayoutTests(PoolBase):
    def test_position_select_is_bound_to_take_form(self):
        """REQ-APP-004: выбор позиции в своей ячейке отправляется с формой «Забрать» (атрибут form)."""
        self.submit()
        self.client.force_login(self.manager)  # у менеджера несколько позиций — будет select
        page = self.client.get(reverse('event_group_detail', args=[self.group.pk])).content.decode()
        self.assertIn('form="group-pool-table-take-0"', page)
        self.assertIn('id="group-pool-table-take-0"', page)
        self.assertNotIn('data-hideable-columns', page.split('id="group-pool-table"')[0][-300:])
