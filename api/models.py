from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class Tienda(models.Model):
    nombre = models.CharField(max_length=150)
    nro_corporativo = models.CharField(max_length=50, db_column='NroCorporativo', blank=True, null=True)
    direccion = models.CharField(max_length=255, db_column='Direccion', blank=True, null=True)
    correo = models.EmailField(db_column='Correo', blank=True, null=True)
    nit = models.CharField(max_length=50, db_column='Nit', blank=True, null=True)
    telefono = models.CharField(max_length=20, db_column='Telefono', blank=True, null=True)

    def __str__(self):
        return self.nombre

class Usuario(AbstractUser): 
    apellido_m = models.CharField(max_length=150, db_column='ApellidoM', blank=True, null=True)
    tipo_usuario = models.CharField(max_length=50, db_column='TipoUsuario', default='cliente')
    email = models.EmailField(unique=True, db_column='Correo')
    tienda = models.ForeignKey(Tienda, on_delete=models.SET_NULL, null=True, blank=True, related_name='empleados')

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Ecomerce(models.Model):
    nombre = models.CharField(max_length=150)

    def __str__(self):
        return self.nombre

class Adm(models.Model):
    ecomerce = models.ForeignKey(Ecomerce, on_delete=models.CASCADE, db_column='IdEcomerce')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, db_column='IdUsuario')

class Categoria(models.Model):
    nombre = models.CharField(max_length=150)
    imagen_url = models.CharField(max_length=255, db_column='ImagenUrl', blank=True, null=True)
    descripcion = models.TextField(db_column='Descripcion', blank=True, null=True)
    estado = models.BooleanField(default=True)
    nvistas = models.IntegerField(default=0, db_column='Nvistas')
    ecomerce = models.ForeignKey(Ecomerce, on_delete=models.CASCADE, db_column='IdEcomerce', null=True, blank=True)
    tienda = models.ForeignKey(Tienda, on_delete=models.CASCADE, null=True, blank=True, related_name='categorias')

    def __str__(self):
        return self.nombre

class Producto(models.Model):
    nombre = models.CharField(max_length=150)
    url = models.CharField(max_length=255, db_column='Url', blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, db_column='Precio')
    descripcion = models.TextField(db_column='Descripcion', blank=True, null=True)
    nvistas = models.IntegerField(default=0, db_column='Nvistas')
    creado_en = models.DateTimeField(auto_now_add=True, db_column='CreadoEn')
    estado = models.BooleanField(default=True)
    categorias = models.ManyToManyField(Categoria, related_name='productos', blank=True)
    tienda = models.ForeignKey(Tienda, on_delete=models.CASCADE, null=True, blank=True, related_name='productos')
    
    # HU9
    sku = models.CharField(max_length=50, unique=True, null=True, blank=True)
    unidad_medida = models.CharField(max_length=50, default='unidad')
    stock_inicial = models.IntegerField(default=0)
    proveedor = models.CharField(max_length=150, null=True, blank=True)
    caracteristicas = models.ManyToManyField('Caracteristica', related_name='productos', blank=True)

    def __str__(self):
        return self.nombre

class ImagenProducto(models.Model):
    producto = models.ForeignKey(Producto, related_name='imagenes', on_delete=models.CASCADE)
    url = models.CharField(max_length=255)

    def __str__(self):
        return f"Imagen de {self.producto.nombre}"

class Pais(models.Model):
    nombre = models.CharField(max_length=150, unique=True)
    detalle = models.TextField(db_column='Detalle', blank=True, null=True)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

class Cliente(models.Model):
    nit = models.CharField(max_length=20, db_column='Nit', blank=True, null=True)
    direccion = models.CharField(max_length=255, db_column='Direccion')
    longitud = models.DecimalField(max_digits=9, decimal_places=6, db_column='Longitud', null=True, blank=True)
    latitud = models.DecimalField(max_digits=9, decimal_places=6, db_column='Latitud', null=True, blank=True)
    pais = models.ForeignKey(Pais, on_delete=models.CASCADE, db_column='IdPais')
    telefono = models.CharField(max_length=20, db_column='Telefono')
    estado = models.BooleanField(default=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, db_column='IdUsuario')
    tienda = models.ForeignKey(Tienda, on_delete=models.CASCADE, null=True, blank=True, related_name='clientes')

class Vista_Categoria(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, db_column='IdCategoria')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, db_column='IdCliente')
    fecha = models.DateField(auto_now_add=True)
    hora = models.TimeField(auto_now_add=True)

class Vista_Producto(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, db_column='IdProducto')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, db_column='IdCliente')
    fecha = models.DateField(auto_now_add=True)
    hora = models.TimeField(auto_now_add=True)

class Rol(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    detalle = models.TextField(db_column='Detalle', blank=True, null=True)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

class Permisos(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    detalle = models.TextField(db_column='detalle', blank=True, null=True)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

class Usuario_Rol(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, db_column='IdUsuario')
    rol = models.ForeignKey(Rol, on_delete=models.CASCADE, db_column='IdRol')

class Rol_Permiso(models.Model):
    rol = models.ForeignKey(Rol, on_delete=models.CASCADE, db_column='IdRol')
    permiso = models.ForeignKey(Permisos, on_delete=models.CASCADE, db_column='IdPermiso')

class Estado(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    detalle = models.TextField(db_column='Detalle', blank=True, null=True)

    def __str__(self):
        return self.nombre

class ArchivoGlobal(models.Model):
    TIPO_CHOICES = [
        ('FOTO', 'Foto'),
        ('VIDEO', 'Video')
    ]
    nombre = models.CharField(max_length=150)
    url = models.CharField(max_length=500)
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, default='FOTO')
    estado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

class Venta(models.Model):
    costo_total = models.DecimalField(max_digits=12, decimal_places=2, db_column='CostoTotal')
    fecha = models.DateField(auto_now_add=True)
    hora = models.TimeField(auto_now_add=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, db_column='IdCliente')
    estado = models.ForeignKey(Estado, on_delete=models.CASCADE, db_column='IdEstado')
    tienda = models.ForeignKey(Tienda, on_delete=models.CASCADE, null=True, blank=True, related_name='ventas')

class Detalle(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, db_column='IdProducto')
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, db_column='IdVenta')


# ═══════════════════════════════════════════════════════
# Nuevos modelos para HU2, HU3 y HU4
# ═══════════════════════════════════════════════════════

class Suscripcion(models.Model):
    """HU2 – Gestionar Suscripciones"""
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(db_column='Descripcion', blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, db_column='Precio')
    estado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True, db_column='CreadoEn')

    def __str__(self):
        return self.nombre

    class Meta:
        db_table = 'api_suscripcion'


class Sucursal(models.Model):
    """HU3 – Gestionar Tiendas / Sucursales"""
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(db_column='Descripcion', blank=True, null=True)
    telefono = models.CharField(max_length=20, db_column='Telefono', blank=True, null=True)
    tienda = models.ForeignKey(Tienda, on_delete=models.CASCADE, related_name='sucursales')
    estado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True, db_column='CreadoEn')

    def __str__(self):
        return f"{self.nombre} ({self.tienda.nombre})"

    class Meta:
        db_table = 'api_sucursal'


class Almacen(models.Model):
    """HU4 – Gestionar Almacenes"""
    nombre = models.CharField(max_length=150)
    ubicacion = models.CharField(max_length=255, db_column='Ubicacion', blank=True, null=True)
    sucursal = models.ForeignKey(Sucursal, on_delete=models.CASCADE, related_name='almacenes')
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='almacenes_responsable',
        db_column='IdResponsable'
    )
    estado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True, db_column='CreadoEn')

    def __str__(self):
        return f"{self.nombre} - {self.sucursal.nombre}"

    class Meta:
        db_table = 'api_almacen'


class Caracteristica(models.Model):
    """HU7 – Gestionar Características Compartidas"""
    nombre = models.CharField(max_length=150, unique=True)
    detalle = models.TextField(blank=True, null=True)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre
