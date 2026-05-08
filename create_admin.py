"""Script para crear el usuario admin."""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'back.settings')
django.setup()

from api.models import Usuario

email = 'admin@admin.com'
username = 'admin'
password = 'Admin123!'

if Usuario.objects.filter(email=email).exists():
    print(f'El usuario {email} ya existe.')
else:
    u = Usuario.objects.create_superuser(
        username=username,
        email=email,
        password=password,
        first_name='Admin',
        last_name='Sistema',
        tipo_usuario='admin',
    )
    print(f'Usuario admin creado exitosamente!')
    print(f'  Email:    {email}')
    print(f'  Password: {password}')
