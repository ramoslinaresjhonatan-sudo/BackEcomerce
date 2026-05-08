from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Usuario, Ecomerce, Adm, Categoria, Producto, 
    Pais, Cliente, Vista_Categoria, Vista_Producto, Rol, Permisos,
    Usuario_Rol, Rol_Permiso, Estado, Venta, Detalle,
    Suscripcion, Sucursal, Almacen,
)


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'tipo_usuario', 'is_active')
    list_filter = ('tipo_usuario', 'is_active', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Campos extra', {'fields': ('apellido_m', 'tipo_usuario')}),
    )


@admin.register(Suscripcion)
class SuscripcionAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'precio', 'estado', 'creado_en')
    list_filter = ('estado',)
    search_fields = ('nombre',)


@admin.register(Sucursal)
class SucursalAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'tienda', 'telefono', 'estado', 'creado_en')
    list_filter = ('estado', 'tienda')
    search_fields = ('nombre',)


@admin.register(Almacen)
class AlmacenAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'sucursal', 'responsable', 'estado', 'creado_en')
    list_filter = ('estado', 'sucursal')
    search_fields = ('nombre', 'ubicacion')


admin.site.register(Ecomerce)
admin.site.register(Adm)
admin.site.register(Categoria)
admin.site.register(Producto)
admin.site.register(Pais)
admin.site.register(Cliente)
admin.site.register(Vista_Categoria)
admin.site.register(Vista_Producto)
admin.site.register(Rol)
admin.site.register(Permisos)
admin.site.register(Usuario_Rol)
admin.site.register(Rol_Permiso)
admin.site.register(Estado)
admin.site.register(Venta)
admin.site.register(Detalle)
