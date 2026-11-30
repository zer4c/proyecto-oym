from django.db import models
from django.contrib.auth.models import AbstractUser

class UsuarioPlanta(AbstractUser):
    TIPOS_USUARIO = (
        ('INDIVIDUAL', 'Usuario Individual (Uso Personal / Pequeño Volumen)'),
        ('EMPRESA', 'Usuario Empresa (Gran Volumen / Multi-registro)'),
    )
    
    ROLES = (
        ('ADMIN', 'Administrador'),
        ('OPERADOR', 'Usuario'),
    )
    
    tipo_usuario = models.CharField(max_length=15, choices=TIPOS_USUARIO, default='INDIVIDUAL')
    rol = models.CharField(max_length=15, choices=ROLES, default='OPERADOR')
    nombre_empresa = models.CharField(max_length=150, null=True, blank=True)
    nit_identificador = models.CharField(max_length=50, null=True, blank=True)

    @property
    def es_administrador(self):
        return self.is_superuser or self.rol == 'ADMIN'

    def __str__(self):
        return f"{self.username} - {self.get_rol_display()} ({self.get_tipo_usuario_display()})"