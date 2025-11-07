
from django.urls import path
from . import views
#from .views import logout_view
urlpatterns = [
    path('login/', views.login_view, name='login'), #no lo estoy ocupando 22/06
    #path('logout/', logout_view, name='logout'), #No lo estoy ocupando
    path('iniciar_sesion/', views.iniciar_sesion, name='iniciar_sesion'),
    path('propietario/',views.convertirse_en_propietario, name='completar_datos_propietario'),
    path('alquiler/<int:pk>/', views.detalle_alquiler, name='detalle_alquiler'),
]