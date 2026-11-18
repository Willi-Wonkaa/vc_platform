"""REQ-EVT-004 (несколько приёмов пищи в смене) и REQ-EVT-005 (аналитика на странице функции)."""
import json
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from blog.models import EventGroup, ShiftMeal, ShiftMealSlot, ShiftAttendance, EventBadge
from blog.services.position_stats import position_stats
from blog.services.handouts import meal_slots_map
from data_base import data_controller as dc
from . import factories as f

NL = chr(10)


class MealSlotsBase(TestCase):
    def setUp(self):
        self.manager, self.user, self.other = f.make_manager(), f.make_user(), f.make_user()
        self.group = EventGroup.objects.create(title='Питание')
        self.event = f.make_event(event_group=self.group)
        self.shift = f.make_shift(self.event, days_from_now=2, volunteer_needed=4)
        for user in (self.user, self.other):
            f.make_application(self.event, user, status='approved', shifts=[self.shift])
        self.part = f.make_participation(self.user, self.shift, status='pending', hours=0)
        self.slots_url = reverse('shift_meal_slots', args=[self.event.pk, self.shift.pk])
        self.client.force_login(self.manager)

    def set_slots(self, *titles):
        return self.client.post(self.slots_url, {'titles': NL.join(titles)})

    def mark(self, slot=None, checked=True, kind='lunch'):
        data = {'kind': kind, 'checked': json.dumps(checked)}
        if slot is not None:
            data['slot'] = slot
        return self.client.post(reverse('participation_handout', args=[self.part.pk]), data)


class MealSlotsTests(MealSlotsBase):
    def test_REQ_EVT_004_manager_and_team_lead_manage_slots_volunteer_forbidden(self):
        self.assertEqual(self.set_slots('Обед 1', 'Обед 2', 'Ужин').status_code, 302)
        self.assertEqual([s.title for s in ShiftMealSlot.objects.filter(shift=self.shift)], ['Обед 1', 'Обед 2', 'Ужин'])
        leader = f.make_team_leader()
        self.client.force_login(leader)
        self.assertEqual(self.set_slots('Обед').status_code, 403)
        f.assign_team_leader(self.event, leader)
        self.assertEqual(self.set_slots('Обед 1', 'Ужин').status_code, 302)
        self.assertEqual(ShiftMealSlot.objects.filter(shift=self.shift).count(), 2)
        self.client.force_login(self.user)
        self.assertEqual(self.set_slots('Хак').status_code, 403)
        self.assertEqual(self.client.get(self.slots_url).status_code, 403)

    def test_REQ_EVT_004_hq_cannot_edit_slots(self):
        hq_user = f.make_user()
        dc.create_hq(self.group, timezone.localdate(), hq_user, self.manager)
        self.client.force_login(hq_user)
        self.assertEqual(self.set_slots('Хак').status_code, 403)

    def test_REQ_EVT_004_validation_and_finished(self):
        self.assertEqual(self.set_slots('А', 'а').status_code, 200)  # дубль: форма с ошибкой
        self.assertEqual(self.set_slots(*[str(i) for i in range(9)]).status_code, 200)
        self.assertFalse(ShiftMealSlot.objects.exists())
        self.event.event_status = 'finished'
        self.event.save(update_fields=['event_status'])
        self.assertEqual(self.set_slots('Обед').status_code, 403)

    def test_REQ_EVT_004_two_slots_ok_repeat_of_one_slot_is_not_duplicated(self):
        self.set_slots('Обед 1', 'Обед 2')
        first, second = ShiftMealSlot.objects.order_by('position')
        self.assertEqual(self.mark(first.pk).status_code, 200)
        self.assertEqual(self.mark(second.pk).status_code, 200)
        self.assertEqual(self.mark(first.pk).status_code, 200)
        self.assertEqual(ShiftMeal.objects.filter(user=self.user).count(), 2)
        self.assertEqual(self.mark(first.pk, False).status_code, 200)
        self.assertEqual(list(ShiftMeal.objects.values_list('slot', flat=True)), [second.pk])

    def test_REQ_EVT_004_foreign_slot_rejected(self):
        other_shift = f.make_shift(self.event, days_from_now=3)
        foreign = ShiftMealSlot.objects.create(shift=other_shift, title='Чужой')
        self.assertEqual(self.mark(foreign.pk).status_code, 400)
        self.assertEqual(self.mark('abc').status_code, 400)

    def test_REQ_EVT_004_shift_without_slots_behaves_as_single_lunch(self):
        self.assertEqual(meal_slots_map([self.shift.pk])[self.shift.pk], [{'id': None, 'title': 'Обед'}])
        self.assertEqual(self.mark().status_code, 200)
        slot = ShiftMealSlot.objects.get(shift=self.shift)
        self.assertEqual(slot.title, 'Обед')
        self.assertEqual(ShiftMeal.objects.get().slot, slot)
        self.assertEqual(self.mark(checked=False).status_code, 200)
        self.assertFalse(ShiftMeal.objects.exists())

    def test_REQ_EVT_004_removed_slot_drops_its_issues_kept_slot_keeps_them(self):
        self.set_slots('Обед 1', 'Обед 2')
        first, second = ShiftMealSlot.objects.order_by('position')
        self.mark(first.pk)
        self.mark(second.pk)
        self.set_slots('Обед 2', 'Обед 1')  # смена порядка ничего не теряет
        self.assertEqual(ShiftMeal.objects.count(), 2)
        self.set_slots('Обед 2')
        self.assertEqual(list(ShiftMeal.objects.values_list('slot', flat=True)), [second.pk])

    def test_REQ_EVT_004_table_renders_checkbox_per_slot(self):
        self.set_slots('Обед 1', 'Обед 2', 'Ужин')
        response = self.client.get(reverse('event_detail', args=[self.event.pk]))
        self.assertContains(response, 'data-handout-kind="lunch"', count=3 * 1)

    def test_REQ_EVT_004_old_meals_migrate_to_default_slot(self):
        import importlib
        from django.apps import apps
        migration = importlib.import_module('blog.migrations.0086_shift_meal_slots')
        ShiftMeal.objects.create(user=self.user, shift=self.shift, slot=None)
        migration.meals_to_default_slot(apps, None)
        meal = ShiftMeal.objects.get()
        self.assertEqual((meal.slot.title, meal.slot.shift_id), ('Обед', self.shift.pk))
        migration.meals_to_default_slot(apps, None)  # идемпотентно
        self.assertEqual(ShiftMealSlot.objects.count(), 1)


class PositionStatsTests(MealSlotsBase):
    def fixture(self):
        self.set_slots('Обед 1', 'Обед 2')
        self.first, self.second = ShiftMealSlot.objects.order_by('position')
        f.make_application(self.event, f.make_user(), status='new', shifts=[self.shift])
        ShiftAttendance.objects.create(shift=self.shift, user=self.user, entered_at=timezone.now())
        ShiftAttendance.objects.create(shift=self.shift, user=self.other, entered_at=timezone.now(), exited_at=timezone.now())
        self.mark(self.first.pk)
        self.mark(self.second.pk)
        EventBadge.objects.create(user=self.user, event_group=self.group)

    def stats(self):
        shifts = list(self.event.shifts.all())
        return position_stats(self.event, shifts, meal_slots_map(s.pk for s in shifts))

    def test_REQ_EVT_005_numbers(self):
        self.fixture()
        row = self.stats()['shifts'][0]
        self.assertEqual((row['needed'], row['approved'], row['new']), (4, 2, 1))
        self.assertEqual((row['arrived'], row['on_shift'], row['badges']), (2, 1, 1))
        self.assertEqual([(m['title'], m['issued']) for m in row['meals']], [('Обед 1', 1), ('Обед 2', 1)])
        total = self.stats()['total']
        self.assertEqual((total['approved'], total['arrived'], total['on_shift'], total['badges']), (2, 2, 1, 1))
        self.assertEqual([(m['title'], m['issued']) for m in total['meals']], [('Обед 1', 1), ('Обед 2', 1)])

    def test_REQ_EVT_005_attended_participation_counts_as_arrived(self):
        self.part.status = 'attended'
        self.part.save(update_fields=['status'])
        self.assertEqual(self.stats()['shifts'][0]['arrived'], 1)

    def test_REQ_EVT_005_query_count_does_not_grow_with_shifts(self):
        self.fixture()
        shifts = [self.shift] + [f.make_shift(self.event, days_from_now=4 + i) for i in range(3)]
        slots = meal_slots_map(s.pk for s in shifts)
        with self.assertNumQueries(5):
            position_stats(self.event, shifts, slots)

    def test_REQ_EVT_005_visibility_by_role(self):
        url = reverse('event_detail', args=[self.event.pk])
        self.assertContains(self.client.get(url), 'position-situation')
        leader = f.make_team_leader()
        f.assign_team_leader(self.event, leader)
        self.client.force_login(leader)
        self.assertContains(self.client.get(url), 'position-situation')
        hq_user = f.make_user()
        dc.create_hq(self.group, timezone.localdate(), hq_user, self.manager)
        self.client.force_login(hq_user)
        self.assertContains(self.client.get(url), 'position-situation')
        other_leader = f.make_team_leader()
        f.assign_team_leader(f.make_event(event_group=self.group), other_leader)
        self.client.force_login(other_leader)
        self.assertNotContains(self.client.get(url), 'position-situation')
        self.client.force_login(self.user)
        self.assertNotContains(self.client.get(url), 'position-situation')
