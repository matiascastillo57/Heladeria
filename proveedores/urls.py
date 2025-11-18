from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('proveedores/', views.lista_proveedores, name='lista_proveedores'),
    path('proveedores/crear/', views.crear_proveedor, name='crear_proveedor'),
    path('proveedores/<int:pk>/', views.detalle_proveedor, name='detalle_proveedor'),
    path('proveedores/<int:pk>/editar/', views.editar_proveedor, name='editar_proveedor'),
    path('proveedores/<int:pk>/eliminar/', views.eliminar_proveedor, name='eliminar_proveedor'),
    path('proveedores/<int:proveedor_pk>/contacto/crear/', views.crear_contacto, name='crear_contacto'),
    path('contactos/<int:pk>/editar/', views.editar_contacto, name='editar_contacto'),
    path('evaluaciones/', views.lista_evaluaciones, name='lista_evaluaciones'),
    path('proveedores/', views.lista_proveedores, name='lista_proveedores'),
    path('proveedores/<int:proveedor_pk>/evaluar/', views.crear_evaluacion, name='crear_evaluacion'),
    path('ordenes/', views.lista_ordenes, name='lista_ordenes'),
    path('ordenes/crear/', views.crear_orden, name='crear_orden'),
    path('ordenes/<int:pk>/', views.detalle_orden, name='detalle_orden'),
    path('ordenes/<int:pk>/estado/<str:nuevo_estado>/', views.cambiar_estado_orden, name='cambiar_estado_orden'),
]
