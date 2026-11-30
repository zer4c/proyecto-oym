from django.db.models import Sum
from django.shortcuts import redirect, render

from clasificacion.models import RegistroResiduo
from contabilidad.models import BalanceFinanciero
from contabilidad.views import actualizar_balances
from usuarios.permisos import administrador_requerido

from .models import AuditoriaAmbientalConsolidada


@administrador_requerido
def panel_auditoria_puro(request):
    """Motor de Consolidación de Datos (Cruza M1 y M3)"""
    if request.method == 'POST':
        actualizar_balances()
    total_items = RegistroResiduo.objects.count()
    ingresos = BalanceFinanciero.objects.aggregate(total=Sum('ingreso_bs'))['total'] or 0.00
    egresos = BalanceFinanciero.objects.aggregate(total=Sum('egreso_bs'))['total'] or 0.00
    neto = BalanceFinanciero.objects.aggregate(total=Sum('balance_neto_bs'))['total'] or 0.00
    co2 = BalanceFinanciero.objects.aggregate(total=Sum('co2_ahorrado_kg'))['total'] or 0.0

    if request.method == 'POST' and total_items > 0:
        AuditoriaAmbientalConsolidada.objects.create(
            total_residuos_procesados=total_items,
            total_ingresos_bs=ingresos,
            total_egresos_bs=egresos,
            balance_neto_bs=neto,
            co2_mitigado_total_kg=co2
        )
        
        return redirect('auditoria')

    historico = AuditoriaAmbientalConsolidada.objects.order_by('-fecha_auditoria')[:10]
    
    context = {
        'total_items': total_items, 'ingresos': ingresos, 'egresos': egresos,
        'neto': neto, 'co2': co2, 'historico': historico
    }
    return render(request, 'auditoria/panel.html', context)