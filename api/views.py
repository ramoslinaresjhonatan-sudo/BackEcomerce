from django.contrib.auth import get_user_model, authenticate
from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

# pyrefly: ignore [missing-import]
from .models import (
    Categoria, Producto, Tienda, Suscripcion, Sucursal, Almacen, 
    Rol, Permisos, ArchivoGlobal, Caracteristica
)
from .serializers import (
    LoginSerializer, UsuarioSerializer, RegisterSerializer,
    CategoriaSerializer, ProductoSerializer, TiendaSerializer,
    SuscripcionSerializer, SucursalSerializer, AlmacenSerializer,
    RolSerializer, PermisosSerializer, ArchivoGlobalSerializer, CaracteristicaSerializer
)

Usuario = get_user_model()

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    email = serializer.validated_data['email']
    password = serializer.validated_data['password']

    try:
        user_obj = Usuario.objects.get(email=email)
    except Usuario.DoesNotExist:
        return Response(
            {'detail': 'Credenciales inválidas.'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    user = authenticate(request, username=user_obj.username, password=password)

    if user is None:
        return Response(
            {'detail': 'Credenciales inválidas.'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if not user.is_active:
        return Response(
            {'detail': 'Usuario desactivado.'},
            status=status.HTTP_403_FORBIDDEN
        )

    refresh = RefreshToken.for_user(user)

    return Response({
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': UsuarioSerializer(user).data,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me_view(request):
    return Response(UsuarioSerializer(request.user).data)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UsuarioSerializer(user).data,
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CategoriaViewSet(viewsets.ModelViewSet):
    serializer_class = CategoriaSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Categoria.objects.all().order_by('-id')
        
        # Las categorías ahora son compartidas y no se filtran por tienda
        q = self.request.query_params.get('q')
        estado = self.request.query_params.get('estado')
        if q:
            qs = qs.filter(nombre__icontains=q)
        if estado is not None:
            qs = qs.filter(estado=estado.lower() in ('true', '1'))
        return qs

    def perform_create(self, serializer):
        # Asignar automáticamente la tienda del creador
        if self.request.user.is_authenticated and self.request.user.tienda:
            serializer.save(tienda=self.request.user.tienda)
        else:
            serializer.save()

    @action(detail=True, methods=['post'])
    def toggle_estado(self, request, pk=None):
        obj = self.get_object()
        obj.estado = not obj.estado
        obj.save()
        return Response(self.get_serializer(obj).data)


class ProductoViewSet(viewsets.ModelViewSet):
    serializer_class = ProductoSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Producto.objects.all().order_by('-id')

        # Filtrado por tienda para administradores
        if self.request.user.is_authenticated and self.request.user.tienda:
            qs = qs.filter(tienda=self.request.user.tienda)

        q = self.request.query_params.get('q')
        estado = self.request.query_params.get('estado')
        if q:
            qs = qs.filter(nombre__icontains=q)
        if estado is not None:
            qs = qs.filter(estado=estado.lower() in ('true', '1'))
        return qs

    def perform_create(self, serializer):
        # Asignar automáticamente la tienda del creador
        if self.request.user.is_authenticated and self.request.user.tienda:
            serializer.save(tienda=self.request.user.tienda)
        else:
            serializer.save()

    @action(detail=True, methods=['post'])
    def toggle_estado(self, request, pk=None):
        obj = self.get_object()
        obj.estado = not obj.estado
        obj.save()
        return Response(self.get_serializer(obj).data)


class UsuarioViewSet(viewsets.ModelViewSet):
    serializer_class = UsuarioSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Usuario.objects.all().order_by('-id')
        
        # Filtrado por tienda: solo ver empleados de MI tienda
        if self.request.user.is_authenticated and self.request.user.tienda:
            qs = qs.filter(tienda=self.request.user.tienda)

        q = self.request.query_params.get('q')
        estado = self.request.query_params.get('estado')
        if q:
            qs = qs.filter(
                first_name__icontains=q
            ) | qs.filter(
                last_name__icontains=q
            ) | qs.filter(
                email__icontains=q
            )
        if estado is not None:
            qs = qs.filter(is_active=estado.lower() in ('true', '1'))
        return qs

    def perform_create(self, serializer):
        # Empleados nuevos heredan la tienda del admin que los crea
        if self.request.user.is_authenticated and self.request.user.tienda:
            serializer.save(tienda=self.request.user.tienda)
        else:
            serializer.save()

class TiendaViewSet(viewsets.ModelViewSet):
    """HU1 – Gestionar Empresas (Tiendas)"""
    serializer_class = TiendaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Tienda.objects.all().order_by('-id')
        q = self.request.query_params.get('q')
        if q:
            qs = qs.filter(nombre__icontains=q)
        # Un admin solo ve su propia empresa
        if self.request.user.tienda:
            qs = qs.filter(id=self.request.user.tienda.id)
        return qs

    def perform_create(self, serializer):
        serializer.save()

    def perform_update(self, serializer):
        serializer.save()


# ═══════════════════════════════════════════════════════
# Nuevos ViewSets para HU2, HU3 y HU4
# ═══════════════════════════════════════════════════════

class SuscripcionViewSet(viewsets.ModelViewSet):
    """HU2 – Gestionar Suscripciones (CRUD completo)"""
    serializer_class = SuscripcionSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Suscripcion.objects.all().order_by('-id')
        q = self.request.query_params.get('q')
        estado = self.request.query_params.get('estado')
        if q:
            qs = qs.filter(nombre__icontains=q)
        if estado is not None:
            qs = qs.filter(estado=estado.lower() in ('true', '1'))
        return qs

    @action(detail=True, methods=['post'])
    def toggle_estado(self, request, pk=None):
        obj = self.get_object()
        obj.estado = not obj.estado
        obj.save()
        return Response(self.get_serializer(obj).data)


class SucursalViewSet(viewsets.ModelViewSet):
    """HU3 – Gestionar Sucursales / Tiendas (CRUD completo)"""
    serializer_class = SucursalSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Sucursal.objects.all().order_by('-id')

        # Filtrado por tienda del admin logueado
        if self.request.user.is_authenticated and self.request.user.tienda:
            qs = qs.filter(tienda=self.request.user.tienda)

        q = self.request.query_params.get('q')
        estado = self.request.query_params.get('estado')
        if q:
            qs = qs.filter(nombre__icontains=q)
        if estado is not None:
            qs = qs.filter(estado=estado.lower() in ('true', '1'))
        return qs

    def perform_create(self, serializer):
        if self.request.user.is_authenticated and self.request.user.tienda:
            serializer.save(tienda=self.request.user.tienda)
        else:
            serializer.save()

    @action(detail=True, methods=['post'])
    def toggle_estado(self, request, pk=None):
        obj = self.get_object()
        obj.estado = not obj.estado
        obj.save()
        return Response(self.get_serializer(obj).data)


class AlmacenViewSet(viewsets.ModelViewSet):
    """HU4 – Gestionar Almacenes (CRUD completo)"""
    serializer_class = AlmacenSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Almacen.objects.all().order_by('-id')

        # Filtrado por tienda del admin → solo almacenes de sus sucursales
        if self.request.user.is_authenticated and self.request.user.tienda:
            qs = qs.filter(sucursal__tienda=self.request.user.tienda)

        q = self.request.query_params.get('q')
        estado = self.request.query_params.get('estado')
        sucursal_id = self.request.query_params.get('sucursal')
        if q:
            qs = qs.filter(nombre__icontains=q)
        if estado is not None:
            qs = qs.filter(estado=estado.lower() in ('true', '1'))
        if sucursal_id:
            qs = qs.filter(sucursal_id=sucursal_id)
        return qs

    @action(detail=True, methods=['post'])
    def toggle_estado(self, request, pk=None):
        obj = self.get_object()
        obj.estado = not obj.estado
        obj.save()
        return Response(self.get_serializer(obj).data)

class RolViewSet(viewsets.ModelViewSet):
    serializer_class = RolSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Rol.objects.all().order_by('-id')
        q = self.request.query_params.get('q')
        if q:
            qs = qs.filter(nombre__icontains=q)
        return qs

    @action(detail=True, methods=['post'])
    def toggle_estado(self, request, pk=None):
        rol = self.get_object()
        rol.estado = not rol.estado
        rol.save()
        return Response({'estado': rol.estado})

class PermisosViewSet(viewsets.ModelViewSet):
    serializer_class = PermisosSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Permisos.objects.all().order_by('-id')
        q = self.request.query_params.get('q')
        if q:
            qs = qs.filter(nombre__icontains=q)
        return qs

    @action(detail=True, methods=['post'])
    def toggle_estado(self, request, pk=None):
        permiso = self.get_object()
        permiso.estado = not permiso.estado
        permiso.save()
        return Response({'estado': permiso.estado})

class ArchivoGlobalViewSet(viewsets.ModelViewSet):
    serializer_class = ArchivoGlobalSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = ArchivoGlobal.objects.all().order_by('-id')
        q = self.request.query_params.get('q')
        if q:
            qs = qs.filter(nombre__icontains=q)
        return qs

    @action(detail=True, methods=['post'])
    def toggle_estado(self, request, pk=None):
        archivo = self.get_object()
        archivo.estado = not archivo.estado
        archivo.save()
        return Response({'estado': archivo.estado})

class CaracteristicaViewSet(viewsets.ModelViewSet):
    """HU7 – Gestionar Características Compartidas"""
    queryset = Caracteristica.objects.all()
    serializer_class = CaracteristicaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Las características son globales/compartidas (según requerimiento)."""
        queryset = Caracteristica.objects.all()
        q = self.request.query_params.get('q')
        if q:
            queryset = queryset.filter(nombre__icontains=q)
        return queryset

    @action(detail=True, methods=['post'])
    def toggle_estado(self, request, pk=None):
        carac = self.get_object()
        carac.estado = not carac.estado
        carac.save()
        return Response({'estado': carac.estado})
