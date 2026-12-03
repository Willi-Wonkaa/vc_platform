"""Пул заявок на мероприятие: подача, таблица, «Забрать», «Вернуть в пул» и /events в боте."""
import json
import re

from django.test import TestCase
from django.urls import reverse

from blog.models import ApplicationPoolDay, ApplicationPoolRequest, EventGroup
from blog.services import application_pool as pool
from blog.services.formatting import fmt_day_short
from tg_bot import services, keyboards as kb
from tg_bot.handlers.volunteer import pool_event_text
from . import factories as f


class PoolBase(TestCase):
    def setUp(self):
        self.group = EventGroup.objects.create(title='Скорость')
        self.pos_a = f.make_event(title='Старт', event_group=self.group)
        self.pos_b = f.make_event(title='Финиш', event_group=self.group)
        self.a1 = f.make_shift(self.pos_a, days_from_now=3)
        self.a2 = f.make_shift(self.pos_a, days_from_now=4)
        self.b2 = f.make_shift(self.pos_b, days_from_now=4)
        self.closed = f.make_shift(self.pos_a, days_from_now=5, recruit_status='closed')
        self.volunteer = f.make_user()
        self.manager = f.make_manager()
        self.tl = f.make_team_leader()
        f.assign_team_leader(self.pos_a, self.tl)

    def submit(self, user=None, days=None, comment='', source='web'):
        return pool.submit_request(user or self.volunteer, self.group,
                                   days or [self.a1.day, self.a2.day], comment, source)


class PoolSubmitTests(PoolBase):
    def test_submit_creates_request_with_days(self):
        """REQ-APP-003: заявка на мероприятие с днями и комментарием."""
        request, error = self.submit(comment='Могу с утра', source='bot')
        self.assertIsNone(error)
        self.assertEqual(request.source, 'bot')
        self.assertEqual(request.comment, 'Могу с утра')
        self.assertEqual(pool.request_day_list(request), [self.a1.day, self.a2.day])

    def test_closed_day_cannot_be_chosen(self):
        """REQ-APP-003: только дни с открытым набором."""
        _, error = self.submit(days=[self.closed.day])
        self.assertEqual(error, 'bad_days')

    def test_resubmit_updates_days_and_keeps_single_active_request(self):
        """REQ-APP-003: повторная подача меняет дни, заявка одна."""
        self.submit()
        request, _ = self.submit(days=[self.a2.day], comment='новый')
        self.assertEqual(ApplicationPoolRequest.objects.filter(user=self.volunteer, status='active').count(), 1)
        self.assertEqual(pool.request_day_list(request), [self.a2.day])
        self.assertEqual(request.comment, 'новый')

    def test_cancel_request(self):
        """REQ-APP-003: отмена снимает незабранные дни."""
        request, _ = self.submit()
        self.assertTrue(pool.cancel_request(self.volunteer, request))
        request.refresh_from_db()
        self.assertEqual(request.status, 'cancelled')
        self.assertEqual(request.days.count(), 0)
        self.assertIsNone(pool.my_request(self.volunteer, self.group))

    def test_blacklisted_cannot_submit(self):
        """REQ-APP-003: чёрный список не подаёт."""
        bad = f.make_user(status='blacklisted')
        self.assertEqual(self.submit(bad)[1], 'blacklisted')

    def test_no_days_error(self):
        self.assertEqual(pool.submit_request(self.volunteer, self.group, [], '')[1], 'no_days')

    def test_web_modal_submit(self):
        """REQ-APP-003: подача с сайта через модалку."""
        self.client.force_login(self.volunteer)
        url = reverse('pool_request_create', args=[self.group.pk])
        ajax = {'HTTP_X_REQUESTED_WITH': 'XMLHttpRequest'}
        self.assertEqual(self.client.get(url, **ajax).status_code, 200)
        response = self.client.post(url, {'days': [self.a1.day.isoformat()], 'comment': 'привет'}, **ajax)
        self.assertEqual(response.status_code, 200)
        self.assertIn('redirect', response.json())
        request = pool.my_request(self.volunteer, self.group)
        self.assertEqual(pool.request_day_list(request), [self.a1.day])
        self.assertEqual(request.source, 'web')


class BotPoolTests(PoolBase):
    def test_events_days_only_with_open_recruitment(self):
        """REQ-BOT-006: в /events — только дни с открытым набором, без функций."""
        item = next(e for e in services.pool_events(self.volunteer.id) if e['group_id'] == self.group.pk)
        self.assertEqual(item['days'], [self.a1.day, self.a2.day])
        text = pool_event_text(item)
        self.assertIn('Скорость', text)
        self.assertIn(fmt_day_short(self.a1.day), text)
        self.assertNotIn('Старт', text)
        self.assertNotIn(fmt_day_short(self.closed.day), text)

    def test_day_buttons_toggle_marks(self):
        """REQ-BOT-006: кнопки по дням, отмеченные с галочкой, внизу «Подать заявку»."""
        markup = kb.pool_days_keyboard(self.group.pk, [self.a1.day, self.a2.day], {self.a1.day.isoformat()})
        texts = [b.text for row in markup.inline_keyboard for b in row]
        self.assertIn(f'✅ {fmt_day_short(self.a1.day)}', texts)
        self.assertIn(fmt_day_short(self.a2.day), texts)
        self.assertIn('✅ Подать заявку', texts)

    def test_submit_from_bot_and_show_existing_request(self):
        """REQ-BOT-006/REQ-APP-003: подача из бота; потом показываем дни и «Отменить»."""
        request, error = services.submit_pool_request(
            self.volunteer.id, self.group.pk, [self.a1.day.isoformat()], 'коммент')
        self.assertIsNone(error)
        item = services.pool_event(self.volunteer.id, self.group.pk)
        self.assertEqual(item['my_days'], [self.a1.day])
        markup = kb.pool_days_keyboard(self.group.pk, item['days'], {self.a1.day.isoformat()}, item['request_id'])
        self.assertIn('❌ Отменить заявку', [b.text for row in markup.inline_keyboard for b in row])
        self.assertTrue(services.cancel_pool_request(self.volunteer.id, request.id))
        self.assertIsNone(services.pool_event(self.volunteer.id, self.group.pk)['my_days'])

    def test_guest_cannot_submit(self):
        """REQ-BOT-006: гостя ведём на регистрацию."""
        guest = f.make_user(registration_status='guest', first_name='', last_name='', phone='')
        _, error = services.submit_pool_request(guest.id, self.group.pk, [self.a1.day.isoformat()], '')
        self.assertEqual(error, 'need_registration')


class PoolAccessTests(PoolBase):
    def url(self, **q):
        return reverse('event_group_pool', args=[self.group.pk])

    def test_visibility(self):
        """REQ-APP-004: менеджер, тимлид и временный тимлид этого меро видят; остальные - 403."""
        temp = f.make_user()
        f.assign_team_leader(self.pos_b, temp)
        other_group = EventGroup.objects.create(title='Другое')
        other_pos = f.make_event(title='Чужая', event_group=other_group)
        foreign_tl = f.make_team_leader()
        f.assign_team_leader(other_pos, foreign_tl)
        for user, code in ((self.manager, 200), (self.tl, 200), (temp, 200),
                           (self.volunteer, 403), (foreign_tl, 403)):
            self.client.force_login(user)
            self.assertEqual(self.client.get(self.url()).status_code, code, user)


class PoolTableTests(PoolBase):
    def setUp(self):
        super().setUp()
        self.submit(comment='все дни')
        self.second = f.make_user()
        self.submit(self.second, days=[self.a2.day])
        self.client.force_login(self.tl)

    def test_default_is_row_per_day(self):
        """REQ-APP-004: по умолчанию — строка на каждый день заявки (удобно забирать по дню)."""
        response = self.client.get(self.url())
        self.assertEqual(response.context['pool_view'], 'day')
        self.assertEqual(len(response.context['rows']), 3)
        self.assertContains(response, 'все дни')

    def test_react_pool_keeps_positions_and_return_actions_for_the_viewer(self):
        """ТЛ видит свои позиции, а вернуть может только свой день. Менеджер видит оба действия."""
        request = pool.my_request(self.volunteer, self.group)
        day = request.days.get(day=self.a2.day)
        pool.take_days(self.manager, self.group, self.pos_b, [day])

        for viewer, positions, can_return in (
            (self.tl, {self.pos_a.pk}, False), (self.manager, {self.pos_a.pk, self.pos_b.pk}, True),
        ):
            with self.subTest(user=viewer.pk):
                self.client.force_login(viewer)
                response = self.client.get(self.url())
                self.assertEqual(response.status_code, 200)
                match = re.search(
                    r'<script id="runc-react-pool-table" type="application/json">(.*?)</script>',
                    response.content.decode(), re.S,
                )
                self.assertIsNotNone(match)
                payload = json.loads(match[1])
                self.assertEqual({item['id'] for item in payload['positions']}, positions)
                self.assertEqual(payload['showChurn'], can_return)
                taken = next(item for item in payload['rows'] if item['id'] == day.pk)
                self.assertFalse(taken['canTake'])
                self.assertEqual(bool(taken['days'][0]['returnUrl']), can_return)
                if not can_return:
                    self.assertNotIn('churn', taken)

    def test_single_day_filter_keeps_rows_per_day(self):
        """REQ-APP-004: один выбранный день — по-прежнему строки по дням, только этот день."""
        response = self.client.get(self.url(), {'days': self.a1.day.isoformat()})
        self.assertEqual(response.context['pool_view'], 'day')
        self.assertEqual(len(response.context['rows']), 1)

    def test_range_of_days_groups_person_into_one_row(self):
        """REQ-APP-004: только при выборе нескольких дней (диапазона) человек — одной строкой
        со счётчиком совпавших дней; кто может больше выбранных дней — выше."""
        response = self.client.get(self.url(), {'days': [self.a1.day.isoformat(), self.a2.day.isoformat()]})
        self.assertEqual(response.context['pool_view'], 'request')
        rows = response.context['rows']
        self.assertEqual(len(rows), 2)
        self.assertEqual([r['match'] for r in rows], [2, 1])

    def url(self):
        return reverse('event_group_pool', args=[self.group.pk])


class PoolTakeTests(PoolBase):
    def setUp(self):
        super().setUp()
        self.request, _ = self.submit()
        self.client.force_login(self.tl)
        self.take_url = reverse('pool_take', args=[self.group.pk])

    def test_take_request_creates_approved_decisions_only_for_position_shifts(self):
        """REQ-APP-004: «Забрать» одобряет смены этой позиции в дни заявки (и только их)."""
        self.client.post(self.take_url, {'request': self.request.pk})
        app = self.pos_a.applications.get(user=self.volunteer)
        decisions = {d.shift_id: d.status for d in app.shift_decisions.all()}
        self.assertEqual(decisions, {self.a1.pk: 'approved', self.a2.pk: 'approved'})
        self.assertEqual(app.status, 'approved')
        self.assertFalse(self.pos_b.applications.exists())
        for day in self.request.days.all():
            self.assertEqual(day.taken_by_id, self.tl.pk)
            self.assertEqual(day.taken_event_id, self.pos_a.pk)
            self.assertEqual(day.application_id, app.pk)
        self.volunteer.refresh_from_db()
        self.assertTrue(self.a1.participations.filter(user=self.volunteer).exists())

    def test_cannot_take_twice(self):
        """REQ-APP-004: уже забранный день забрать нельзя."""
        day = self.request.days.get(day=self.a1.day)
        self.client.post(self.take_url, {'day': day.pk})
        self.assertEqual(self.pos_a.applications.count(), 1)
        taken, error = pool.take_days(self.manager, self.group, self.pos_b, [ApplicationPoolDay.objects.get(pk=day.pk)])
        self.assertEqual((taken, error), ([], 'already_taken'))

    def test_take_single_day_in_day_view(self):
        """REQ-APP-004: в виде «по дням» забирается только этот день."""
        day = self.request.days.get(day=self.a2.day)
        self.client.post(self.take_url, {'day': day.pk})
        app = self.pos_a.applications.get(user=self.volunteer)
        self.assertEqual(list(app.shift_decisions.values_list('shift_id', flat=True)), [self.a2.pk])
        self.assertIsNone(self.request.days.get(day=self.a1.day).taken_at)

    def test_tl_cannot_take_on_foreign_position(self):
        """REQ-APP-004: тимлид забирает только на свою позицию."""
        taken, error = pool.take_days(self.tl, self.group, self.pos_b, list(self.request.days.all()))
        self.assertEqual(error, 'bad_position')

    def test_manager_can_take_any_position(self):
        taken, error = pool.take_days(self.manager, self.group, self.pos_b, list(self.request.days.all()))
        self.assertIsNone(error)
        self.assertEqual(len(taken), 1)  # у позиции B смена только во второй день

    def test_volunteer_cannot_take(self):
        self.client.force_login(self.volunteer)
        self.assertEqual(self.client.post(self.take_url, {'request': self.request.pk}).status_code, 403)

    def test_return_to_pool(self):
        """REQ-APP-004: «Вернуть в пул» снимает отметку и смены из заявки на позицию."""
        self.client.post(self.take_url, {'request': self.request.pk})
        day = self.request.days.get(day=self.a1.day)
        response = self.client.post(reverse('pool_return', args=[self.group.pk, day.pk]))
        self.assertEqual(response.status_code, 302)
        day.refresh_from_db()
        self.assertIsNone(day.taken_at)
        app = self.pos_a.applications.get(user=self.volunteer)
        self.assertEqual(list(app.shift_decisions.values_list('shift_id', flat=True)), [self.a2.pk])
        self.assertFalse(self.a1.participations.filter(user=self.volunteer).exists())
        # теперь день снова можно забрать
        taken, error = pool.take_days(self.tl, self.group, self.pos_a, [day])
        self.assertIsNone(error)

    def test_other_tl_cannot_return(self):
        """REQ-APP-004: вернуть может забравший или менеджер."""
        self.client.post(self.take_url, {'request': self.request.pk})
        day = self.request.days.get(day=self.a1.day)
        other = f.make_team_leader()
        f.assign_team_leader(self.pos_b, other)
        self.client.force_login(other)
        self.assertEqual(self.client.post(reverse('pool_return', args=[self.group.pk, day.pk])).status_code, 403)

    def test_aggregates_recalculated(self):
        """REQ-APP-004: агрегаты волонтёра пересчитаны при «Забрать»."""
        from unittest.mock import patch
        with patch('blog.services.stats.recalc_user_aggregates') as recalc:
            self.client.post(self.take_url, {'request': self.request.pk})
        self.assertTrue(recalc.called)
