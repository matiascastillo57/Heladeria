# ============================================
# 5. ARCHIVO: proveedores/models.py
# ============================================

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone

class TimeStampedModel(models.Model):
    """Modelo abstracto para agregar timestamps"""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")
    deleted_at = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de Eliminación")

    class Meta:
        abstract = True

    def soft_delete(self):
        """Eliminación lógica"""
        self.deleted_at = timezone.now()
        self.save()

    def restore(self):
        """Restaurar registro eliminado"""
        self.deleted_at = None
        self.save()


class Proveedor(TimeStampedModel):
    """Tabla maestra de proveedores"""
    ESTADO_CHOICES = [
        ('ACTIVO', 'Activo'),
        ('INACTIVO', 'Inactivo'),
        ('SUSPENDIDO', 'Suspendido'),
    ]

    nombre_empresa = models.CharField(max_length=100, verbose_name="Nombre Empresa")
    rut_empresa = models.CharField(max_length=20, unique=True, verbose_name="RUT/NIT")
    email = models.EmailField(unique=True, verbose_name="Email")
    telefono = models.CharField(max_length=20, verbose_name="Teléfono")
    telefono_alternativo = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono Alternativo")
    direccion = models.CharField(max_length=200, verbose_name="Dirección")
    ciudad = models.CharField(max_length=50, verbose_name="Ciudad")
    region = models.CharField(max_length=50, verbose_name="Región")
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='ACTIVO', verbose_name="Estado")
    condiciones_pago = models.CharField(max_length=100, blank=True, null=True, verbose_name="Condiciones de Pago")
    dias_credito = models.IntegerField(default=0, validators=[MinValueValidator(0)], verbose_name="Días de Crédito")
    monto_credito = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)], verbose_name="Monto de Crédito")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")

    class Meta:
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"
        ordering = ['nombre_empresa']

    def __str__(self):
        return f"{self.nombre_empresa} ({self.rut_empresa})"

    def clean(self):
        """Validación personalizada"""
        if self.dias_credito > 0 and not self.condiciones_pago:
            raise ValidationError("Debe especificar condiciones de pago si hay días de crédito.")


class ContactoProveedor(TimeStampedModel):
    """Tabla maestra de contactos de proveedores"""
    proveedor = models.ForeignKey(Proveedor, on_delete=models.CASCADE, related_name='contactos', verbose_name="Proveedor")
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    apellido = models.CharField(max_length=100, verbose_name="Apellido")
    cargo = models.CharField(max_length=50, blank=True, null=True, verbose_name="Cargo")
    email = models.EmailField(verbose_name="Email")
    telefono = models.CharField(max_length=20, verbose_name="Teléfono")
    disponible_para = models.CharField(max_length=100, blank=True, null=True, verbose_name="Disponible Para")

    class Meta:
        verbose_name = "Contacto de Proveedor"
        verbose_name_plural = "Contactos de Proveedores"
        ordering = ['apellido', 'nombre']

    def __str__(self):
        return f"{self.nombre} {self.apellido} - {self.proveedor.nombre_empresa}"


class CalidadProducto(TimeStampedModel):
    """Tabla maestra de criterios de calidad"""
    eficiente = models.CharField(max_length=100, verbose_name="Eficiente")
    optimo = models.CharField(max_length=100, verbose_name="Óptimo")
    deficiente = models.CharField(max_length=100, verbose_name="Deficiente")

    class Meta:
        verbose_name = "Calidad de Producto"
        verbose_name_plural = "Calidad de Productos"

    def __str__(self):
        return f"Criterios: {self.eficiente} / {self.optimo} / {self.deficiente}"


class CategoriaInsumo(TimeStampedModel):
    """Tabla maestra de categorías de insumos"""
    nombre = models.CharField(max_length=50, unique=True, verbose_name="Nombre")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    class Meta:
        verbose_name = "Categoría de Insumo"
        verbose_name_plural = "Categorías de Insumos"
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class EvaluacionProveedor(TimeStampedModel):
    """Tabla operativa de evaluaciones"""
    proveedor = models.ForeignKey(Proveedor, on_delete=models.CASCADE, related_name='evaluaciones', verbose_name="Proveedor")
    fecha_evaluacion = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Evaluación")
    calidad_producto = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Calidad del Producto")
    cumplimiento_entrega = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Cumplimiento de Entrega")
    servicio_atencion = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Servicio de Atención")
    competitividad_precio = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Competitividad de Precio")
    puntaje_total = models.DecimalField(max_digits=3, decimal_places=2, editable=False, verbose_name="Puntaje Total")
    comentarios = models.TextField(blank=True, null=True, verbose_name="Comentarios")
    evaluador = models.CharField(max_length=100, verbose_name="Evaluador")

    class Meta:
        verbose_name = "Evaluación de Proveedor"
        verbose_name_plural = "Evaluaciones de Proveedores"
        ordering = ['-fecha_evaluacion']

    def __str__(self):
        return f"Evaluación {self.proveedor.nombre_empresa} - {self.fecha_evaluacion.strftime('%d/%m/%Y')}"

    def save(self, *args, **kwargs):
        """Calcular puntaje total automáticamente"""
        self.puntaje_total = (
            self.calidad_producto + 
            self.cumplimiento_entrega + 
            self.servicio_atencion + 
            self.competitividad_precio
        ) / 4
        super().save(*args, **kwargs)

    def clean(self):
        """Validación personalizada"""
        if not (1 <= self.calidad_producto <= 5):
            raise ValidationError("La calidad del producto debe estar entre 1 y 5.")


class OrdenCompra(TimeStampedModel):
    """Tabla operativa de órdenes de compra"""
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('APROBADA', 'Aprobada'),
        ('RECHAZADA', 'Rechazada'),
        ('COMPLETADA', 'Completada'),
    ]

    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT, related_name='ordenes', verbose_name="Proveedor")
    numero_orden = models.CharField(max_length=20, unique=True, verbose_name="Número de Orden")
    fecha_orden = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Orden")
    fecha_entrega_esperada = models.DateField(verbose_name="Fecha de Entrega Esperada")
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='PENDIENTE', verbose_name="Estado")
    monto_total = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], verbose_name="Monto Total")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")
    aprobador = models.CharField(max_length=100, blank=True, null=True, verbose_name="Aprobador")

    class Meta:
        verbose_name = "Orden de Compra"
        verbose_name_plural = "Órdenes de Compra"
        ordering = ['-fecha_orden']

    def __str__(self):
        return f"OC {self.numero_orden} - {self.proveedor.nombre_empresa}"

    def clean(self):
        """Validación personalizada"""
        if self.proveedor.estado != 'ACTIVO':
            raise ValidationError("No se puede crear una orden de compra con un proveedor inactivo.")