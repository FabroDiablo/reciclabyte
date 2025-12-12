#from django.urls import path
#from . import views

#urlpatterns = [
    #path("lista/", views.lista.as_view(), name="milista")
#]

from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views
from .views import lista_categorias, crear_categoria
from django.contrib.auth import views as auth_views


urlpatterns = [

    # HOME
    path('', views.home, name='home'),
    path('contacto/', views.contacto, name='contacto'),

    # PRODUCTOS
    path('productos/', views.lista_productos, name='lista_productos'),
    path('productos/<int:pk>/', views.detalle_producto, name='detalle_producto'),

    # CARRITO
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_carrito, name='agregar_carrito'),
    path('carrito/eliminar/<int:item_id>/', views.eliminar_item, name='eliminar_item'),
    #botones del carrito sumar o restar
    path('carrito/aumentar/<int:item_id>/', views.aumentar_cantidad, name='aumentar_cantidad'),
    path('carrito/disminuir/<int:item_id>/', views.disminuir_cantidad, name='disminuir_cantidad'),


    # CHECKOUT
    path('checkout/', views.checkout, name='checkout'),

    # CRUD productos
    path('productos/crear/', views.crear_producto, name='crear_producto'),
    path('productos/<int:pk>/editar/', views.editar_producto, name='editar_producto'),
    path('productos/<int:pk>/eliminar/', views.eliminar_producto, name='eliminar_producto'),

    #url para poderme registrar
    path('accounts/register/', views.register, name='register'),

    #url para categorias listado etc
    path('categorias/', lista_categorias, name='lista_categorias'),
    path('categorias/nueva/', crear_categoria, name='crear_categoria'),

    #rutas para las venta y su detalle
    path('carrito/checkout/', views.checkout, name='checkout'),
    path('venta/<int:venta_id>/', views.detalle_venta, name='detalle_venta'),

    #ruta de el perfil 
    path("perfil/", views.perfil, name="perfil"),

    #rutas para cambiar contraseña
    # Cambiar contraseña
    path("accounts/password_change/", 
        auth_views.PasswordChangeView.as_view(template_name="miapp/password_change.html"),
        name="password_change"),

    path("accounts/password_change/done/", 
        auth_views.PasswordChangeDoneView.as_view(template_name="miapp/password_change_done.html"),
        name="password_change_done"),





] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
