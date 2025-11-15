from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from proveedores.models import (
    Proveedor, ContactoProveedor, CalidadProducto,
    CategoriaInsumo, EvaluacionProveedor, OrdenCompra
)

class Command(BaseCommand):
    help = 'Carga datos de prueba en la base de datos'

    def handle(self, *args, **kwargs):
        self.stdout.write('Cargando datos de prueba...')

        # Limpiar datos existentes
        OrdenCompra.objects.all().delete()
        EvaluacionProveedor.objects.all().delete()
        ContactoProveedor.objects.all().delete()
        Proveedor.objects.all().delete()
        CalidadProducto.objects.all().delete()
        CategoriaInsumo.objects.all().delete()

        # Crear Categorías
        cat1 = CategoriaInsumo.objects.create(nombre='Lácteos', descripcion='Productos lácteos')
        cat2 = CategoriaInsumo.objects.create(nombre='Frutas', descripcion='Frutas frescas')
        cat3 = CategoriaInsumo.objects.create(nombre='Insumos', descripcion='Conos y vasos')

        # Crear Calidad
        calidad = CalidadProducto.objects.create(
            eficiente='Cumple estándares',
            optimo='Supera expectativas',
            deficiente='No cumple requisitos'
        )

        # Crear Proveedores
        p1 = Proveedor.objects.create(
            nombre_empresa='Distribuidora Supreme',
            rut_empresa='78.456.123-5',
            email='contacto@supreme.cl',
            telefono='+56912345678',
            direccion='Av. Principal 456',
            ciudad='Santiago',
            region='Metropolitana',
            estado='ACTIVO',
            condiciones_pago='30 días',
            dias_credito=30,
            monto_credito=5000000,
        )

        p2 = Proveedor.objects.create(
            nombre_empresa='Lácteos del Sur',
            rut_empresa='76.234.567-8',
            email='ventas@lacteossur.cl',
            telefono='+56987654321',
            direccion='Calle Los Lagos 789',
            ciudad='Temuco',
            region='Araucanía',
            estado='ACTIVO',
            condiciones_pago='45 días',
            dias_credito=45,
            monto_credito=3000000,
        )

        p3 = Proveedor.objects.create(
            nombre_empresa='Frutas Premium',
            rut_empresa='79.123.456-9',
            email='info@frutaspremium.cl',
            telefono='+56956789012',
            direccion='Mercado Central Local 23',
            ciudad='Valparaíso',
            region='Valparaíso',
            estado='ACTIVO',
            condiciones_pago='Contado',
            dias_credito=0,
            monto_credito=0,
        )

        self.stdout.write(f'✓ Proveedores creados: {Proveedor.objects.count()}')

        # Crear Contactos
        ContactoProveedor.objects.create(
            proveedor=p1, nombre='Juan', apellido='Pérez',
            cargo='Gerente Comercial', email='juan.perez@supreme.cl',
            telefono='+56912345678'
        )

        ContactoProveedor.objects.create(
            proveedor=p2, nombre='María', apellido='González',
            cargo='Jefa de Ventas', email='maria.gonzalez@lacteossur.cl',
            telefono='+56987654321'
        )

        ContactoProveedor.objects.create(
            proveedor=p3, nombre='Carlos', apellido='Silva',
            cargo='Vendedor', email='carlos.silva@frutaspremium.cl',
            telefono='+56956789012'
        )

        self.stdout.write(f'✓ Contactos creados: {ContactoProveedor.objects.count()}')

        # Crear Evaluaciones
        EvaluacionProveedor.objects.create(
            proveedor=p1, calidad_producto=5, cumplimiento_entrega=4,
            servicio_atencion=5, competitividad_precio=4,
            comentarios='Excelente proveedor', evaluador='admin'
        )

        EvaluacionProveedor.objects.create(
            proveedor=p2, calidad_producto=4, cumplimiento_entrega=5,
            servicio_atencion=4, competitividad_precio=5,
            comentarios='Muy buen cumplimiento', evaluador='gestor'
        )

        EvaluacionProveedor.objects.create(
            proveedor=p3, calidad_producto=5, cumplimiento_entrega=5,
            servicio_atencion=5, competitividad_precio=3,
            comentarios='Excelente calidad, precios altos', evaluador='admin'
        )

        self.stdout.write(f'✓ Evaluaciones creadas: {EvaluacionProveedor.objects.count()}')

        # Crear Órdenes
        OrdenCompra.objects.create(
            proveedor=p1, numero_orden='OC-2024-001',
            fecha_entrega_esperada=timezone.now().date() + timedelta(days=7),
            estado='PENDIENTE', monto_total=1500000,
            observaciones='Entrega urgente'
        )

        OrdenCompra.objects.create(
            proveedor=p2, numero_orden='OC-2024-002',
            fecha_entrega_esperada=timezone.now().date() + timedelta(days=14),
            estado='APROBADA', monto_total=2000000,
            aprobador='admin', observaciones='Orden regular mensual'
        )

        OrdenCompra.objects.create(
            proveedor=p3, numero_orden='OC-2024-003',
            fecha_entrega_esperada=timezone.now().date() + timedelta(days=3),
            estado='COMPLETADA', monto_total=800000,
            aprobador='admin', observaciones='Completada exitosamente'
        )

        self.stdout.write(f'✓ Órdenes creadas: {OrdenCompra.objects.count()}')
        self.stdout.write(self.style.SUCCESS('\n¡Datos cargados exitosamente!'))