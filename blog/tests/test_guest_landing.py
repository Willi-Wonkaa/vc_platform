"""Главная для гостя: понятный лендинг вместо голого списка, декор не налезает на контент."""
from django.test import TestCase, override_settings
from django.urls import reverse

from . import factories as f


@override_settings(TG_BOT_USERNAME='runc_vc_bot')
class GuestLandingTests(TestCase):
    def page(self):
        return self.client.get(reverse('dashboard')).content.decode()

    def test_hero_explains_value_and_offers_entry_points(self):
        html = self.page()
        self.assertIn('class="guest-landing"', html)
        self.assertIn('https://t.me/runc_vc_bot', html)
        self.assertIn(reverse('login'), html)
        self.assertIn(reverse('register'), html)

    def test_three_steps_of_volunteer_path(self):
        html = self.page()
        self.assertEqual(html.count('class="landing-step"'), 3)

    def test_empty_state_points_to_bot_announcements(self):
        html = self.page()
        self.assertIn('landing-empty', html)
        self.assertIn('Сейчас нет открытых наборов', html)

    def test_upcoming_event_is_listed(self):
        event = f.make_event(title='Ночной забег')
        f.make_shift(event)
        self.assertIn('Ночной забег', self.page())

    def test_body_marks_guest_for_decor_layout(self):
        self.assertIn('is-guest', self.page())

    def test_public_events_page_has_no_landing_hero(self):
        html = self.client.get(reverse('public_event_list')).content.decode()
        self.assertNotIn('class="guest-landing"', html)
