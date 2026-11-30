import logging
import re

from django.contrib import messages
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from auditoria.models import AuditoriaAmbientalConsolidada
from clasificacion.utils_ia import ConectorIAGlobal
from usuarios.permisos import administrador_requerido

from .models import ReporteEjecutivoPDF
from .pdf import construir_pdf

logger = logging.getLogger(__name__)
ia_core = ConectorIAGlobal()


def conclusion_para(auditoria):
    resumen = (
        f'La auditoría registró {auditoria.total_residuos_procesados} registros de residuos, '
        f'un balance neto de {auditoria.balance_neto_bs:.2f} Bs. y un impacto estimado de '
        f'{auditoria.co2_mitigado_total_kg:.2f} kg de CO2.'
    )
    try:
        respuesta = ia_core.ia.text.ask(
            f'Redacta en español una breve conclusión para ReciclaEdu. {resumen} '
            'Usa únicamente estos datos, indica que los valores son estimados y evita el marcado Markdown.'
        )
    except RuntimeError:
        return resumen
    return respuesta.get('data') or resumen


@administrador_requerido
def panel_generador_reportes(request):
    auditoria = AuditoriaAmbientalConsolidada.objects.order_by('-fecha_auditoria').first()
    if request.method == 'POST' and auditoria:
        conclusion = conclusion_para(auditoria)
        archivo = None
        try:
            pdf = construir_pdf(auditoria, conclusion)
            archivo = default_storage.save(f'reports/auditoria-{auditoria.pk}.pdf', ContentFile(pdf))
            ReporteEjecutivoPDF.objects.create(
                auditoria_origen=auditoria, conclusion_ia=conclusion, archivo_pdf_path=archivo
            )
        except Exception:
            logger.exception('Error al generar el informe de ReciclaEdu')
            if archivo:
                default_storage.delete(archivo)
            messages.error(request, 'No se pudo generar el PDF. Intenta nuevamente.')
        else:
            messages.success(request, 'El informe PDF está listo para descargar.')
        return redirect('reportes')

    reportes = ReporteEjecutivoPDF.objects.select_related('auditoria_origen').order_by('-fecha_pdf')[:10]
    return render(request, 'reportes/generador.html', {
        'ultima_auditoria': auditoria,
        'lista_pdfs': [(reporte, pdf_disponible(reporte)) for reporte in reportes],
    })


def pdf_disponible(reporte):
    ruta = reporte.archivo_pdf_path
    return bool(re.fullmatch(r'reports/[\w-]+\.pdf', ruta) and default_storage.exists(ruta))


@administrador_requerido
def descargar_reporte(request, pk):
    reporte = get_object_or_404(ReporteEjecutivoPDF, pk=pk)
    if not pdf_disponible(reporte):
        raise Http404
    try:
        archivo = default_storage.open(reporte.archivo_pdf_path, 'rb')
    except FileNotFoundError as error:
        raise Http404 from error
    return FileResponse(archivo, as_attachment=True, filename=f'ReciclaEdu-informe-{pk}.pdf')
