from django.db import models
from django.conf import settings

class RegistroControlEspecial(models.Model):
    usuario_operador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    comando_voz_detectado = models.CharField(max_length=255, blank=True, null=True)
    accion_ejecutada = models.CharField(max_length=100, default="Monitoreo Pasivo")
    modo_energia_activo = models.BooleanField(default=False, help_text="True = Modo Eco, False = Planta Activa")
    gesto_confirmacion = models.CharField(max_length=100, default="Ninguno")
    fecha_operacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Control {self.fecha_operacion.strftime('%d/%m/%Y %H:%M')} - Acción: {self.accion_ejecutada}"