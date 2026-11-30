from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import RegistrarUsuarioForm
from .models import UsuarioPlanta
from .permisos import administrador_requerido


def login_vista(request):
    if request.user.is_authenticated:
        return redirect('entorno_consola')

    siguiente = request.POST.get('next') or request.GET.get('next', '')
    if request.method == 'POST':
        user = authenticate(
            request, username=request.POST.get('username'), password=request.POST.get('password')
        )
        if user is not None:
            login(request, user)
            if url_has_allowed_host_and_scheme(siguiente, {request.get_host()}, request.is_secure()):
                return redirect(siguiente)
            return redirect('entorno_consola')
        messages.error(request, 'Revisa tu usuario y contraseña.')

    return render(request, 'usuarios/login.html', {'siguiente': siguiente})


def registrar_usuario(request):
    if request.user.is_authenticated:
        return redirect('entorno_consola')

    form = RegistrarUsuarioForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Tu cuenta está lista. Inicia sesión para continuar.')
        return redirect('login')

    return render(request, 'usuarios/registro.html', {'form': form})


@administrador_requerido
def listar_usuarios(request):
    usuarios = UsuarioPlanta.objects.order_by('username')
    return render(request, 'usuarios/listar.html', {'usuarios': usuarios})


@administrador_requerido
@require_POST
def eliminar_usuario(request, id):
    usuario = get_object_or_404(UsuarioPlanta, id=id)
    if usuario.es_administrador:
        messages.error(request, 'Las cuentas administrativas se gestionan desde Django Admin.')
    else:
        usuario.delete()
        messages.success(request, 'Cuenta eliminada.')
    return redirect('listar_usuarios')


@require_POST
def logout_vista(request):
    logout(request)
    return redirect('landing')


@login_required
def entorno_consola(request):
    return render(request, 'usuarios/entorno.html')
