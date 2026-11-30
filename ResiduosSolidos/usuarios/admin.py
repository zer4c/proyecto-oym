from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import UsuarioPlanta


@admin.register(UsuarioPlanta)
class UsuarioPlantaAdmin(UserAdmin):
    fieldsets = (*UserAdmin.fieldsets, ('ReciclaEdu', {'fields': ('rol',)}))
    list_display = (*UserAdmin.list_display, 'rol')
