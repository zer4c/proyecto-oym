import re
import json
import os
from functools import cached_property
from abc import ABC, abstractmethod
from MI_LIBRERIA.mi_libreria import IAMultimodal


# ═══════════════════════════════════════════════════════════════════════
# PATRÓN 1 — SINGLETON
# Punto de acceso único a la librería IA en toda la aplicación.
# ═══════════════════════════════════════════════════════════════════════
class ConectorIAGlobal:
    """
    Garantiza que solo exista UNA instancia de IAMultimodal en memoria.
    Todos los módulos (clasificacion, control, contabilidad) comparten
    la misma conexión sin crear múltiples clientes.
    """
    _instancia = None

    def __new__(cls, *args, **kwargs):
        if not cls._instancia:
            cls._instancia = super().__new__(cls)
        return cls._instancia

    @cached_property
    def ia(self):
        api_key = os.getenv('GEMINI_API_KEY', '').strip()
        if not api_key:
            raise RuntimeError('GEMINI_API_KEY no está configurada.')
        return IAMultimodal(api_key)


# ═══════════════════════════════════════════════════════════════════════
# PATRÓN 2 — STRATEGY
# Diferentes estrategias de parseo de la respuesta de la IA.
# ═══════════════════════════════════════════════════════════════════════
class EstrategiaParseo(ABC):
    @abstractmethod
    def extraer_datos(self, texto_crudo: str) -> dict:
        pass


class ParseoEstrictoRegEx(EstrategiaParseo):
    """
    PROCESAMIENTO DE LENGUAJE — Expresiones regulares.
    Limpia la respuesta de la IA (que puede venir con markdown,
    texto extra, etc.) y extrae solo el JSON puro.

    Expresiones regulares usadas:
      - r'```[\\w]*\\n?'  → elimina bloques de código markdown
      - r'\\{.*\\}'        → extrae el bloque JSON principal
      - r'[\\x00-\\x1f]'  → limpia caracteres de control invisibles
    """
    def extraer_datos(self, texto_crudo: str) -> dict:
        try:
            # 1. Limpiar bloques markdown (```json ... ```)
            limpio = re.sub(r'```[\w]*\n?', '', texto_crudo)
            limpio = limpio.replace('```', '').strip()

            # 2. Limpiar caracteres de control invisibles
            limpio = re.sub(r'[\x00-\x1f]', ' ', limpio)

            # 3. Extraer bloque JSON con regex
            match = re.search(r'\{.*\}', limpio, re.DOTALL)
            if match:
                datos = json.loads(match.group(0))

                # 4. Normalizar categoría con regex
                cat = datos.get('categoria', '').upper()
                cat = re.sub(r'\s+', '_', cat.strip())
                categorias_validas = {
                    'RECICLABLE', 'NO_RECICLABLE',
                    'APROVECHABLE', 'INFECCIOSO', 'ESPECIAL'
                }
                if cat not in categorias_validas:
                    # Buscar coincidencia parcial
                    for valida in categorias_validas:
                        if re.search(valida, cat, re.I):
                            cat = valida
                            break
                    else:
                        cat = 'NO_RECICLABLE'
                datos['categoria'] = cat

                # 5. Validar que certeza sea numérica
                try:
                    datos['certeza'] = float(
                        re.sub(r'[^\d.]', '', str(datos.get('certeza', 75)))
                    )
                except (ValueError, TypeError):
                    datos['certeza'] = 75.0

                return datos

        except Exception:
            pass

        # Fallback seguro
        return {
            "objeto":      "Residuo Complejo Desconocido",
            "categoria":   "NO_RECICLABLE",
            "certeza":     0.0,
            "razon":       "Error al procesar la respuesta del modelo.",
            "tratamiento": "Verifica el material antes de desecharlo.",
        }


class ContextoAnalizador:
    """Contexto del patrón Strategy. Ejecuta la estrategia elegida."""
    def __init__(self, estrategia: EstrategiaParseo):
        self._estrategia = estrategia

    def ejecutar(self, texto_crudo: str) -> dict:
        return self._estrategia.extraer_datos(texto_crudo)

    def cambiar_estrategia(self, nueva: EstrategiaParseo):
        self._estrategia = nueva


# ═══════════════════════════════════════════════════════════════════════
# PATRÓN 3 — OBSERVER
# Notifica automáticamente al módulo de contabilidad cuando se
# clasifica un nuevo residuo, sin que clasificacion.py tenga que
# importar directamente a contabilidad.py (desacoplamiento).
# ═══════════════════════════════════════════════════════════════════════
class ObservadorClasificacion(ABC):
    """Interfaz del observador."""
    @abstractmethod
    def notificar(self, datos_residuo: dict, registro_id: int):
        pass


class NotificadorContabilidad(ObservadorClasificacion):
    """
    Observador concreto: cuando se clasifica un residuo,
    automáticamente crea el registro de contabilidad correspondiente.
    """
    def notificar(self, datos_residuo: dict, registro_id: int):
        try:
            from clasificacion.models import RegistroResiduo
            from contabilidad.models import BalanceFinanciero
            from decimal import Decimal

            registro = RegistroResiduo.objects.get(pk=registro_id)

            # No duplicar si ya tiene balance
            if hasattr(registro, 'impacto_economico'):
                return

            peso = Decimal(str(registro.peso_estimado_kg))
            if registro.categoria in ('RECICLABLE', 'APROVECHABLE'):
                ingreso = peso * Decimal('3.50')
                egreso  = Decimal('0.00')
                co2     = float(peso) * 1.2
            else:
                ingreso = Decimal('0.00')
                egreso  = peso * Decimal('1.80')
                co2     = float(peso) * -0.4

            BalanceFinanciero.objects.create(
                residuo         = registro,
                ingreso_bs      = ingreso,
                egreso_bs       = egreso,
                balance_neto_bs = ingreso - egreso,
                co2_ahorrado_kg = co2,
            )
        except Exception as e:
            print(f"[Observer] Error al notificar contabilidad: {e}")


class GestorEventos:
    """
    Gestiona los observadores registrados.
    Cuando ocurre una clasificación, notifica a todos los observadores.

    Uso:
        gestor = GestorEventos()
        gestor.registrar(NotificadorContabilidad())
        gestor.emitir(datos, registro_id)
    """
    def __init__(self):
        self._observadores: list[ObservadorClasificacion] = []

    def registrar(self, obs: ObservadorClasificacion):
        self._observadores.append(obs)

    def emitir(self, datos: dict, registro_id: int):
        for obs in self._observadores:
            try:
                obs.notificar(datos, registro_id)
            except Exception as e:
                print(f"[GestorEventos] Error en observador: {e}")


# Instancia global del gestor de eventos con el observador de contabilidad
gestor_eventos = GestorEventos()
gestor_eventos.registrar(NotificadorContabilidad())