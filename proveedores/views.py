# proveedores/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.utils import timezone
from .models import (
    Proveedor, ContactoProveedor, EvaluacionProveedor, 
    OrdenCompra, CalidadProducto, CategoriaInsumo
)
from .forms import (
    ProveedorForm, ContactoProveedorForm, EvaluacionProveedorForm,
    OrdenCompraForm
)

# ==================== DASHBOARD ====================

@login_required
def dashboard(request):
    """Dashboard principal con estadísticas"""
    total_proveedores = Proveedor.objects.filter(deleted_at__isnull=True).count()
    proveedores_activos = Proveedor.objects.filter(estado='ACTIVO', deleted_at__isnull=True).count()
    ordenes_pendientes = OrdenCompra.objects.filter(estado='PENDIENTE', deleted_at__isnull=True).count()
    
    # Últimas evaluaciones
    ultimas_evaluaciones = EvaluacionProveedor.objects.filter(
        deleted_at__isnull=True
    ).select_related('proveedor').order_by('-fecha_evaluacion')[:5]
    
    # Proveedores con mejor calificación
    mejores_proveedores = Proveedor.objects.filter(
        deleted_at__isnull=True
    ).annotate(
        promedio=Avg('evaluaciones__puntaje_total')
    ).order_by('-promedio')[:5]
    
    context = {
        'total_proveedores': total_proveedores,
        'proveedores_activos': proveedores_activos,
        'ordenes_pendientes': ordenes_pendientes,
        'ultimas_evaluaciones': ultimas_evaluaciones,
        'mejores_proveedores': mejores_proveedores,
    }
    return render(request, 'proveedores/dashboard.html', context)


# ==================== PROVEEDORES ====================

@login_required
def lista_proveedores(request):
    """Lista de proveedores con búsqueda y filtros"""
    proveedores = Proveedor.objects.filter(deleted_at__isnull=True)
    
    # Búsqueda
    search = request.GET.get('search', '')
    if search:
        proveedores = proveedores.filter(
            Q(nombre_empresa__icontains=search) |
            Q(rut_empresa__icontains=search) |
            Q(email__icontains=search)
        )
    
    # Filtro por estado
    estado = request.GET.get('estado', '')
    if estado:
        proveedores = proveedores.filter(estado=estado)
    
    # Filtro por región
    region = request.GET.get('region', '')
    if region:
        proveedores = proveedores.filter(region=region)
    
    # Ordenar
    proveedores = proveedores.order_by('nombre_empresa')
    
    context = {
        'proveedores': proveedores,
        'search': search,
        'estado': estado,
        'region': region,
    }
    return render(request, 'proveedores/lista_proveedores.html', context)


@login_required
def crear_proveedor(request):
    """Crear nuevo proveedor"""
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            try:
                proveedor = form.save()
                messages.success(
                    request, 
                    f'✓ Proveedor "{proveedor.nombre_empresa}" creado exitosamente.'
                )
                return redirect('detalle_proveedor', pk=proveedor.pk)
            except Exception as e:
                messages.error(request, f'Error al guardar el proveedor: {str(e)}')
        else:
            # Mostrar errores específicos
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, f'{error}')
                    else:
                        field_name = form.fields[field].label or field
                        messages.error(request, f'{field_name}: {error}')
    else:
        form = ProveedorForm()
    
    return render(request, 'proveedores/form_proveedor.html', {
        'form': form,
        'titulo': 'Registrar Nuevo Proveedor',
        'accion': 'Crear'
    })


@login_required
def editar_proveedor(request, pk):
    """Editar proveedor existente"""
    proveedor = get_object_or_404(Proveedor, pk=pk, deleted_at__isnull=True)
    
    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            try:
                form.save()
                messages.success(
                    request, 
                    f'✓ Proveedor "{proveedor.nombre_empresa}" actualizado exitosamente.'
                )
                return redirect('detalle_proveedor', pk=proveedor.pk)
            except Exception as e:
                messages.error(request, f'Error al actualizar: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, f'{error}')
                    else:
                        field_name = form.fields[field].label or field
                        messages.error(request, f'{field_name}: {error}')
    else:
        form = ProveedorForm(instance=proveedor)
    
    return render(request, 'proveedores/form_proveedor.html', {
        'form': form,
        'titulo': f'Editar Proveedor: {proveedor.nombre_empresa}',
        'accion': 'Actualizar',
        'proveedor': proveedor
    })


@login_required
def detalle_proveedor(request, pk):
    """Detalle de proveedor con evaluaciones y contactos"""
    proveedor = get_object_or_404(Proveedor, pk=pk, deleted_at__isnull=True)
    
    # Obtener contactos
    contactos = proveedor.contactos.filter(deleted_at__isnull=True)
    
    # Obtener evaluaciones del proveedor
    evaluaciones = proveedor.evaluaciones.filter(deleted_at__isnull=True).order_by('-fecha_evaluacion')[:10]
    
    # Calcular promedio de evaluaciones
    promedio_evaluaciones = proveedor.evaluaciones.filter(
        deleted_at__isnull=True
    ).aggregate(Avg('puntaje_total'))['puntaje_total__avg']
    
    # Obtener órdenes del proveedor
    ordenes = proveedor.ordenes.filter(deleted_at__isnull=True).order_by('-fecha_orden')[:10]
    
    context = {
        'proveedor': proveedor,
        'contactos': contactos,
        'evaluaciones': evaluaciones,
        'promedio_evaluaciones': promedio_evaluaciones,
        'total_evaluaciones': proveedor.evaluaciones.filter(deleted_at__isnull=True).count(),
        'ordenes': ordenes,
        'total_ordenes': proveedor.ordenes.filter(deleted_at__isnull=True).count(),
    }
    return render(request, 'proveedores/detalle_proveedor.html', context)


@login_required
def eliminar_proveedor(request, pk):
    """Eliminación lógica de proveedor"""
    proveedor = get_object_or_404(Proveedor, pk=pk, deleted_at__isnull=True)
    
    if request.method == 'POST':
        try:
            nombre = proveedor.nombre_empresa
            proveedor.soft_delete()
            messages.success(request, f'✓ Proveedor "{nombre}" eliminado exitosamente.')
            return redirect('lista_proveedores')
        except Exception as e:
            messages.error(request, f'Error al eliminar: {str(e)}')
            return redirect('detalle_proveedor', pk=pk)
    
    return render(request, 'proveedores/confirmar_eliminar.html', {
        'objeto': proveedor,
        'tipo': 'proveedor',
        'nombre': proveedor.nombre_empresa
    })


# ==================== CONTACTOS ====================

@login_required
def crear_contacto(request, proveedor_pk):
    """Crear contacto para un proveedor"""
    proveedor = get_object_or_404(Proveedor, pk=proveedor_pk, deleted_at__isnull=True)
    
    if request.method == 'POST':
        form = ContactoProveedorForm(request.POST)
        if form.is_valid():
            try:
                contacto = form.save(commit=False)
                contacto.proveedor = proveedor
                contacto.save()
                messages.success(
                    request, 
                    f'✓ Contacto "{contacto.nombre} {contacto.apellido}" agregado exitosamente.'
                )
                return redirect('detalle_proveedor', pk=proveedor.pk)
            except Exception as e:
                messages.error(request, f'Error al guardar: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{error}')
    else:
        form = ContactoProveedorForm()
    
    return render(request, 'proveedores/form_contacto.html', {
        'form': form,
        'proveedor': proveedor,
        'titulo': f'Agregar Contacto - {proveedor.nombre_empresa}',
        'accion': 'Crear'
    })


@login_required
def editar_contacto(request, pk):
    """Editar contacto existente"""
    contacto = get_object_or_404(ContactoProveedor, pk=pk, deleted_at__isnull=True)
    
    if request.method == 'POST':
        form = ContactoProveedorForm(request.POST, instance=contacto)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, f'✓ Contacto actualizado exitosamente.')
                return redirect('detalle_proveedor', pk=contacto.proveedor.pk)
            except Exception as e:
                messages.error(request, f'Error al actualizar: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{error}')
    else:
        form = ContactoProveedorForm(instance=contacto)
    
    return render(request, 'proveedores/form_contacto.html', {
        'form': form,
        'proveedor': contacto.proveedor,
        'titulo': f'Editar Contacto: {contacto.nombre} {contacto.apellido}',
        'accion': 'Actualizar',
        'contacto': contacto
    })


# ==================== EVALUACIONES ====================

@login_required
def crear_evaluacion(request, proveedor_pk):
    """Crear evaluación para un proveedor"""
    proveedor = get_object_or_404(Proveedor, pk=proveedor_pk, deleted_at__isnull=True)
    
    if request.method == 'POST':
        form = EvaluacionProveedorForm(request.POST)
        if form.is_valid():
            try:
                evaluacion = form.save(commit=False)
                evaluacion.proveedor = proveedor
                evaluacion.evaluador = request.user.username
                evaluacion.save()
                messages.success(
                    request, 
                    f'✓ Evaluación registrada exitosamente. Puntaje: {evaluacion.puntaje_total}/5.0'
                )
                return redirect('detalle_proveedor', pk=proveedor.pk)
            except Exception as e:
                messages.error(request, f'Error al guardar evaluación: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, f'{error}')
                    else:
                        field_name = form.fields[field].label or field
                        messages.error(request, f'{field_name}: {error}')
    else:
        form = EvaluacionProveedorForm()
    
    return render(request, 'proveedores/form_evaluacion.html', {
        'form': form,
        'proveedor': proveedor,
        'titulo': f'Evaluar Proveedor - {proveedor.nombre_empresa}'
    })


@login_required
def lista_evaluaciones(request):
    """Lista de todas las evaluaciones"""
    evaluaciones = EvaluacionProveedor.objects.filter(
        deleted_at__isnull=True
    ).select_related('proveedor').order_by('-fecha_evaluacion')
    
    # Filtro por proveedor
    proveedor_id = request.GET.get('proveedor', '')
    if proveedor_id:
        evaluaciones = evaluaciones.filter(proveedor_id=proveedor_id)
    
    # Filtro por puntaje
    puntaje_min = request.GET.get('puntaje_min', '')
    if puntaje_min:
        evaluaciones = evaluaciones.filter(puntaje_total__gte=puntaje_min)
    
    proveedores_list = Proveedor.objects.filter(
        deleted_at__isnull=True
    ).order_by('nombre_empresa')
    
    context = {
        'evaluaciones': evaluaciones,
        'proveedores_list': proveedores_list,
        'proveedor_id': proveedor_id,
        'puntaje_min': puntaje_min,
    }
    return render(request, 'proveedores/lista_evaluaciones.html', context)


# ==================== ÓRDENES DE COMPRA ====================

@login_required
def lista_ordenes(request):
    """Lista de órdenes de compra"""
    ordenes = OrdenCompra.objects.filter(
        deleted_at__isnull=True
    ).select_related('proveedor').order_by('-fecha_orden')
    
    # Filtro por estado
    estado = request.GET.get('estado', '')
    if estado:
        ordenes = ordenes.filter(estado=estado)
    
    # Filtro por proveedor
    proveedor_id = request.GET.get('proveedor', '')
    if proveedor_id:
        ordenes = ordenes.filter(proveedor_id=proveedor_id)
    
    proveedores = Proveedor.objects.filter(
        estado='ACTIVO', 
        deleted_at__isnull=True
    ).order_by('nombre_empresa')
    
    context = {
        'ordenes': ordenes,
        'proveedores': proveedores,
        'estado': estado,
        'proveedor_id': proveedor_id,
    }
    return render(request, 'proveedores/lista_ordenes.html', context)


@login_required
def crear_orden(request):
    """Crear nueva orden de compra"""
    if request.method == 'POST':
        form = OrdenCompraForm(request.POST)
        if form.is_valid():
            try:
                orden = form.save(commit=False)
                orden.aprobador = request.user.username
                orden.save()
                messages.success(
                    request, 
                    f'✓ Orden de compra "{orden.numero_orden}" creada exitosamente.'
                )
                return redirect('detalle_orden', pk=orden.pk)
            except Exception as e:
                messages.error(request, f'Error al guardar orden: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, f'{error}')
                    else:
                        field_name = form.fields[field].label or field
                        messages.error(request, f'{field_name}: {error}')
    else:
        form = OrdenCompraForm()
    
    return render(request, 'proveedores/form_orden.html', {
        'form': form,
        'titulo': 'Crear Nueva Orden de Compra',
        'accion': 'Crear'
    })


@login_required
def detalle_orden(request, pk):
    """Detalle de orden de compra"""
    orden = get_object_or_404(OrdenCompra, pk=pk, deleted_at__isnull=True)
    
    # Verificar permisos
    puede_modificar = (
        request.user.is_superuser or 
        request.user.groups.filter(name='Administradores').exists() or
        orden.aprobador == request.user.username
    )
    
    context = {
        'orden': orden,
        'puede_modificar': puede_modificar,
    }
    return render(request, 'proveedores/detalle_orden.html', context)


@login_required
def cambiar_estado_orden(request, pk, nuevo_estado):
    """Cambiar estado de una orden de compra"""
    orden = get_object_or_404(OrdenCompra, pk=pk, deleted_at__isnull=True)
    
    estados_validos = ['PENDIENTE', 'APROBADA', 'RECHAZADA', 'COMPLETADA']
    
    if nuevo_estado in estados_validos:
        try:
            orden.estado = nuevo_estado
            if nuevo_estado in ['APROBADA', 'RECHAZADA']:
                orden.aprobador = request.user.username
            orden.save()
            messages.success(
                request, 
                f'✓ Orden "{orden.numero_orden}" cambiada a estado: {orden.get_estado_display()}'
            )
        except Exception as e:
            messages.error(request, f'Error al cambiar estado: {str(e)}')
    else:
        messages.error(request, f'Estado "{nuevo_estado}" no válido.')
    
    return redirect('detalle_orden', pk=orden.pk)