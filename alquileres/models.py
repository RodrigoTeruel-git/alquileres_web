
from django.db import models
####from django.contrib.auth.models import User    #Para clase Usuario_Registrado y Propietario
from django.utils import timezone   #Para clase Propietario

class Persona(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    direccion = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20, blank=True)
    fecha_registro = models.DateTimeField(default=timezone.now)
    contraseña = models.CharField(max_length=128)  # se gestiona con set_password()
    
    class Meta:
        abstract = True  # Esta línea la hace una clase abstracta

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

class UsuarioRegistrado(Persona):
    ####user = models.OneToOneField(User, on_delete=models.CASCADE)
    foto_perfil = models.ImageField(upload_to='perfiles/', blank=True, null=True)   #ojo perfiles/
    id_usuario = models.CharField(max_length=100, unique=True)

class Propietario(UsuarioRegistrado):
    fecha_union = models.DateTimeField(default=timezone.now)
    cant_publicaciones = models.IntegerField(default=0)
    cant_comentarios_recibidos = models.IntegerField(default=0)
    
    suscripcion = models.CharField(max_length=10, choices=[('activa', 'Activa'), ('inactiva', 'Inactiva')], default='inactiva')
    fecha_inicio_suscripcion = models.DateTimeField(null=True, blank=True)
    fecha_fin_suscripcion = models.DateTimeField(null=True, blank=True)

    def tiene_suscripcion_activa(self):
        if self.fecha_fin_suscripcion and timezone.now() > self.fecha_fin_suscripcion:
            self.suscripcion = 'inactiva'
            self.save()
        return self.suscripcion == 'activa'


# Lista de departamentos de Chaco
DEPARTAMENTOS_CHOICES = [
    ('1', '1° de Mayo'),
    ('2', '2 de Abril'),
    ('3', '25 de Mayo'),
    ('4', 'Bermejo'),
    ('5', 'Comandante Fernández'),
    ('6', 'Fray Justo Santa María de Oro'),
    ('7', 'General Belgrano'),
    ('8', 'General Donovan'),
    ('9', 'General Güemes'),
    ('10', 'Independencia'),
    ('11', 'Libertad'),
    ('12', 'Libertador General San Martín'),
    ('13', 'Maipú'),
    ('14', 'Mayor Luis Jorge Fontana'),
    ('15', 'O\'Higgins'),
    ('16', 'Presidencia de la Plaza'),
    ('17', 'Quitilipi'),
    ('18', 'San Fernando'),
    ('19', 'San Lorenzo'),
    ('20', 'Sargento Cabral'),
    ('21', 'Tapenagá'),
    ('22', '12 de Octubre'),
    # Agrega todos los que quieras
]
from django.core.validators import MinValueValidator
class Alquiler(models.Model):
    propietario = models.ForeignKey('Propietario', on_delete=models.CASCADE, related_name='publicaciones')
    titulo = models.CharField(max_length=80, verbose_name="Título de la publicación")
    descripcion = models.TextField(verbose_name="Descripción detallada")
    departamento = models.CharField(
        max_length=50,
        choices=DEPARTAMENTOS_CHOICES,
        default='18'  # Ejemplo: San Fernando como valor por defecto
    )
    direccion = models.CharField(max_length=80, verbose_name="Dirección exacta")
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        verbose_name="Precio mensual"
    )
    telefono = models.CharField(max_length=20, verbose_name="Teléfono de contacto")
    disponible = models.BooleanField(default=True)
    fecha_publicacion = models.DateTimeField(default=timezone.now)
    id_alquiler = models.CharField(max_length=20, unique=False, null=True, blank=True)
    
    class Meta:
        verbose_name = 'Publicación de alquiler'
        verbose_name_plural = 'Publicaciones de alquileres'

    def __str__(self):
        return f"{self.titulo} - {self.propietario.nombre}"

class Foto(models.Model):
    alquiler = models.ForeignKey(       #ForeignKey: Establece una relación muchos-a-uno (una publicación puede tener muchas fotos)
        Alquiler,                       #El modelo al que está relacionado (cada foto pertenece a un alquiler)
        related_name='fotos',           #related_name='fotos': Permite acceder a todas las fotos desde un alquiler alquiler.fotos.all()
        on_delete=models.CASCADE,       #on_delete=models.CASCADE: Si se elimina el alquiler, todas sus fotos se eliminarán automáticamente
        verbose_name='Publicación asociada' #verbose_name: Nombre legible para interfaces administrativas
    )
    imagen = models.ImageField(                 #ImageField: Campo especial para almacenar imágenes (requiere Pillow)
        upload_to='alquileres/%Y/%m/%d/',       #upload_to: Ruta donde se guardan las imágenes, organizadas por año/mes/día
        verbose_name='Imagen de la propiedad',  
        help_text='Formatos soportados: JPG, PNG. Máximo 5MB por imagen' #help_text: Texto de ayuda que aparece en formularios administrativos
    )
    fecha_subida = models.DateTimeField(auto_now_add=True)
    orden = models.PositiveIntegerField(default=0, verbose_name="Orden de visualización",editable=False) #que no se pueda editar el orden de las fotos seleccionadas
    
    class Meta:
        verbose_name = 'Foto de propiedad'
        verbose_name_plural = 'Fotos de propiedades'
        ordering = ['orden', 'fecha_subida']

    def save(self, *args, **kwargs):            #este def se concentra en la posicion de las fotos
        if not self.pk and self.orden == 0:  # Solo para nuevas fotos
            # Asignamos el siguiente número de orden disponible
            ultima_foto = Foto.objects.filter(alquiler=self.alquiler).order_by('-orden').first()
            self.orden = ultima_foto.orden + 1 if ultima_foto else 0
        super().save(*args, **kwargs)
        
    def __str__(self):
        return f"Foto #{self.orden} para {self.alquiler.titulo}"

class Calificacion(models.Model):
    propietario = models.ForeignKey(
        Propietario, 
        on_delete=models.CASCADE, 
        related_name='calificaciones',
        null=True,  # <- permite nulo temporalmente
        blank=True  # <- permite que se deje en blanco en formularios
    )
    
    OPCIONES_RESPUESTA = [
        ('muy lento', 'Muy lento'),
        ('lento', 'Lento'),
        ('normal', 'Normal'),
        ('rápido', 'Rápido'),
        ('muy rápido', 'Muy rápido')
    ]

    OPCIONES_PRECISION = [
        ('inexacta', 'Inexacta'),
        ('poco_precisa', 'Poco precisa'),
        ('general', 'General'),
        ('precisa', 'Precisa'),
        ('muy_precisa', 'Muy precisa'),
    ]

    OPCIONES_ATENCION = [
        ('desagradable', 'Desagradable'),
        ('poco_amable', 'Poco amable'),
        ('neutral', 'Neutral'),
        ('amable', 'Amable'),
        ('muy_amable', 'Muy amable'),
    ]

    tiempo_respuesta = models.CharField(max_length=10, choices=OPCIONES_RESPUESTA, default='normal')
    precision_info = models.CharField(max_length=15, choices=OPCIONES_PRECISION, default='general')
    atencion_cliente = models.CharField(max_length=15, choices=OPCIONES_ATENCION, default='neutral')
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Calificación a {self.propietario.nombre}"  

