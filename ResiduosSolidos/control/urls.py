from django.urls import path
from .views import (
    consola_administracion, 
    api_procesar_voz_sdk, 
    api_procesar_frame_opencv,
    api_gatillar_clasificacion_automatica  # ⚡ Importamos la nueva función puente
)

urlpatterns = [
    path('', consola_administracion, name='control_administracion'),
    path('api/procesar-voz/', api_procesar_voz_sdk, name='api_procesar_voz_sdk'),
    path('api/procesar-frame-opencv/', api_procesar_frame_opencv, name='api_procesar_frame_opencv'),
    
    # ⚡ AGREGAMOS EL ENDPOINT QUE HACE LA ACCIÓN REAL DE CLASIFICAR
    path('api/gatillar-clasificacion/', api_gatillar_clasificacion_automatica, name='api_gatillar_clasificacion_automatica'),
]