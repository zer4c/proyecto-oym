from django.urls import path
from .views import panel_contabilidad_ambiental
urlpatterns = [
    # Al dejarlo vacío, responderá exactamente en /contabilidad/
    path('', panel_contabilidad_ambiental, name='contabilidad'),
]