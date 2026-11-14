"""«Крутышка» — тим-лидер отмечает волонтёра за конкретную смену (звёздочка + «рекомендую»).

В заявках при отборе видно только число звёздочек (без текста), в комментариях к
волонтёру — запись, кто и за какую смену отметил.
"""
from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.urls import reverse

from blog.models import UserComment, VolunteerStar
from blog.services import stars
from . import factories as f


class StarBase(TestCase):
    def setUp(self):
        self.event = f.make_event(title='Финиш')
        self.shift = f.make_shift(self.event, days_from_now=-1)
        self.leader = f.make_team_leader()
        f.assign_team_leader(self.event, self.leader)
        self.volunteer = f.make_user(first_name='Мария', last_name='Иванова')
        f.make_application(self.event, user=self.volunteer, status='approved', shifts=[self.shift])
        self.part = f.make_participation(self.volunteer, self.shift, status='attended')


class StarServiceTests(StarBase):
    def test_toggle_creates_star_and_comment_then_removes_both(self):
        self.assertTrue(stars.toggle_star(self.leader, self.part))
        star = VolunteerStar.objects.get(user=self.volunteer, shift=self.shift)
        comment = UserComment.objects.get(target_user=self.volunteer, source='star')
        self.assertIn('рекомендую', comment.text)
        self.assertEqual(star.comment_id, comment.pk)
        self.assertEqual(stars.star_counts([self.volunteer.pk]), {self.volunteer.pk: 1})
        self.assertFalse(stars.toggle_star(self.leader, self.part))
        self.assertFalse(VolunteerStar.objects.exists())
        self.assertFalse(UserComment.objects.filter(source='star').exists())

    def test_only_team_lead_of_position_or_manager(self):
        with self.assertRaises(PermissionDenied):
            stars.toggle_star(f.make_user(), self.part)
        self.assertTrue(stars.toggle_star(f.make_manager(), self.part))

    def test_counts_across_shifts(self):
        other = f.make_shift(self.event, days_from_now=-5)
        part2 = f.make_participation(self.volunteer, other, status='attended')
        stars.toggle_star(self.leader, self.part)
        stars.toggle_star(self.leader, part2)
        self.assertEqual(stars.star_counts([self.volunteer.pk])[self.volunteer.pk], 2)


class StarWebTests(StarBase):
    def test_recruit_table_shows_stars_without_text_and_toggle(self):
        stars.toggle_star(self.leader, self.part)
        self.client.force_login(self.leader)
        html = self.client.get(reverse('event_detail', args=[self.event.pk])).content.decode()
        self.assertIn('<span class="volunteer-stars" title="Рекомендаций тим-лидеров: 1" aria-label="Рекомендаций тим-лидеров: 1">★</span>', html)
        self.assertIn(reverse('participation_star', args=[self.part.pk]), html)

    def test_toggle_endpoint(self):
        self.client.force_login(self.leader)
        url = reverse('participation_star', args=[self.part.pk])
        response = self.client.post(url, HTTP_REFERER=reverse('event_detail', args=[self.event.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(VolunteerStar.objects.filter(shift=self.shift).exists())
        self.client.force_login(f.make_user())
        self.assertEqual(self.client.post(url).status_code, 403)
