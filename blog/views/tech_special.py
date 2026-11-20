"""«Спец. возможности» техадмина и вход под пользователем (REQ-ADM-001; documentation/specs/admin.md)."""
import json

from ._common import *  # noqa: F401,F403
from blog.services import impersonation


@tech_admin_required
def tech_special(request):
    return render(request, 'blog/tech_special.html', {})


@tech_admin_required
def tech_ports(request):
    """«Порты прода» (REQ-ADM-003): жив ли каждый порт, аптайм, лента по часам, смены состояния."""
    from blog.services import port_health
    return render(request, 'blog/tech_ports.html', {
        'target': port_health.target(), 'ports': port_health.summary(), 'stages': port_health.STAGES,
    })


@csrf_exempt
@require_POST
def tech_health_ingest(request):
    """REQ-ADM-006: приём красного оповещения хелсчека со стенда (общий секрет) → очередь техбота."""
    from blog.services import health_alerts
    if not health_alerts.ingest_allowed(request.headers.get('X-Health-Secret')):
        return HttpResponseForbidden('forbidden')
    try:
        data = json.loads(request.body or b'{}')
    except ValueError:
        return JsonResponse({'ok': False}, status=400)
    return JsonResponse({'ok': health_alerts.ingest(data if isinstance(data, dict) else {})})


@tech_admin_required
@require_POST
def tech_impersonate_start(request):
    try:
        impersonation.start(request, request.user, request.POST.get('user'))
    except ValidationError as exc:
        messages.error(request, exc.messages[0])
        return redirect('tech_special')
    return redirect('dashboard')


@login_required
@require_POST
def tech_impersonate_stop(request):
    """Не tech_admin_required: пока идёт вход под пользователем, request.user — он, а не техадмин."""
    admin = impersonation.stop(request)
    if admin is None:
        return redirect('login' if not request.user.is_authenticated else 'dashboard')
    messages.success(request, 'Вы вернулись в свой аккаунт.')
    return redirect('tech_special')
