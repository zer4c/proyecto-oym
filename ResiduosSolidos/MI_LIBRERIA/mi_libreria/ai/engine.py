from openai import OpenAI
import base64
import io

class AIEngine:
    """
    Motor central de la librería.
    Es el ÚNICO archivo que habla con OpenRouter.
    Todos los demás módulos lo usan a través de él.
    """
    #MODEL_TEXTO  = "openai/gpt-3.5-turbo"
    #MODEL_VISION = "openai/gpt-4o-mini"
    MODEL_TEXTO = "gemini-3.1-flash-lite"
    MODEL_VISION = "gemini-3.1-flash-lite"

    def __init__(self, api_key: str, model: str = "gemini-3.1-flash-lite"):
        self.client = OpenAI(
            #api_key=api_key,
            #base_url="https://openrouter.ai/api/v1"
            api_key=api_key,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/"


        )
        self.api_key = api_key
        self.model   = model

        self.system_prompt = (  #prompt del sistema que se envía en cada llamada a la API para guiar el comportamiento de la IA
            "Eres un asistente inteligente. "
            "Responde siempre de forma clara y directa, si es posible en dos lineas. Si te piden caracteristicas de un producto, haz una lista en viñetas. "
            "Si te piden generar un documento extenso (PDF, Word, TXT), "
            "hazlo completo y bien estructurado."
        )
        # ── Caché en memoria ──────────────────────────────────────────
        # Guarda respuestas anteriores para no repetir la misma llamada a la API.
        self._cache: dict[str, str] = {}  #clave: prompt, valor: respuesta
        self._metricas = {
            "llamadas":   0,
            "cache_hits": 0,
            "errores":    0,
            "tokens_entrada": 0,
            "tokens_salida":  0,
        }

    def generate_response(self, prompt: str, usar_cache: bool = True) -> str:
        """
        Envía un prompt de texto a la IA y retorna la respuesta.
        Usado por TextProcessor y FileProcessor.
        """
        # Revisar caché primero
        if usar_cache and prompt in self._cache:  #si la caché está habilitada y el prompt ya fue consultado antes
            self._metricas["cache_hits"] += 1   #incrementa el contador de aciertos en caché
            return self._cache[prompt]

        try:
            response = self.client.chat.completions.create(  #realiza la llamada a la API para generar una respuesta basada en el prompt dado
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user",   "content": prompt}
                ]
            )
            texto = response.choices[0].message.content  #obtiene el texto de la respuesta generada por la IA
            # Guardar en métricas
            self._metricas["llamadas"] += 1
            if response.usage:
                self._metricas["tokens_entrada"] += response.usage.prompt_tokens
                self._metricas["tokens_salida"]  += response.usage.completion_tokens
            # Guardar en caché
            if usar_cache:
                self._cache[prompt] = texto

            return texto

        except Exception as error:
            self._metricas["errores"] += 1
            return f"Error: {error}"

    def generate_multimodal_response(self, content_list: list, *, response_format=None) -> str:
        """
        Envía texto + imagen a la IA (multimodal).
        Usado por ImageProcessor.
        """
        try:
            prompt_text = content_list[0]
            pil_image   = content_list[1]

            pil_image = pil_image.convert("RGB")
            pil_image.thumbnail((1600, 1600))
            buffered = io.BytesIO()
            pil_image.save(buffered, format="JPEG", quality=88)
            img_str = base64.b64encode(buffered.getvalue()).decode("ascii")
            options = {"response_format": response_format} if response_format else {}

            response = self.client.chat.completions.create( #realiza la llamada a la API para generar una respuesta multimodal basada en el texto y la imagen
                model=self.MODEL_VISION,
                **options,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt_text},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{img_str}"}  #envía la imagen como una URL de datos en formato base64 para que la IA pueda procesarla
                        }
                    ]
                }]
            )

            self._metricas["llamadas"] += 1
            if response.usage:
                self._metricas["tokens_entrada"] += response.usage.prompt_tokens
                self._metricas["tokens_salida"]  += response.usage.completion_tokens

            return response.choices[0].message.content

        except Exception as error:
            self._metricas["errores"] += 1
            status = getattr(error, "status_code", None)
            return f"Error en visión: {status or type(error).__name__}"

    def generate_chat(self, historial: list[dict]) -> str:
        """
        Envía un historial de conversación completo a la IA.
        Usado por Pipeline para mantener contexto entre mensajes.
        """
        try:
            mensajes = [{"role": "system", "content": self.system_prompt}]
            mensajes += historial

            response = self.client.chat.completions.create(
                model=self.model,
                messages=mensajes
            )

            self._metricas["llamadas"] += 1
            if response.usage:
                self._metricas["tokens_entrada"] += response.usage.prompt_tokens
                self._metricas["tokens_salida"]  += response.usage.completion_tokens

            return response.choices[0].message.content

        except Exception as error:
            self._metricas["errores"] += 1
            return f"Error en chat: {error}"

    def get_metricas(self) -> dict:  #retorna las métricas de uso del motor de IA, como número de llamadas, aciertos en caché, errores y tokens utilizados
        return dict(self._metricas)

    def limpiar_cache(self) -> int:
        """Limpia la caché. Retorna cuántas entradas se eliminaron."""
        n = len(self._cache)
        self._cache.clear()
        return n