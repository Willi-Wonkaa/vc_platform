"""«Спец. возможности» техадмина и вход под пользователем (REQ-ADM-001; documentation/specs/admin.md)."""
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
