from django.urls import path

from .views import descargar_reporte, panel_generador_reportes

urlpatterns = [
    path('', panel_generador_reportes, name='reportes'),
    path('<int:pk>/descargar/', descargar_reporte, name='descargar_reporte'),
]
