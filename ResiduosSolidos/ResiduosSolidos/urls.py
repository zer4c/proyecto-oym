from django.conf import settings
from django.contrib import admin
from django.http import FileResponse
from django.shortcuts import redirect
from django.urls import include, path


def landing(request):
    try:
        page = (settings.LANDING_DIR / 'dist' / 'index.html').open('rb')
    except FileNotFoundError:
        return redirect('mvp')
    return FileResponse(page, content_type='text/html; charset=utf-8')


def mvp(request):
    return redirect('entorno_consola' if request.user.is_authenticated else 'login')


admin.site.site_header = 'Administración de ReciclaEdu'
admin.site.site_title = 'ReciclaEdu'
admin.site.index_title = 'Administración'

urlpatterns = [
    path('', landing, name='landing'),
    path('app/', mvp, name='mvp'),
    path('admin/', admin.site.urls),
    path('clasificacion/', include('clasificacion.urls')),
    path('control/', include('control.urls')),
    path('contabilidad/', include('contabilidad.urls')),
    path('auditoria/', include('auditoria.urls')),
    path('reportes/', include('reportes.urls')),
    path('usuarios/', include('usuarios.urls')),
]
