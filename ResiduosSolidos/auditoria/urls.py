from django.urls import path
from .views import panel_auditoria_puro
  # Esto es importante para usar {% url 'auditoria:nombre_de_la_vista' %} en tus templates

urlpatterns = [
    path('', panel_auditoria_puro, name='auditoria'),
]