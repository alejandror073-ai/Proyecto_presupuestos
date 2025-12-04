from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

from sistema import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth
    path('login/', auth_views.LoginView.as_view(
        template_name='login.html'), name='login'),
    path('logout/', views.salir, name='logout'),
    path('registro/', views.registro_usuario, name='registro'),

    # Perfil empresa
    path('perfil/', views.perfil_empresa, name='perfil_empresa'),

    # Presupuestos
    path('', views.index, name='index'),
    path('guardar/', views.guardar_presupuesto, name='guardar_presupuesto'),
    path('presupuestos/', views.listado_presupuestos,
         name='listado_presupuestos'),
    path('presupuesto/<int:pk>/', views.ver_presupuesto,
         name='ver_presupuesto'),
    path('presupuesto/<int:pk>/editar/', views.editar_presupuesto, name='editar_presupuesto'),

    path('presupuesto/<int:pk>/eliminar/', views.eliminar_presupuesto,
         name='eliminar_presupuesto'),

    # Clientes
    path('clientes/', views.listado_clientes, name='listado_clientes'),
    path('clientes/nuevo/', views.crear_cliente, name='crear_cliente'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
