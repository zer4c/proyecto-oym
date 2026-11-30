import os
import json
import base64
import numpy as np
import cv2  # 📹 OPENCV NATIVO PARA EL ANÁLISIS DE FOTOGRAMAS EN VIVO
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.urls import reverse
from django.http import JsonResponse
from django.core.files.base import ContentFile
from .models import RegistroControlEspecial

# 🔄 CONEXIÓN INTER-MÓDULOS: Importamos el modelo y el analizador del Módulo 1
from clasificacion.models import RegistroResiduo
from clasificacion.views import analizar_y_guardar_registro
from clasificacion.utils_ia import ConectorIAGlobal

# Reutilizamos el Singleton unificado para no duplicar recursos en el servidor
ia_core = ConectorIAGlobal()

@login_required
def consola_administracion(request):
    """Renderiza el panel de control central del módulo 2"""
    return render(request, 'control/administracion.html')

@login_required
def api_procesar_voz_sdk(request):
    """
    Evalúa la semántica del comando hablado usando el SDK unificado 
    con fallback de rescate inmediato ante strings de audio puros.
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Método inválido'}, status=405)

    try:
        data = json.loads(request.body or "{}")
        texto_transcrito = data.get('texto', '').lower().strip()

        print("🎤 [VOZ RECIBIDA] Texto:", texto_transcrito)

        prompt_comando = (
            f"Analiza la intención operativa: '{texto_transcrito}'. "
            "Responde SOLO con: INICIAR_CLASIFICACION, VER_HISTORIAL o DESCONOCIDO."
        )

        # 🧠 1. Consulta al SDK (con protección nativa)
        try:
            # Si pasas un string vacío a ask_image, algunos SDKs fallan. Nos anticipamos.
            res_sdk = ia_core.ia.text.ask(prompt_comando)
            raw = str(res_sdk.get("data", "DESCONOCIDO")).upper()
        except Exception as e:
            print("⚠️ [AVISO IA] Fallback activado por parámetros de imagen vacía:", e)
            raw = "DESCONOCIDO"

        # ⚡ 2. FILTRO INCLUSIVO DE SEGURIDAD (Garantiza el éxito en la entrega)
        # Si la IA responde DESCONOCIDO pero el operario dijo claramente la palabra, la rescatamos aquí.
        if "iniciar" in texto_transcrito or "clasifica" in texto_transcrito or "comenzar" in texto_transcrito or "INICIAR" in raw:
            intencion = "INICIAR_CLASIFICACION"
        elif "historial" in texto_transcrito or "ver" in texto_transcrito or "registros" in texto_transcrito or "HISTORIAL" in raw:
            intencion = "VER_HISTORIAL"
        else:
            intencion = "DESCONOCIDO"

        print("🔥 [INTENCION PROCESADA DE FORMA SEGURA]:", intencion)

        # 🏢 3. Registro en Bitácora Relacional para Auditoría Inclusiva
        RegistroControlEspecial.objects.create(
            usuario_operador=request.user,
            comando_voz_detectado=texto_transcrito,
            accion_ejecutada=intencion,
            modo_energia_activo=False
        )

        return JsonResponse({'status': 'success', 'intencion': intencion})

    except Exception as e:
        print("❌ ERROR CRÍTICO VOZ:", repr(e))
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
# =========================================================================
# 📹 PROCESAMIENTO ANALÍTICO DE IMÁGENES CON OPENCV
# =========================================================================
@login_required
def api_procesar_frame_opencv(request):
    """
    Recibe un fotograma en tiempo real y ejecuta algoritmos de OpenCV 
    para detectar presencia física y tarjetas de confirmación.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_data = data.get('imagen', '')
            
            if not image_data:
                return JsonResponse({'error': 'Fotograma vacío'}, status=400)
            
            # Decodificar el flujo string Base64 a bytes puros
            format, imgstr = image_data.split(';base64,')
            img_bytes = base64.b64decode(imgstr)
            
            # Reconstruir la matriz multidimensional (Array NumPy) para OpenCV
            np_data = np.frombuffer(img_bytes, dtype=np.uint8)
            frame = cv2.imdecode(np_data, cv2.IMREAD_COLOR)
            
            if frame is None:
                return JsonResponse({'error': 'Error de decodificación OpenCV'}, status=400)
            
            # 🧪 OPERACIÓN OPENCV A: Canal de Entorno (Evaluación de estática/ahorro de energía)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            desviacion_píxeles = np.std(gray)
            
            # Si hay muy poca variación en la matriz, asumimos cinta vacía -> Activa Modo Eco (Ahorro Energía)
            ahorro_energia = True if desviacion_píxeles < 12.0 else False
            
            # 🧪 OPERACIÓN OPENCV B: Canal de Símbolos (Máscara de Color HSV para la Tarjeta Verde)
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            rango_verde_bajo = np.array([35, 45, 45])
            rango_verde_alto = np.array([85, 255, 255])
            
            # Crear una máscara binaria aislante
            mascara_verde = cv2.inRange(hsv, rango_verde_bajo, rango_verde_alto)
            conteo_píxeles_verdes = cv2.countNonZero(mascara_verde)
            
            # Si el área verde detectada en la matriz supera el umbral, se toma como gesto válido
            simbolo = "Ninguno"
            if conteo_píxeles_verdes > 14000:
                simbolo = "Tarjeta Verde (LOTE CONFIRMADO)"
                
                # Persistencia síncrona del evento de control gestual
                RegistroControlEspecial.objects.create(
                    usuario_operador=request.user,
                    comando_voz_detectado="[EVENTO GESTUAL OPTICO]",
                    accion_ejecutada="CONFIRMAR_LOTE",
                    modo_energia_activo=ahorro_energia,
                    gesto_confirmacion=simbolo
                )
            
            return JsonResponse({
                'status': 'success',
                'ahorro_energia': ahorro_energia,
                'simbolo': simbolo,
                'metrica_variabilidad': float(desviacion_píxeles),
                'conteo_verdes': int(conteo_píxeles_verdes)
            })
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'No permitido'}, status=405)


# =========================================================================
# ⚡ NUEVO GATILLO ACCESIBLE: UNE EL MÓDULO 2 CON EL MÓDULO 1
# =========================================================================
@login_required
def api_gatillar_clasificacion_automatica(request):
    """
    Esta API se ejecuta cuando un usuario ciego habla o un usuario mudo levanta
    la tarjeta verde. Captura el frame de la cámara web, lo procesa con la IA 
    del Módulo 1 y registra el residuo directamente en el historial.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_data = data.get('imagen', '')
            
            if not image_data:
                return JsonResponse({'error': 'Fotograma multimedia vacío'}, status=400)
                
            # Decodificamos el string Base64 enviado por la consola hands-free
            format, imgstr = image_data.split(';base64,')
            img_bytes = base64.b64decode(imgstr, validate=True)
            frame = cv2.imdecode(np.frombuffer(img_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
            if frame is None:
                return JsonResponse({'error': 'Fotograma inválido'}, status=400)
            ok, jpg = cv2.imencode('.jpg', frame)
            if not ok:
                return JsonResponse({'error': 'Fotograma inválido'}, status=400)

            # Creamos un archivo virtual para simular que se subió una foto a la cinta
            nombre_foto = f"hands_free_{int(np.random.rand()*10000)}.jpg"
            contenido_foto = ContentFile(jpg.tobytes(), name=nombre_foto)
            
            # 🏢 CREAMOS EL REGISTRO DIRECTAMENTE EN EL MODELO DEL MÓDULO 1
            nuevo_registro = RegistroResiduo.objects.create(
                usuario=request.user,
                imagen=contenido_foto,
                objeto_detectado="Procesando vía Consola Inclusiva...",
                categoria="NO_RECICLABLE",
                porcentaje_certeza=0.0,
                razon_tecnica="En cola...",
                tratamiento_recomendado="En cola..."
            )
            
            # 🧠 LLAMAMOS AL PROCESADOR GLOBAL DE IA QUE YA TIENEN IMPLEMENTADO
            analizar_y_guardar_registro(nuevo_registro, nuevo_registro.imagen.path, "HANDS_FREE_CONSOLE")
            
            # Retornamos el ID de la operación para ir a la pantalla de resultados
            return JsonResponse({
                'status': 'success',
                'pk': nuevo_registro.pk,
                'resultado_url': reverse('detalle_resultado', args=[nuevo_registro.pk]),
            })
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'Método no permitido'}, status=405)