from django import forms
from django.core.exceptions import ValidationError
import re
from .models import Proveedor, ContactoProveedor, EvaluacionProveedor, OrdenCompra

class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = [
            'nombre_empresa', 'rut_empresa', 'email', 'telefono', 
            'telefono_alternativo', 'direccion', 'ciudad', 'region',
            'estado', 'condiciones_pago', 'dias_credito', 'monto_credito',
            'observaciones'
        ]
        widgets = {
            'nombre_empresa': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Distribuidora Supreme'}),
            'rut_empresa': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'XX.XXX.XXX-X'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'contacto@empresa.cl'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+56912345678'}),
            'telefono_alternativo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+56987654321'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Calle Principal 456'}),
            'ciudad': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Santiago'}),
            'region': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Metropolitana'}),
            'estado': forms.Select(attrs={'class': 'form-control'}),
            'condiciones_pago': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '30 días'}),
            'dias_credito': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '30', 'min': '0'}),
            'monto_credito': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '5000000', 'min': '0'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def clean_nombre_empresa(self):
        nombre = self.cleaned_data.get('nombre_empresa')
        if len(nombre) < 3:
            raise ValidationError('El nombre de la empresa debe tener al menos 3 caracteres.')
        return nombre

    def clean_rut_empresa(self):
        rut = self.cleaned_data.get('rut_empresa')
        # Validar formato básico de RUT chileno
        if not re.match(r'^\d{1,2}\.\d{3}\.\d{3}[-][0-9kK]{1}$', rut):
            raise ValidationError('Formato de RUT inválido. Use: XX.XXX.XXX-X')
        
        # Validar que no esté duplicado (excepto si estamos editando)
        qs = Proveedor.objects.filter(rut_empresa=rut, deleted_at__isnull=True)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError('Ya existe un proveedor con este RUT.')
        
        return rut

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Validar que no esté duplicado
        qs = Proveedor.objects.filter(email=email, deleted_at__isnull=True)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError('Ya existe un proveedor con este email.')
        return email

    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        # Limpiar y validar teléfono
        numeros = re.sub(r'\D', '', telefono)
        if len(numeros) < 8:
            raise ValidationError('El teléfono debe tener al menos 8 dígitos.')
        return telefono

    def clean(self):
        cleaned_data = super().clean()
        dias_credito = cleaned_data.get('dias_credito')
        condiciones_pago = cleaned_data.get('condiciones_pago')
        
        # Si hay días de crédito, debe haber condiciones de pago
        if dias_credito and dias_credito > 0 and not condiciones_pago:
            raise ValidationError('Debe especificar condiciones de pago si hay días de crédito.')
        
        return cleaned_data


class ContactoProveedorForm(forms.ModelForm):
    class Meta:
        model = ContactoProveedor
        fields = ['nombre', 'apellido', 'cargo', 'email', 'telefono', 'disponible_para']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Juan'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pérez'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Gerente Comercial'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'juan.perez@empresa.cl'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+56912345678'}),
            'disponible_para': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ventas, Cotizaciones'}),
        }

    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        numeros = re.sub(r'\D', '', telefono)
        if len(numeros) < 8:
            raise ValidationError('El teléfono debe tener al menos 8 dígitos.')
        return telefono


class EvaluacionProveedorForm(forms.ModelForm):
    class Meta:
        model = EvaluacionProveedor
        fields = [
            'calidad_producto', 'cumplimiento_entrega',
            'servicio_atencion', 'competitividad_precio', 'comentarios'
        ]
        widgets = {
            'calidad_producto': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5, 'required': True}),
            'cumplimiento_entrega': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5, 'required': True}),
            'servicio_atencion': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5, 'required': True}),
            'competitividad_precio': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5, 'required': True}),
            'comentarios': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def clean_calidad_producto(self):
        valor = self.cleaned_data.get('calidad_producto')
        if valor < 1 or valor > 5:
            raise ValidationError('La calificación debe estar entre 1 y 5.')
        return valor

    def clean_cumplimiento_entrega(self):
        valor = self.cleaned_data.get('cumplimiento_entrega')
        if valor < 1 or valor > 5:
            raise ValidationError('La calificación debe estar entre 1 y 5.')
        return valor

    def clean_servicio_atencion(self):
        valor = self.cleaned_data.get('servicio_atencion')
        if valor < 1 or valor > 5:
            raise ValidationError('La calificación debe estar entre 1 y 5.')
        return valor

    def clean_competitividad_precio(self):
        valor = self.cleaned_data.get('competitividad_precio')
        if valor < 1 or valor > 5:
            raise ValidationError('La calificación debe estar entre 1 y 5.')
        return valor


class OrdenCompraForm(forms.ModelForm):
    class Meta:
        model = OrdenCompra
        fields = [
            'proveedor', 'numero_orden', 'fecha_entrega_esperada',
            'monto_total', 'estado', 'observaciones'
        ]
        widgets = {
            'proveedor': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'numero_orden': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'OC-2024-001', 'required': True}),
            'fecha_entrega_esperada': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'required': True}),
            'monto_total': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1500000', 'min': '0', 'step': '1', 'required': True}),
            'estado': forms.Select(attrs={'class': 'form-control'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo proveedores activos
        self.fields['proveedor'].queryset = Proveedor.objects.filter(
            estado='ACTIVO',
            deleted_at__isnull=True
        )

    def clean_numero_orden(self):
        numero = self.cleaned_data.get('numero_orden')
        # Validar que no esté duplicado
        qs = OrdenCompra.objects.filter(numero_orden=numero, deleted_at__isnull=True)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError('Ya existe una orden con este número.')
        return numero

    def clean_monto_total(self):
        monto = self.cleaned_data.get('monto_total')
        if monto <= 0:
            raise ValidationError('El monto debe ser mayor a 0.')
        return monto

    def clean(self):
        cleaned_data = super().clean()
        proveedor = cleaned_data.get('proveedor')
        
        # Validar que el proveedor esté activo
        if proveedor and proveedor.estado != 'ACTIVO':
            raise ValidationError('No se puede crear una orden con un proveedor inactivo.')
        
        return cleaned_data