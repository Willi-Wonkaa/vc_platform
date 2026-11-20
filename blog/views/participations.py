"""Вьюхи домена «participations». Часть пакета blog.views (см. README.md).

Общие хелперы/импорты — из ._common (is_ajax, modal_form_response, captcha,
dc=data_controller, logger, декораторы). Здесь только вьюхи этого домена.
"""
from ._common import *  # noqa: F401,F403
from decimal import Decimal, InvalidOperation
import json


@login_required
@require_POST
def participation_handout(request, participation_id):
    """Выдача обеда/значка в таблице позиции с общей логикой QR."""
    from blog.services.handouts import set_participation_handout
    try:
        result = set_participation_handout(request.user, participation_id,
                                          request.POST.get('kind'), json.loads(request.POST.get('checked', 'null')),
                                          request.POST.get('slot') or None)
    except (ValidationError, ValueError) as error:
        return JsonResponse({'error': error.messages[0] if isinstance(error, ValidationError) else 'Некорректная отметка.'}, status=400)
    return JsonResponse(result)


@login_required
@require_POST
def participation_star(request, participation_id):
    """«Крутышка» за смену: поставить/снять звезду (ТЛ позиции или менеджер)."""
    from blog.services.stars import toggle_star
    participation = get_object_or_404(dc.participations_qs().select_related('event_day__event', 'user'), pk=participation_id)
    toggle_star(request.user, participation)
    return redirect(_referer_or(request, default='dashboard'))


@login_required
def participation_set_status(request, participation_id):
    """Простановка явки прямо в таблице на странице мероприятия (AJAX), без отдельной
    формы/подтверждения: явка (был/не был) + при "не был" — причина (уважительно/без
    предупреждения). Часы и full_shift считаются автоматически, а не вводятся вручную:
    - «Был» → hours = длительность дня (end_time - start_time), full_shift=True.
    - «Отсутствовал» (обе причины) → hours=0, full_shift=False.
    Единственное явное последствие для волонтёра — churn при неявке без предупреждения."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Метод не поддерживается.'}, status=405)

    from blog.services.attendance import set_participation_status
    participation = get_object_or_404(
        dc.participations_qs().select_related('event_day__event', 'user'), pk=participation_id
    )
    try:
        set_participation_status(request.user, participation, request.POST.get('status'))
    except ValidationError as e:
        finished = participation.event_day.event.event_status == 'finished'
        return JsonResponse({'error': e.messages[0]}, status=403 if finished else 400)
    return JsonResponse({
        'status': participation.status,
        'status_display': participation.get_status_display(),
        'hours': participation.hours,
    })

@login_required
def participation_set_hours(request, participation_id):
    """Ручная корректировка часов участия тим-лидером/менеджером прямо в таблице явки
    (AJAX). Помечает участие hours_overridden=True — после этого автоматический пересчёт
    часов при изменении времени смены эти часы не трогает."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Метод не поддерживается.'}, status=405)

    participation = get_object_or_404(
        dc.participations_qs().select_related('event_day__event', 'user'), pk=participation_id
    )
    event = participation.event_day.event
    if not can_process_applications(request.user, event.id):
        raise PermissionDenied('Нет доступа к явке этого мероприятия.')
    if event.event_status == 'finished':
        return JsonResponse({'error': 'Мероприятие завершено — явку менять больше нельзя.'}, status=403)

    raw = (request.POST.get('hours') or '').strip()
    try:
        hours = Decimal(raw.replace(',', '.'))
        if not hours.is_finite() or hours < 0 or hours > Decimal('999999.99'):
            raise ValueError()
        hours = hours.quantize(Decimal('.01'))
    except (TypeError, ValueError, InvalidOperation):
        return JsonResponse({'error': 'Укажите неотрицательное число часов.'}, status=400)

    participation.hours = hours
    participation.hours_overridden = True
    participation.save(update_fields=['hours', 'hours_overridden'])
    recalc_user_aggregates(participation.user)

    logger.info(
        'Часы участия скорректированы вручную (веб): participation=%s hours=%s by=%s subject=%s',
        participation.id, hours, actor(request.user), actor(participation.user),
    )
    return JsonResponse({'hours': float(participation.hours)})

@login_required
def participation_edit(request, participation_id):
    participation = get_object_or_404(
        dc.participations_qs().select_related('event_day__event', 'user'), pk=participation_id
    )
    event = participation.event_day.event
    if not can_process_applications(request.user, event.id):
        raise PermissionDenied('Нет доступа к явке этого мероприятия.')
    if event.event_status == 'finished':
        raise PermissionDenied('Мероприятие завершено — явку менять больше нельзя.')

    form = ParticipationForm(request.POST or None, instance=participation)
    if request.method == 'POST' and form.is_valid():
        old = dc.participations_qs().get(pk=participation.pk)
        old_status = old.status
        participation = form.save(commit=False)
        # Ручная правка часов через форму фиксирует hours_overridden, чтобы автопересчёт
        # при изменении времени смены не затирал введённое значение.
        if participation.status == 'attended' and participation.hours != old.hours:
            participation.hours_overridden = True
        participation.save()
        recalc_user_aggregates(participation.user)

        if participation.status == 'absent_unexcused' and old_status != 'absent_unexcused':
            from blog.services.stats import apply_churn_no_show
            apply_churn_no_show(participation.user, event=event, actor=request.user)
        elif participation.status == 'attended':
            from blog.services.stats import apply_churn_activity_decay
            apply_churn_activity_decay(participation.user, event=event)

        messages.success(request, 'Явка обновлена, статистика пересчитана.')
        return modal_form_response(
            request, None, None,
            success_redirect=reverse('event_detail', args=[event.id]),
        )

    return modal_form_response(
        request, 'blog/participation_form.html',
        {'form': form, 'participation': participation, 'title': f'Явка: {participation.user.full_name}'},
    )
