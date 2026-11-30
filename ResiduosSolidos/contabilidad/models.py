from django.db import models
from clasificacion.models import RegistroResiduo

class BalanceFinanciero(models.Model):
    # Enlace al residuo del Módulo 1 que generó el movimiento económico
    residuo = models.OneToOneField(RegistroResiduo, on_delete=models.CASCADE, related_name='impacto_economico')
    
    # Cálculos monetarios en Bolivianos (Bs.)
    ingreso_bs = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    egreso_bs = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    balance_neto_bs = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Métricas ecológicas (Cálculo de huella de carbono mitigada)
    co2_ahorrado_kg = models.FloatField(default=0.0)
    fecha_calculo = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Balance #{self.id} - Neto: {self.balance_neto_bs} Bs."