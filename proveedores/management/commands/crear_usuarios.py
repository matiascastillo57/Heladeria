from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType
from proveedores.models import Proveedor, EvaluacionProveedor, OrdenCompra

class Command(BaseCommand):
    help = 'Crea usuarios y grupos con permisos específicos'

    def handle(self, *args, **kwargs):
        # Crear grupos
        admin_group, _ = Group.objects.get_or_create(name='Administradores')
        gestor_group, _ = Group.objects.get_or_create(name='Gestor de Proveedores')
        comprador_group, _ = Group.objects.get_or_create(name='Comprador')

        # Permisos para Gestor de Proveedores
        proveedor_ct = ContentType.objects.get_for_model(Proveedor)
        evaluacion_ct = ContentType.objects.get_for_model(EvaluacionProveedor)
        
        perms_gestor = Permission.objects.filter(
            content_type__in=[proveedor_ct, evaluacion_ct]
        )
        gestor_group.permissions.set(perms_gestor)

        # Permisos para Comprador (solo ver y editar órdenes)
        orden_ct = ContentType.objects.get_for_model(OrdenCompra)
        perms_comprador = Permission.objects.filter(
            content_type=orden_ct,
            codename__in=['view_ordencompra', 'change_ordencompra']
        )
        comprador_group.permissions.set(perms_comprador)

        # Crear usuario Gestor de Proveedores
        if not User.objects.filter(username='gestor').exists():
            gestor = User.objects.create_user(
                username='gestor',
                email='gestor@heladeria.cl',
                password='gestor123',
                first_name='Juan',
                last_name='Pérez'
            )
            gestor.groups.add(gestor_group)
            gestor.is_staff = True
            gestor.save()
            self.stdout.write(self.style.SUCCESS('Usuario "gestor" creado'))

        # Crear usuario Comprador
        if not User.objects.filter(username='comprador').exists():
            comprador = User.objects.create_user(
                username='comprador',
                email='comprador@heladeria.cl',
                password='comprador123',
                first_name='María',
                last_name='González'
            )
            comprador.groups.add(comprador_group)
            comprador.is_staff = True
            comprador.save()
            self.stdout.write(self.style.SUCCESS('Usuario "comprador" creado'))

        self.stdout.write(self.style.SUCCESS('Usuarios y grupos creados exitosamente'))