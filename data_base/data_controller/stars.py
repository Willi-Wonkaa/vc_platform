"""Тонкий CRUD «крутышек» (VolunteerStar) — правила в blog/services/stars.py."""
from blog.models import UserComment, VolunteerStar
from ._base import logger, actor


def volunteer_stars_qs():
    return VolunteerStar.objects.all()


def create_volunteer_star(user, shift, operator, text):
    comment = UserComment.objects.create(target_user=user, author=operator, event=shift.event, text=text, source='star')
    row = VolunteerStar.objects.create(user=user, shift=shift, given_by=operator, comment=comment)
    logger.info('INSERT volunteer_stars: user=%s shift=%s by=%s', user.pk, shift.pk, actor(operator))
    return row


def delete_volunteer_star(star, operator):
    if star.comment_id:
        UserComment.objects.filter(pk=star.comment_id).delete()
    logger.info('DELETE volunteer_stars: user=%s shift=%s by=%s', star.user_id, star.shift_id, actor(operator))
    star.delete()
