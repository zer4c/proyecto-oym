from django.urls import path
from . import views

urlpatterns = [
    # 🔐 Cambiado a 'login/' explícito para no cruzarse con la raíz del proyecto
    path('login/', views.login_vista, name='login'),
    path('logout/', views.logout_vista, name='logout'),
    
    # 🌐 Formularios de control de la comunidad ResidIA
    path('registro/', views.registrar_usuario, name='registro_usuario'),
    path('lista/', views.listar_usuarios, name='listar_usuarios'),
    path('eliminar/<int:id>/', views.eliminar_usuario, name='eliminar_usuario'),
    
    # 🖥️ Centro de control interactivo (Consola Empresa / Individual)
    path('consola/', views.entorno_consola, name='entorno_consola'),
]