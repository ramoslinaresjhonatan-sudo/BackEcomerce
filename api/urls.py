from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'categorias', views.CategoriaViewSet, basename='categoria')
router.register(r'productos', views.ProductoViewSet, basename='producto')
router.register(r'usuarios', views.UsuarioViewSet, basename='usuario')
router.register(r'tiendas', views.TiendaViewSet, basename='tienda')
router.register(r'suscripciones', views.SuscripcionViewSet, basename='suscripcion')
router.register(r'sucursales', views.SucursalViewSet, basename='sucursal')
router.register(r'almacenes', views.AlmacenViewSet, basename='almacen')
router.register(r'roles', views.RolViewSet, basename='rol')
router.register(r'permisos', views.PermisosViewSet, basename='permiso')
router.register(r'archivos', views.ArchivoGlobalViewSet, basename='archivo')
router.register(r'caracteristicas', views.CaracteristicaViewSet, basename='caracteristica')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/login/', views.login_view, name='login'),
    path('auth/register/', views.register_view, name='register'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/me/', views.me_view, name='me'),
]