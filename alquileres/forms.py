from django import forms
from .models import UsuarioRegistrado, Propietario, Calificacion, Alquiler


class PropietarioForm(forms.ModelForm):    
    class Meta:
        model = Propietario
        fields = ['nombre', 'apellido', 'email', 'telefono', 'direccion', 'foto_perfil', 'contraseña', 'cant_publicaciones','cant_comentarios_recibidos','suscripcion']
                                                        #id_usuario no se incluye porque lo vamos a generar automáticamente desde el email, asi como todas las fechas
    
class CodigoSuscripcionForm(forms.Form):
    codigo = forms.CharField(label='Código de suscripción', max_length=20)
                                                    
class CalificacionForm(forms.ModelForm):
    class Meta:
        model = Calificacion
        fields = ['tiempo_respuesta', 'precision_info', 'atencion_cliente']


class RegistroUsuarioForm(forms.ModelForm):
    contraseña = forms.CharField(widget=forms.PasswordInput, min_length=8)
    email = forms.EmailField(required=True)

    class Meta:
        model = UsuarioRegistrado
        fields = ['nombre', 'apellido', 'email', 'telefono', 'direccion', 'foto_perfil', 'contraseña'] #id_usuario no se incluye porque lo vamos a generar automáticamente desde el email, fecha_registro se calcula sola
        
        
"""
class CalificacionForm(forms.ModelForm):
    class Meta:
        model = Calificacion
        fields = ['tiempo_respuesta', 'precision_info', 'atencion_cliente']
        widgets = {
            'tiempo_respuesta': forms.Select(choices=[
                ('muy lento', 'Muy lento'),
                ('lento', 'Lento'),
                ('normal', 'Normal'),
                ('rápido', 'Rápido'),
                ('muy rápido', 'Muy rápido')
            ]),
            'precision_info': forms.Select(choices=[
                ('inexacta', 'Inexacta'),
                ('poco precisa', 'Poco precisa'),
                ('general', 'General'),
                ('precisa', 'Precisa'),
                ('muy precisa', 'Muy precisa')
            ]),
            'atencion_cliente': forms.Select(choices=[
                ('desagradable', 'Desagradable'),
                ('poco amable', 'Poco amable'),
                ('neutral', 'Neutral'),
                ('amable', 'Amable'),
                ('muy amable', 'Muy amable')
            ])
        }
"""
from django.core.validators import FileExtensionValidator
from django.template.defaultfilters import filesizeformat
class AlquilerForm(forms.ModelForm):
    class Meta:
        model = Alquiler
        fields = ['titulo', 'descripcion', 'departamento', 'direccion', 'precio', 'telefono', 'disponible',]
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 4}),
            'disponible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'disponible': '¿Está disponible actualmente?'
        }

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            # Mantenemos el orden original de los archivos
            return [single_file_clean(d, initial) for d in data]
        return single_file_clean(data, initial)
    '''
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result
    '''

class FotoForm(forms.Form):
    imagenes = MultipleFileField(
        label='Imágenes de la propiedad',
        help_text='Selecciona entre 1 y 10 imágenes (JPEG/PNG, máximo 5MB cada una)',
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])]
    )

    def clean_imagenes(self):
        archivos = self.files.getlist('imagenes')
        if len(archivos) < 1:
            raise forms.ValidationError("Debes subir al menos 1 imagen de la propiedad.")
        if len(archivos) > 10:
            raise forms.ValidationError("No puedes subir más de 10 imágenes.")
        
        for archivo in archivos:
            max_size = 5 * 1024 * 1024  # 5MB
            if archivo.size > max_size:
                raise forms.ValidationError(
                    f"La imagen {archivo.name} es demasiado grande ({filesizeformat(archivo.size)}). "
                    f"Tamaño máximo permitido: {filesizeformat(max_size)}."
                )
        return archivos