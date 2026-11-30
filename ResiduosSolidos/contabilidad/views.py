from decimal import Decimal

from django.db.models import Sum
from django.shortcuts import render

from clasificacion.models import RegistroResiduo
from clasificacion.valor import TARIFA_REFERENCIAL_BS_KG
from usuarios.permisos import administrador_requerido

from .models import BalanceFinanciero

def actualizar_balances():
    residuos_pendientes = RegistroResiduo.objects.filter(impacto_economico__isnull=True, porcentaje_certeza__gt=0)
    for residuo in residuos_pendientes:
        peso = residuo.peso_estimado_kg
        aprovechable = residuo.categoria in ('RECICLABLE', 'APROVECHABLE')
        ingreso = peso * TARIFA_REFERENCIAL_BS_KG if aprovechable else Decimal('0.00')
        egreso = Decimal('0.00') if aprovechable else peso * Decimal('1.80')
        co2 = float(peso) * (1.2 if aprovechable else -0.4)
        BalanceFinanciero.objects.get_or_create(
            residuo=residuo,
            defaults={
                'ingreso_bs': ingreso,
                'egreso_bs': egreso,
                'balance_neto_bs': ingreso - egreso,
                'co2_ahorrado_kg': co2,
            },
        )


@administrador_requerido
def panel_contabilidad_ambiental(request):
    actualizar_balances()
    totales = BalanceFinanciero.objects.aggregate(
        total_ingresos=Sum('ingreso_bs'),
        total_egresos=Sum('egreso_bs'),
        total_neto=Sum('balance_neto_bs'),
        total_co2=Sum('co2_ahorrado_kg')
    )

    historial_completo = BalanceFinanciero.objects.select_related('residuo').order_by('-fecha_calculo')[:10]

    context = {
        'total_ingresos': totales['total_ingresos'] or 0.00,
        'total_egresos': totales['total_egresos'] or 0.00,
        'total_neto': totales['total_neto'] or 0.00,
        'total_co2': totales['total_co2'] or 0.0,
        'historial_completo': historial_completo
    }
    
    return render(request, 'contabilidad/reporte.html', context)