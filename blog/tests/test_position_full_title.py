"""«Забег, функция, позиция» — полная подпись позиции в опыте и заявках.

Волонтёр и менеджер видят не голое «Волонтёр выдачи», а
«Московский марафон, Организация выдачи пакетов участников, Волонтёр выдачи».
"""
from django.template import Context, Template
from django.test import TestCase
from django.urls import reverse

from blog.models import EventGroup
from blog.services.experience import build_experience
from blog.services.position_pool import assign_function, function_category, position_full_title
from . import factories as f


class PositionFullTitleTests(TestCase):
    def setUp(self):
        self.group = EventGroup.objects.create(title='Московский марафон')
        self.event = f.make_event(title='Волонтёр выдачи', event_group=self.group)
        assign_function(self.event, category=function_category('Организация выдачи пакетов участников'))

    def test_group_function_position(self):
        self.assertEqual(position_full_title(self.event),
                         'Московский марафон, Организация выдачи пакетов участников, Волонтёр выдачи')

    def test_missing_parts_and_duplicates_are_skipped(self):
        bare = f.make_event(title='Субботник')
        self.assertEqual(position_full_title(bare), 'Субботник')
        same = f.make_event(title='Московский марафон', event_group=self.group)
        self.assertEqual(position_full_title(same), 'Московский марафон')

    def test_template_filter(self):
        out = Template('{% load custom_tags %}{{ e|position_title }}').render(Context({'e': self.event}))
        self.assertIn('Организация выдачи пакетов участников, Волонтёр выдачи', out)

    def test_experience_uses_full_title(self):
        user = f.make_user()
        shift = f.make_shift(self.event, days_from_now=-3)
        f.make_participation(user, shift, status='attended')
        titles = [i['title'] for i in build_experience(user)['items']]
        self.assertIn('Московский марафон, Организация выдачи пакетов участников, Волонтёр выдачи', titles)

    def test_upcoming_application_in_experience(self):
        user = f.make_user()
        shift = f.make_shift(self.event, days_from_now=5)
        f.make_application(self.event, user=user, status='new', shifts=[shift])
        titles = [i['title'] for i in build_experience(user)['items'] if i['kind'] == 'upcoming']
        self.assertEqual(titles, ['Московский марафон, Организация выдачи пакетов участников, Волонтёр выдачи'])

    def test_pending_applications_list(self):
        manager = f.make_manager()
        shift = f.make_shift(self.event, days_from_now=5)
        f.make_application(self.event, user=f.make_user(), status='new', shifts=[shift])
        self.client.force_login(manager)
        self.assertContains(self.client.get(reverse('pending_applications')),
                            'Московский марафон, Организация выдачи пакетов участников, Волонтёр выдачи')
