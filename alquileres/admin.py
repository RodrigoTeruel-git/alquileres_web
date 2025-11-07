
from django.contrib import admin
from .models import UsuarioRegistrado, Alquiler, Foto, Propietario  #importa los modelos que vamos creando

admin.site.register(UsuarioRegistrado)
class UsuarioRegistradoAdmin(admin.ModelAdmin):
    list_display = ['id_usuario', 'nombre', 'apellido', 'email', 'telefono']

class FotoInline(admin.TabularInline):      #Permite subir fotos directamente dentro del formulario de un alquiler
    model = Foto
    extra = 1  # Cuántas fotos vacías muestra por defecto

class AlquilerAdmin(admin.ModelAdmin):      #Personaliza cómo se muestra el modelo Alquiler en el admin.
    list_display = ('titulo', 'departamento', 'precio', 'disponible', 'fecha_publicacion')  #Muestra esas columnas en la lista de alquileres.
    search_fields = ('titulo', 'direccion')             #Agrega una barra de búsqueda.
    list_filter = ('departamento', 'disponible', 'fecha_publicacion')   #Muestra filtros en la barra lateral.
    inlines = [FotoInline]  # Permite subir fotos dentro del mismo formulario

admin.site.register(Alquiler, AlquilerAdmin)    #Registra el modelo y su configuración en el panel de admin.

admin.site.register(Propietario)
