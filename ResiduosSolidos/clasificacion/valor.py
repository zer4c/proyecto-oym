from decimal import Decimal

TARIFA_REFERENCIAL_BS_KG = Decimal('3.50')


def valor_referencial(residuo):
    if residuo.porcentaje_certeza <= 0:
        return None
    if residuo.categoria in ('RECICLABLE', 'APROVECHABLE'):
        return residuo.peso_estimado_kg * TARIFA_REFERENCIAL_BS_KG
    return None
