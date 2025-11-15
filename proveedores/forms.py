from django import forms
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
            'nombre_empresa': forms.TextInput(attrs={'class': 'form-control'}),
            'rut_empresa': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono_alternativo': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'ciudad': forms.TextInput(attrs={'class': 'form-control'}),
            'region': forms.TextInput(attrs={'class': 'form-control'}),
            'estado': forms.Select(attrs={'class': 'form-control'}),
            'condiciones_pago': forms.TextInput(attrs={'class': 'form-control'}),
            'dias_credito': forms.NumberInput(attrs={'class': 'form-control'}),
            'monto_credito': forms.NumberInput(attrs={'class': 'form-control'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

class ContactoProveedorForm(forms.ModelForm):
    class Meta:
        model = ContactoProveedor
        fields = ['nombre', 'apellido', 'cargo', 'email', 'telefono', 'disponible_para']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'disponible_para': forms.TextInput(attrs={'class': 'form-control'}),
        }

class EvaluacionProveedorForm(forms.ModelForm):
    class Meta:
        model = EvaluacionProveedor
        fields = [
            'calidad_producto', 'cumplimiento_entrega',
            'servicio_atencion', 'competitividad_precio', 'comentarios'
        ]
        widgets = {
            'calidad_producto': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5}),
            'cumplimiento_entrega': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5}),
            'servicio_atencion': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5}),
            'competitividad_precio': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5}),
            'comentarios': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

class OrdenCompraForm(forms.ModelForm):
    class Meta:
        model = OrdenCompra
        fields = [
            'proveedor', 'numero_orden', 'fecha_entrega_esperada',
            'monto_total', 'estado', 'observaciones'
        ]
        widgets = {
            'proveedor': forms.Select(attrs={'class': 'form-control'}),
            'numero_orden': forms.TextInput(attrs={'class': 'form-control'}),
            'fecha_entrega_esperada': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'monto_total': forms.NumberInput(attrs={'class': 'form-control'}),
            'estado': forms.Select(attrs={'class': 'form-control'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['proveedor'].queryset = Proveedor.objects.filter(
            estado='ACTIVO',
            deleted_at__isnull=True
        )