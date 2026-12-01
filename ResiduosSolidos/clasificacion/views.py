
import os
import json
import logging
import threading
import xml.etree.ElementTree as ET
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import cv2
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render, redirect
from django.utils._os import safe_join
from django.views.decorators.http import require_POST
from PIL import Image, UnidentifiedImageError
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

from .models import RegistroResiduo
from .valor import TARIFA_REFERENCIAL_BS_KG, valor_referencial
from .utils_ia import ConectorIAGlobal, ContextoAnalizador, ParseoEstrictoRegEx

# ── NUEVO: importar el procesador OpenCV ─────────────────────────────
from .procesador_opencv import ProcesadorOpenCV, contar_y_resumir

# Singleton de la librería IA (igual que el original)
logger = logging.getLogger(__name__)
ia_core    = ConectorIAGlobal()
# Instancia global del procesador (una sola vez en memoria)
procesador = ProcesadorOpenCV(str(settings.MEDIA_ROOT / 'recortes_temp'))


# ══════════════════════════════════════════════════════════════════════
# HILO DE PERSISTENCIA EN SEGUNDO PLANO — igual que el original
# ══════════════════════════════════════════════════════════════════════
def tarea_persistencia_background(datos_residuo, status_operacion):
    """Escribe archivos en disco sin congelar ni ralentizar la web."""
    logs = settings.MEDIA_ROOT / 'logs'
    logs.mkdir(parents=True, exist_ok=True)

    with open(logs / 'operaciones_ia.log', 'a', encoding='utf-8') as f:
        f.write(
            f"[{datetime.now()}] STATUS: {status_operacion} | "
            f"Identificado: {datos_residuo.get('objeto')}\n"
        )

    json_path = logs / 'historial_diario.json'
    historial = []
    if os.path.exists(json_path):
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                historial = json.load(f)
        except Exception:
            pass

    historial.append({
        "timestamp": str(datetime.now()),
        "objeto":    datos_residuo.get('objeto'),
        "categoria": datos_residuo.get('categoria'),
        "certeza":   datos_residuo.get('certeza'),
    })
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(historial, f, ensure_ascii=False, indent=4)

    root = ET.Element("ConfiguracionIA")
    ET.SubElement(root, "UltimaConexion").text = str(datetime.now())
    ET.SubElement(root, "UltimoEstatus").text  = status_operacion
    ET.SubElement(root, "MotorVersion").text   = "OpenCV_MultiObjeto_v5"
    ET.ElementTree(root).write(
        logs / 'api_status.xml',
        encoding='utf-8', xml_declaration=True
    )


# ══════════════════════════════════════════════════════════════════════
# VISTAS
# ══════════════════════════════════════════════════════════════════════
@login_required
def dashboard_clasificador(request):
    return render(request, 'clasificacion/dashboard.html')


@login_required
@require_POST
def procesar_clasificacion(request):

    archivo = request.FILES.get('imagen_residuo') or request.FILES.get('video_residuo')
    if not archivo:
        messages.error(request, 'Selecciona una foto o un video para analizar.')
        return redirect('dashboard_clasificador')

    es_video = archivo.name.lower().endswith(
        ('.mp4', '.avi', '.mov', '.mkv', '.mpeg'))

    # ── CASO A: IMAGEN ────────────────────────────────────────────────
    if not es_video:
        try:
            with Image.open(archivo) as imagen:
                if imagen.format not in ('JPEG', 'PNG', 'WEBP'):
                    raise ValueError('Formato de imagen no admitido.')
                imagen.verify()
        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
            messages.error(request, 'Selecciona una imagen JPG, PNG o WebP válida.')
            return redirect('dashboard_clasificador')
        archivo.seek(0)

        # 1. Crear registro temporal en BD
        registro = RegistroResiduo.objects.create(
            usuario                 = request.user,
            imagen                  = archivo,
            objeto_detectado        = "Procesando con OpenCV...",
            categoria               = "NO_RECICLABLE",
            porcentaje_certeza      = 0.0,
            razon_tecnica           = "Detectando objetos...",
            tratamiento_recomendado = "En cola...",
        )

        # 2. OpenCV detecta todos los objetos en la imagen
        objetos = procesador.detectar_objetos(registro.imagen.path)

        # 3. Clasificar cada objeto con la IA
        if len(objetos) == 1:
            # Un solo objeto → flujo directo sin hilos extra
            clasificaciones = [_clasificar_un_objeto(objetos[0])]
        else:
            # Múltiples objetos → clasificar en paralelo con ThreadPool
            clasificaciones = _clasificar_en_paralelo(objetos)

        # 4. Contar objetos iguales y generar resumen con Regex
        resumen = contar_y_resumir(clasificaciones)

        # 5. Generar imagen anotada con los rectángulos dibujados
        ruta_anotada = procesador.dibujar_detecciones(
            registro.imagen.path, objetos, clasificaciones)

        # 6. Guardar imagen anotada en el campo imagen_anotada del modelo
        if ruta_anotada != registro.imagen.path and os.path.exists(ruta_anotada):
            with open(ruta_anotada, 'rb') as f:
                nombre_anotada = f"anotada_{registro.pk}.jpg"
                registro.imagen_anotada.save(
                    nombre_anotada, ContentFile(f.read()), save=False)
            Path(ruta_anotada).unlink(missing_ok=True)

        if clasificaciones:
            cls_principal = next((dato for dato in clasificaciones if dato['certeza'] > 0), clasificaciones[0])
        else:
            cls_principal = _clasificar_imagen(registro.imagen.path)

        # 8. Guardar todo en la BD
        registro.objeto_detectado        = cls_principal.get('objeto', 'Objeto no identificado')
        registro.categoria               = cls_principal.get('categoria', 'NO_RECICLABLE').upper()
        registro.porcentaje_certeza      = float(cls_principal.get('certeza', 75.0))
        registro.razon_tecnica           = cls_principal.get('razon', '')
        registro.tratamiento_recomendado = cls_principal.get('tratamiento', '')
        # ── Campos nuevos ──────────────────────────────────────────
        registro.resumen_objetos          = resumen['resumen_texto']
        registro.total_objetos_detectados = resumen['total_objetos']
        registro.detalle_objetos_json     = json.dumps(clasificaciones, ensure_ascii=False)
        registro.save()

        # 9. Limpiar recortes temporales en hilo separado
        threading.Thread(
            target=procesador.limpiar, args=(objetos,), daemon=True
        ).start()

        # 10. Log en segundo plano (igual que el original)
        threading.Thread(
            target=tarea_persistencia_background,
            args=(cls_principal, f"MULTI_OBJETO_{len(objetos)}"),
            daemon=True
        ).start()

        return redirect('detalle_resultado', pk=registro.pk)

    # ── CASO B: VIDEO — igual que el original ─────────────────────────
    else:
        ruta_temporal    = default_storage.save(
            f"temporales/{archivo.name}", ContentFile(archivo.read()))
        ruta_absoluta    = default_storage.path(ruta_temporal)
        ultimo_pk        = None
        cap              = None

        try:
            cap = cv2.VideoCapture(ruta_absoluta)
            fps = cap.get(cv2.CAP_PROP_FPS) or 30
            intervalo    = max(1, int(fps * 3))
            contador     = 0
            procesados   = 0

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                if contador % intervalo == 0:
                    frame_res = cv2.resize(frame, (640, 480),
                                           interpolation=cv2.INTER_AREA)
                    ok, enc = cv2.imencode(
                        '.jpg', frame_res, [cv2.IMWRITE_JPEG_QUALITY, 85])

                    if ok:
                        nombre     = f"frame_{procesados}_{archivo.name}.jpg"
                        contenido  = ContentFile(enc.tobytes(), name=nombre)
                        nuevo      = RegistroResiduo.objects.create(
                            usuario                 = request.user,
                            imagen                  = contenido,
                            objeto_detectado        = "Analizando frame de video...",
                            categoria               = "NO_RECICLABLE",
                            porcentaje_certeza      = 0.0,
                            razon_tecnica           = "Procesando...",
                            tratamiento_recomendado = "Procesando...",
                        )
                        analizar_y_guardar_registro(
                            nuevo, nuevo.imagen.path,
                            f"VIDEO_FRAME_{procesados}")
                        ultimo_pk  = nuevo.pk
                        procesados += 1

                contador += 1

        except Exception as e:
            print(f"Error procesando video: {e}")
        finally:
            if cap:
                cap.release()
            if os.path.exists(ruta_absoluta):
                try:
                    os.remove(ruta_absoluta)
                except Exception:
                    pass

        if ultimo_pk:
            return redirect('historial_clasificaciones')
        messages.error(request, 'No pudimos leer el video. Selecciona un archivo compatible.')

    return redirect('dashboard_clasificador')


# ══════════════════════════════════════════════════════════════════════
# FUNCIÓN: clasificar UN objeto con la IA
# ══════════════════════════════════════════════════════════════════════
FORMATO_CLASIFICACION = {
    "type": "json_schema",
    "json_schema": {
        "name": "clasificacion_residuo",
        "schema": {
            "type": "object",
            "properties": {
                "objeto": {"type": "string"},
                "categoria": {
                    "type": "string",
                    "enum": [codigo for codigo, _ in RegistroResiduo.CATEGORIAS_OFICIALES],
                },
                "certeza": {"type": "number", "minimum": 0, "maximum": 100},
                "razon": {"type": "string"},
                "tratamiento": {"type": "string"},
            },
            "required": ["objeto", "categoria", "certeza", "razon", "tratamiento"],
        },
    },
}

PROMPT_CLASIFICACION = (
    "Identifica el residuo principal usando solo las pistas visibles. "
    "Describe el material, la razón de la clasificación y cómo separarlo. "
    "Sugiere una reutilización solo cuando sea apropiada y segura. "
    "Si no puedes identificarlo, usa el nombre Material sin identificar y certeza 0. "
    "Responde en español con los campos solicitados, sin inventar composición, precios ni puntos de entrega."
)


def _clasificar_imagen(ruta_imagen):
    analizador = ContextoAnalizador(ParseoEstrictoRegEx())
    try:
        ia = ia_core.ia
    except RuntimeError:
        logger.warning("Clasificación visual sin GEMINI_API_KEY")
        return {
            **analizador.ejecutar(""),
            "razon": "El servicio de reconocimiento aún no está configurado.",
        }
    resultado = ia.image.ask_image(ruta_imagen, PROMPT_CLASIFICACION, response_format=FORMATO_CLASIFICACION)
    if resultado.get("status") != "success":
        mensaje = resultado.get("message", "")
        codigo = mensaje.removeprefix("Error en visión: ") if mensaje.startswith("Error en visión: ") else ""
        logger.warning("Falló el reconocimiento visual (%s)", codigo if codigo.isidentifier() or codigo.isdigit() else "imagen")
        razon = {
            "429": "El servicio alcanzó su límite temporal. Vuelve a intentar más tarde.",
            "401": "El servidor no pudo autenticar el servicio de reconocimiento.",
            "403": "El servidor no pudo autenticar el servicio de reconocimiento.",
        }.get(codigo, "El servicio de reconocimiento no pudo procesar la imagen.")
        return {**analizador.ejecutar(""), "razon": razon}
    return analizador.ejecutar(resultado.get("data"))


def _clasificar_un_objeto(obj):
    return _clasificar_imagen(obj.ruta_recorte)


# ══════════════════════════════════════════════════════════════════════
# FUNCIÓN: clasificar MÚLTIPLES objetos en paralelo con hilos
# ══════════════════════════════════════════════════════════════════════
def _clasificar_en_paralelo(objetos: list) -> list:
    """
    Clasifica cada recorte en un hilo separado (ThreadPoolExecutor).
    Reduce el tiempo cuando hay varios objetos en la imagen.
    """
    resultados = [None] * len(objetos)

    def tarea(indice, obj):
        datos = _clasificar_un_objeto(obj)
        return indice, datos

    # Máximo 4 hilos simultáneos para no saturar la API
    with ThreadPoolExecutor(max_workers=4) as executor:
        futuros = {
            executor.submit(tarea, i, obj): i
            for i, obj in enumerate(objetos)
        }
        for futuro in as_completed(futuros):
            indice, datos = futuro.result()
            resultados[indice] = datos

    return resultados


# ══════════════════════════════════════════════════════════════════════
# FUNCIÓN AUXILIAR: análisis simple para videos (igual que el original)
# ══════════════════════════════════════════════════════════════════════
def analizar_y_guardar_registro(registro, ruta_imagen, origen_tag):
    """Llama a la IA y guarda el resultado. Usada en el procesamiento de video."""
    datos = _clasificar_imagen(ruta_imagen)

    registro.objeto_detectado       = datos.get('objeto', 'Objeto No Identificado')
    registro.categoria               = datos.get('categoria', 'NO_RECICLABLE').upper().strip()
    registro.porcentaje_certeza      = float(datos.get('certeza', 75.0))
    registro.razon_tecnica           = datos.get('razon', 'Sin descripción técnica.')
    registro.tratamiento_recomendado = datos.get('tratamiento', 'Regulaciones generales.')
    registro.save()

    threading.Thread(
        target=tarea_persistencia_background,
        args=(datos, f"PROCESSED_VIA_{origen_tag}"),
        daemon=True
    ).start()


# ══════════════════════════════════════════════════════════════════════
# VISTAS DE DETALLE E HISTORIAL — iguales al original
# ══════════════════════════════════════════════════════════════════════
def registros_visibles(usuario):
    registros = RegistroResiduo.objects.all()
    return registros if usuario.es_administrador else registros.filter(usuario=usuario)


@login_required
def archivo_residuo(request, pk, tipo):
    residuo = get_object_or_404(registros_visibles(request.user), pk=pk)
    campos = {'original': residuo.imagen, 'anotada': residuo.imagen_anotada}
    archivo = campos.get(tipo)
    if not archivo:
        raise Http404
    try:
        stream = archivo.open('rb')
    except FileNotFoundError:
        try:
            stream = open(safe_join(settings.BASE_DIR, archivo.name), 'rb')
        except FileNotFoundError as error:
            raise Http404 from error
    return FileResponse(stream, filename=Path(archivo.name).name)


@login_required
def detalle_resultado(request, pk):
    residuo = get_object_or_404(registros_visibles(request.user), pk=pk)
    return render(request, 'clasificacion/resultado.html', {
        'residuo': residuo,
        'valor_referencial': valor_referencial(residuo),
        'tarifa_referencial': TARIFA_REFERENCIAL_BS_KG,
    })


@login_required
def historial_clasificaciones(request):
    historial = registros_visibles(request.user).order_by('-id')
    return render(request, 'clasificacion/historial.html', {'historial': historial})
