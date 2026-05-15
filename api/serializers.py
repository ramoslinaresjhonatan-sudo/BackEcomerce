from rest_framework import serializers
from django.contrib.auth import get_user_model
# pyrefly: ignore [missing-import]
from .models import (
    Categoria, Producto, Ecomerce, ImagenProducto, Tienda,
    Suscripcion, Sucursal, Almacen, Rol, Permisos, ArchivoGlobal, Caracteristica
)

class ArchivoGlobalSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArchivoGlobal
        fields = '__all__'

class PermisosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permisos
        fields = '__all__'

class RolSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rol
        fields = '__all__'

Usuario = get_user_model()


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class TiendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tienda
        fields = '__all__'

class UsuarioSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)
    username = serializers.CharField(required=False)
    tienda_data = TiendaSerializer(source='tienda', read_only=True)

    class Meta:
        model = Usuario
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                  'apellido_m', 'tipo_usuario', 'is_active', 'password', 'tienda', 'tienda_data']

    def create(self, validated_data):
        # Usar el email como username si no se proporciona
        if not validated_data.get('username'):
            validated_data['username'] = validated_data.get('email')
        
        password = validated_data.pop('password', None)
        user = Usuario.objects.create(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    tienda_nombre = serializers.CharField(write_only=True, required=True)
    tienda_nro_corporativo = serializers.CharField(write_only=True, required=False, allow_blank=True)
    tienda_direccion = serializers.CharField(write_only=True, required=False, allow_blank=True)
    tienda_nit = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Usuario
        fields = ['email', 'first_name', 'last_name', 'apellido_m', 'password',
                  'tienda_nombre', 'tienda_nro_corporativo', 'tienda_direccion', 'tienda_nit']

    def create(self, validated_data):
        tienda_nombre = validated_data.pop('tienda_nombre')
        tienda_nro = validated_data.pop('tienda_nro_corporativo', '')
        tienda_dir = validated_data.pop('tienda_direccion', '')
        tienda_nit = validated_data.pop('tienda_nit', '')

        # Crear la tienda
        tienda = Tienda.objects.create(
            nombre=tienda_nombre,
            nro_corporativo=tienda_nro,
            direccion=tienda_dir,
            nit=tienda_nit
        )

        # Usamos el email como username
        user = Usuario.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            apellido_m=validated_data.get('apellido_m', ''),
            tipo_usuario='admin',
            is_staff=True,
            is_superuser=True,  # Ahora tiene permisos totales
            tienda=tienda
        )
        return user


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre', 'imagen_url', 'descripcion', 'estado', 'nvistas', 'ecomerce', 'tienda']

class ImagenProductoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImagenProducto
        fields = ['id', 'url']

class ProductoSerializer(serializers.ModelSerializer):
    imagenes = ImagenProductoSerializer(many=True, read_only=True)
    # Para recibir URLs en el POST/PUT
    imagenes_urls = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )

    class Meta:
        model = Producto
        fields = [
            'id', 'nombre', 'url', 'precio', 'descripcion', 'nvistas', 
            'creado_en', 'estado', 'categorias', 'imagenes', 'imagenes_urls', 'tienda',
            'sku', 'unidad_medida', 'stock_inicial', 'proveedor', 'caracteristicas'
        ]

    def create(self, validated_data):
        imagenes_data = validated_data.pop('imagenes_urls', [])
        categorias_data = validated_data.pop('categorias', [])
        caracteristicas_data = validated_data.pop('caracteristicas', [])
        producto = Producto.objects.create(**validated_data)
        producto.categorias.set(categorias_data)
        producto.caracteristicas.set(caracteristicas_data)
        for url in imagenes_data:
            ImagenProducto.objects.create(producto=producto, url=url)
        return producto

    def update(self, instance, validated_data):
        imagenes_data = validated_data.pop('imagenes_urls', None)
        categorias_data = validated_data.pop('categorias', None)
        caracteristicas_data = validated_data.pop('caracteristicas', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if categorias_data is not None:
            instance.categorias.set(categorias_data)
            
        if caracteristicas_data is not None:
            instance.caracteristicas.set(caracteristicas_data)
            
        if imagenes_data is not None:
            instance.imagenes.all().delete()
            for url in imagenes_data:
                ImagenProducto.objects.create(producto=instance, url=url)
                
        return instance


# ═══════════════════════════════════════════════════════
# Nuevos serializers para HU2, HU3 y HU4
# ═══════════════════════════════════════════════════════

class SuscripcionSerializer(serializers.ModelSerializer):
    """HU2 – Gestionar Suscripciones"""
    class Meta:
        model = Suscripcion
        fields = ['id', 'nombre', 'descripcion', 'precio', 'estado', 'creado_en']
        read_only_fields = ['creado_en']


class SucursalSerializer(serializers.ModelSerializer):
    """HU3 – Gestionar Tiendas/Sucursales"""
    tienda_nombre = serializers.CharField(source='tienda.nombre', read_only=True)

    class Meta:
        model = Sucursal
        fields = ['id', 'nombre', 'descripcion', 'telefono', 'tienda', 'tienda_nombre', 'estado', 'creado_en']
        read_only_fields = ['creado_en']


class AlmacenSerializer(serializers.ModelSerializer):
    """HU4 – Gestionar Almacenes"""
    sucursal_nombre = serializers.CharField(source='sucursal.nombre', read_only=True)
    responsable_nombre = serializers.SerializerMethodField()

    class Meta:
        model = Almacen
        fields = [
            'id', 'nombre', 'ubicacion', 'sucursal', 'sucursal_nombre',
            'responsable', 'responsable_nombre', 'estado', 'creado_en'
        ]
        read_only_fields = ['creado_en']

    def get_responsable_nombre(self, obj):
        if obj.responsable:
            return f"{obj.responsable.first_name} {obj.responsable.last_name}".strip() or obj.responsable.email
        return None

class CaracteristicaSerializer(serializers.ModelSerializer):
    """HU7 – Gestionar Características Compartidas"""
    class Meta:
        model = Caracteristica
        fields = '__all__'
