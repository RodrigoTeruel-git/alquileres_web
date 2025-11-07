"""
URL configuration for alquileres_web project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from alquileres import views as alquileres_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', alquileres_views.inicio, name='inicio'),
    path('agregar/', alquileres_views.agregar_publicacion, name='agregar_publicacion'),
    path('datos_propietario/', alquileres_views.convertirse_en_propietario, name='convertirse_en_propietario'), #completar_datos_propietario
    path('calificar/<int:propietario_id>/', alquileres_views.calificar_vendedor, name='calificar_vendedor'),
    path('cerrar/',alquileres_views.cerrar_sesion, name= 'cerrar_sesion'),
    path('registrar/', alquileres_views.registrar_usuario, name='registrar_usuario'),
    
    #path('logout/', alquileres_views.logout_view, name='logout'), 
    
    # Aquí se conectas las urls de la app de alquileres (osea las que estan en la alquileres/urls.py)
    path('auth/',include('alquileres.urls')),
    
    #Incluye las vistas predeterminadas de Django para login/logout si queres usarlas como respaldo???
    path('accounts/', include('django.contrib.auth.urls')),  # login/logout

]

from django.conf import settings
from django.conf.urls.static import static

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)