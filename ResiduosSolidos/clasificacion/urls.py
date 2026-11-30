from django.urls import path

# 🚨 SINOPSIS DE IMPORTACIÓN COMPATIBLE CON TU VIEWS.PY REAL
from .views import (
    archivo_residuo,
    dashboard_clasificador, 
    procesar_clasificacion, 
    detalle_resultado, 
    historial_clasificaciones  # 🔄 CORREGIDO: Usamos el nombre exacto que está en tu views.py
)

urlpatterns = [
    path('', dashboard_clasificador, name='dashboard_clasificador'),
    path('procesar/', procesar_clasificacion, name='procesar_clasificacion'),
    path('resultado/<int:pk>/archivo/<str:tipo>/', archivo_residuo, name='archivo_residuo'),
    path('resultado/<int:pk>/', detalle_resultado, name='detalle_resultado'),
    
    # 🎥 ENLACE DE CONEXIÓN CON EL MÓDULO 2 (Control de flujo OpenCV)
    path('api/procesar-frame/', procesar_clasificacion, name='api_clasificar_frame'),
    
    # 🔄 CORREGIDO: Invoca la función exacta 'historial_clasificaciones'
    path('historial/', historial_clasificaciones, name='historial_clasificaciones'),
]

