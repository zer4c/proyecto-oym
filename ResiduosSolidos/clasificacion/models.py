from django.db import models
from django.conf import settings


class RegistroResiduo(models.Model):
    CATEGORIAS_OFICIALES = (
        ('RECICLABLE',    'Reciclable'),
        ('NO_RECICLABLE', 'No Reciclable'),
        ('APROVECHABLE',  'Aprovechable'),
        ('INFECCIOSO',    'Infeccioso'),
        ('ESPECIAL',      'Especial'),
    )

    # ── Campos originales (sin tocar) ─────────────────────────────────
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='residuos_clasificados'
    )
    imagen                   = models.ImageField(upload_to='capturas_residuos/')
    objeto_detectado         = models.CharField(max_length=150)
    categoria                = models.CharField(max_length=20, choices=CATEGORIAS_OFICIALES)
    porcentaje_certeza       = models.FloatField()
    razon_tecnica            = models.TextField()
    tratamiento_recomendado  = models.TextField()
    peso_estimado_kg         = models.DecimalField(max_digits=5, decimal_places=2, default=0.50)
    fecha_registro           = models.DateTimeField(auto_now_add=True)

    # ── Campos NUEVOS para multi-objeto ───────────────────────────────
    # Texto generado por contar_y_resumir():
    # Ejemplo: "Se encontraron: 1 resaltador, 2 hojas, 1 envoltorio."
    resumen_objetos = models.TextField(
        blank=True, default='',
        verbose_name="Resumen de objetos detectados"
    )

    # Cuántos objetos distintos detectó OpenCV en la imagen
    total_objetos_detectados = models.IntegerField(
        default=1,
        verbose_name="Total de objetos detectados"
    )

    # Imagen con los rectángulos y etiquetas dibujados por OpenCV
    imagen_anotada = models.ImageField(
        upload_to='capturas_anotadas/',
        blank=True, null=True,
        verbose_name="Imagen con detecciones"
    )

    # JSON con el detalle de cada objeto individual:
    # [{"objeto": "Botella", "categoria": "RECICLABLE", "certeza": 92, ...}, ...]
    detalle_objetos_json = models.TextField(
        blank=True, default='[]',
        verbose_name="Detalle por objeto (JSON)"
    )

    def __str__(self):
        return f"{self.objeto_detectado} - {self.categoria}"

    # ── Propiedades de ayuda para los templates ────────────────────────
    @property
    def color_categoria(self):
        return {
            'RECICLABLE':    '#198754',
            'NO_RECICLABLE': '#dc3545',
            'APROVECHABLE':  '#ffc107',
            'INFECCIOSO':    '#fd7e14',
            'ESPECIAL':      '#6f42c1',
        }.get(self.categoria, '#6c757d')

    @property
    def emoji_categoria(self):
        return {
            'RECICLABLE':    '♻️',
            'NO_RECICLABLE': '🗑️',
            'APROVECHABLE':  '🌱',
            'INFECCIOSO':    '⚠️',
            'ESPECIAL':      '🔋',
        }.get(self.categoria, '📦')

    @property
    def lista_objetos(self):
        """Parsea detalle_objetos_json y retorna lista de dicts."""
        import json
        try:
            return json.loads(self.detalle_objetos_json)
        except Exception:
            return []

    @property
    def es_multi_objeto(self):
        """True si la imagen tenía más de 1 objeto detectado."""
        return self.total_objetos_detectados > 1