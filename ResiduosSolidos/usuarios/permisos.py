from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def administrador_requerido(view):
    @login_required
    @wraps(view)
    def comprobar(request, *args, **kwargs):
        if not request.user.es_administrador:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return comprobar
