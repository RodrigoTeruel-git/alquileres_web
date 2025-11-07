from django.shortcuts import render,redirect    # Importa funciones para renderizar templates HTML (render) y redirigir a otras páginas (redirect).
####from django.contrib.auth.decorators import login_required   #Importa un decorador que restringe el acceso a usuarios no autenticados. Solo usuarios logueados pueden usar la vista.
from .models import UsuarioRegistrado, Propietario, Alquiler, Foto   #Importa los modelos que vas a usar en la vista: Propietario (los que pueden publicar) y Alquiler (las publicaciones)
from .forms import AlquilerForm, FotoForm, CalificacionForm, CodigoSuscripcionForm, RegistroUsuarioForm  # Importa los formularios definidos para crear usuarioregistrados, propietarios y alquileres.
from django.db.models.functions import Random    #esto uso en def inicio(request)
from django.shortcuts import get_object_or_404          #Este y csrf_exempt se ocupan en def calificar_respuesta
from django.utils import timezone
from django.contrib import messages


def inicio(request):
    alquileres = Alquiler.objects.prefetch_related('fotos').order_by('-fecha_publicacion')
    return render(request, 'alquileres/inicio.html', {'alquileres': alquileres})

# @csrf_exempt  # Para evitar errores por tokens CSRF incorrectos
####@login_required(login_url= 'registro') #Nombre de la url de registro
def calificar_vendedor(request, propietario_id):
    
    # Evita que un propietario se califique a sí mismo o califique a otros
    if Propietario.objects.filter(user=request.user).exists():
        return redirect('inicio')  # o podés devolver un mensaje de error
    
    propietario = get_object_or_404(Propietario, id=propietario_id)

    if request.method == 'POST':
        form = CalificacionForm(request.POST)
        if form.is_valid():
            calificacion = form.save(commit=False)
            calificacion.propietario = propietario
            calificacion.save()
            return redirect('inicio')
    else:
        form = CalificacionForm()
    return render(request, 'alquileres/calificar.html', {'form': form, 'propietario': propietario})


####from django.contrib.auth.models import User
####from django.contrib.auth import login
def registrar_usuario(request):
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST, request.FILES)
        if form.is_valid():
            email = form.cleaned_data['email']
            id_usuario = email.split('@')[0]
            # Crear usuario manualmente
            usuario = UsuarioRegistrado(
                nombre=form.cleaned_data['nombre'],
                apellido=form.cleaned_data['apellido'],
                direccion=form.cleaned_data['direccion'],
                email=email,
                telefono=form.cleaned_data['telefono'],
                fecha_registro=timezone.now(),  # o form.cleaned_data['fecha_registro'] si lo querés usar
                contraseña=form.cleaned_data['contraseña'],  # Podés aplicar hash acá si querés
                foto_perfil=form.cleaned_data.get('foto_perfil'),
                id_usuario= id_usuario
            )
            usuario.save()
            print("✅ Usuario cargado manualmente:", usuario)
            return redirect('inicio')
        else:
            print("❌ Formulario inválido:", form.errors)
    else:
        form = RegistroUsuarioForm()
    
    return render(request, 'alquileres/registrar_usuario.html', {'form': form})


def convertirse_en_propietario(request):
    id_usuario = request.session.get('id_usuario')

    if not id_usuario:
        messages.warning(request, "Debes iniciar sesión para convertirte en propietario.")
        return redirect('iniciar_sesion')

    try:
        usuario = UsuarioRegistrado.objects.get(id_usuario=id_usuario)
    except UsuarioRegistrado.DoesNotExist:
        messages.error(request, "Usuario no encontrado.")
        return redirect('registrar_usuario')

    # Verificar si ya es propietario
    if Propietario.objects.filter(id_usuario=usuario.id_usuario).exists():
        request.session['es_propietario'] = True
        return render(request, 'alquileres/ya_es_propietario.html')

    if request.method == 'POST':
        form = CodigoSuscripcionForm(request.POST)
        if form.is_valid():
            codigo_ingresado = form.cleaned_data['codigo']
            if codigo_ingresado == '12345678':
                fecha_inicio = timezone.now()
                fecha_fin = fecha_inicio + timezone.timedelta(days=30)

                # Copiar datos del usuario al nuevo Propietario
                nuevo_propietario = Propietario(
                    nombre=usuario.nombre,
                    apellido=usuario.apellido,
                    direccion=usuario.direccion,
                    email=usuario.email,
                    telefono=usuario.telefono,
                    fecha_registro=usuario.fecha_registro,
                    contraseña=usuario.contraseña,
                    foto_perfil=usuario.foto_perfil,
                    id_usuario=usuario.id_usuario,

                    fecha_union=fecha_inicio,
                    cant_publicaciones=0,
                    cant_comentarios_recibidos=0,
                    suscripcion='activa',
                    fecha_inicio_suscripcion=fecha_inicio,
                    fecha_fin_suscripcion=fecha_fin
                )

                # Primero eliminar al UsuarioRegistrado (para liberar la clave única)
                usuario.delete()
                nuevo_propietario.save()

                request.session['es_propietario'] = True
                messages.success(request, "¡Felicidades! Ahora eres propietario.")
                return redirect('inicio')
            else:
                form.add_error('codigo', 'Código incorrecto')
    else:
        form = CodigoSuscripcionForm()

    return render(request, 'alquileres/completar_datos_propietario.html', {
        'form': form,
        'usuario': usuario
    })

#NO ESTOY OCUPANDO LOGIN_VIEW
from django.contrib.auth import authenticate, login

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('inicio')
        else:
            return render(request, 'alquileres/login.html', {'form': {}, 'error': True})
    
    return render(request, 'alquileres/login.html', {'form': {}})




def cerrar_sesion(request):
    request.session.flush()  # Elimina todo lo que se guardó en sesión
    return render(request, 'alquileres/cerrar_sesion.html')  # redirige a la página principal, deja a la persona en modo Visitante
'''
Colocar este botón o enlace en navbar, sidebar, o donde se permita al usuario cerrar sesión:
{% if user.is_authenticated %}
    <a href="{% url 'logout' %}">Cerrar sesión</a>
{% endif %}
'''




from django.contrib import messages
def iniciar_sesion(request):
    if request.method == 'POST':
        id_usuario = request.POST.get('id_usuario')
        contraseña = request.POST.get('contraseña')

        try:
            usuario = UsuarioRegistrado.objects.get(id_usuario=id_usuario)

            if usuario.contraseña == contraseña:
                request.session['id_usuario'] = usuario.id_usuario  # Guarda el id del usuario para hacer que se mantenga la session
                messages.success(request, f"Bienvenido, {usuario.nombre}")
                return redirect('inicio') 
            else:
                messages.error(request, "Contraseña incorrecta")

        except UsuarioRegistrado.DoesNotExist:
            messages.error(request, "ID de usuario no encontrado")

    return render(request, 'alquileres/iniciar_sesion.html')



def agregar_publicacion(request):
    id_usuario = request.session.get('id_usuario')
    if not id_usuario:
        messages.warning(request, "Debes ser propietario para publicar (además te falta iniciar sesión).")
        return redirect('iniciar_sesion')

    try:
        propietario = Propietario.objects.get(id_usuario=id_usuario)
        propietario.suscripcion=True
    except Propietario.DoesNotExist:
        messages.warning(request, "Debes ser propietario para publicar.")
        return redirect('convertirse_en_propietario')

    if request.method == 'POST':
        print("... Archivos recibidos:")
        for f in request.FILES.getlist('imagenes'):
            print(f.name)
        form_publi = AlquilerForm(request.POST)
        form_fotos = FotoForm(request.POST, request.FILES)

        if form_publi.is_valid() and form_fotos.is_valid():
            try:
                # Guardar publicación
                publicacion = form_publi.save(commit=False)
                publicacion.propietario = propietario
                publicacion.fecha_publicacion = timezone.now()
                
                # Generar id_alquiler incremental por propietario
                cantidad = Alquiler.objects.filter(propietario=propietario).count()
                publicacion.id_alquiler = f"#{(cantidad + 1):08d}"
                
                publicacion.save()
                '''
                # Guardar fotos
                for i, img in enumerate(form_fotos.cleaned_data['imagenes']):
                    Foto.objects.create(
                        alquiler=publicacion,
                        imagen=img,
                        orden=i
                    )
                '''
                # Guardamos las fotos manteniendo el orden de selección
                for i, img in enumerate(request.FILES.getlist('imagenes')):
                    Foto.objects.create(
                        alquiler=publicacion,
                        imagen=img,
                        orden=i  # Asignamos el orden según la posición en la lista
                        
                    )
                # Actualizar contador de publicaciones del propietario
                propietario.cant_publicaciones += 1
                propietario.save()

                messages.success(request, "✅ Publicación creada exitosamente!")
                return redirect('inicio') #return redirect('detalle_alquiler', pk=publicacion.pk) (1)
            
            except Exception as e:
                messages.error(request, f"Error al guardar: {str(e)}")
        else:
            messages.error(request, "Por favor corrige los errores en el formulario.")
    else:
        form_publi = AlquilerForm(initial={'telefono': propietario.telefono}) #pone numero de telefono del prop automaticamente, y se puede editar
        form_fotos = FotoForm()

    return render(request, 'alquileres/agregar_publicacion.html', {
        'form_publi': form_publi,
        'form_fotos': form_fotos,
        'propietario': propietario
    })

def lista_alquileres(request):
    alquileres = Alquiler.objects.all().prefetch_related('fotos')  # importante para fotos
    return render(request, 'alquileres/listado.html', {'alquileres': alquileres})

def detalle_alquiler(request, pk):
    alquiler = get_object_or_404(Alquiler, pk=pk)
    fotos = alquiler.fotos.all().order_by('orden')
    
    return render(request, 'alquileres/detalle_alquiler.html', {
        'alquiler': alquiler,
        'fotos': fotos
    })

'''
----Comentarios largos----
(1) Luego podemos hacer una vista  de como le va a quedar la publicacion al propietario para que finalmente la acepte


'''