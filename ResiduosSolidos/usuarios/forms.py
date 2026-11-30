from django.contrib.auth.forms import UserCreationForm

from .models import UsuarioPlanta


class RegistrarUsuarioForm(UserCreationForm):
    class Meta:
        model = UsuarioPlanta
        fields = ('username', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
