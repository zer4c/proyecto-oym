from django.db import models

class AuditoriaAmbientalConsolidada(models.Model):
    fecha_auditoria = models.DateTimeField(auto_now_add=True)
    total_residuos_procesados = models.IntegerField()
    total_ingresos_bs = models.DecimalField(max_digits=10, decimal_places=2)
    total_egresos_bs = models.DecimalField(max_digits=10, decimal_places=2)
    balance_neto_bs = models.DecimalField(max_digits=10, decimal_places=2)
    co2_mitigado_total_kg = models.FloatField()

    def __str__(self):
        return f"Auditoría #{self.id} - {self.fecha_auditoria.strftime('%d/%m/%Y %H:%M')}"