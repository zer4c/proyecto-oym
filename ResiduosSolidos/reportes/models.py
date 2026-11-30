from django.db import models
from auditoria.models import AuditoriaAmbientalConsolidada

class ReporteEjecutivoPDF(models.Model):
    auditoria_origen = models.ForeignKey(AuditoriaAmbientalConsolidada, on_delete=models.CASCADE)
    fecha_pdf = models.DateTimeField(auto_now_add=True)
    conclusion_ia = models.TextField()
    archivo_pdf_path = models.CharField(max_length=255)

    def __str__(self):
        return f"Reporte PDF #{self.id} (Ref Aud #{self.auditoria_origen.id})"