import tempfile
import os
from gtts import gTTS

from ..utils.cleaners  import clean_response, validate_not_empty, anonymize_text
from ..core.response   import ResponseModel

class TextProcessor:
    def __init__(self, ai_engine):
        self.ai = ai_engine

    def get_response(self, question: str, anonymize: bool = False) -> dict:
        """
        Envía una pregunta a la IA y retorna la respuesta limpia.
        """
        # cleaners valida que no esté vacío
        check = validate_not_empty(question, "question")
        if not check["valid"]:
            return ResponseModel.error(check["message"])

        # cleaners anonimiza si se pide
        texto_final = anonymize_text(question) if anonymize else question

        respuesta = self.ai.generate_response(texto_final)

        # cleaners limpia la respuesta (quita ```json etc.)
        respuesta_limpia = clean_response(respuesta)

        if respuesta_limpia.startswith("Error:"):
            return ResponseModel.error(respuesta_limpia)

        return ResponseModel.success(respuesta_limpia)

    def ask(self, question: str, anonymize: bool = False) -> dict:
        return self.get_response(question, anonymize=anonymize)

    def summarize(self, text: str, format: str = "viñeta") -> dict:
        """
        Resume un texto en el formato elegido.
        Ejemplo:
            r = ia.text.summarize(texto_largo, format="viñeta")
            print(r["data"])
        """
        check = validate_not_empty(text, "text")
        if not check["valid"]:
            return ResponseModel.error(check["message"])

        formatos = {
            "viñeta":    "Resume en puntos usando • para cada punto clave.",
            "paragraph": "Resume en párrafos fluidos y bien redactados.",
            "executive": "Haz un resumen ejecutivo con: Contexto, Puntos clave, Conclusión.",
            "ultracorto":      "TLDR en máximo 2 oraciones. Solo lo absolutamente esencial.",
        }
        instruccion = formatos.get(format, formatos["viñeta"])
        prompt = f"{instruccion}\n\nTEXTO:\n{text}"

        respuesta = self.ai.generate_response(prompt)
        return ResponseModel.success(clean_response(respuesta))

    def translate(self, text: str, target_language: str) -> dict:
        """
        Traduce texto al idioma indicado.
        Ejemplo:
            r = ia.text.translate("Hola mundo", target_language="en")
            print(r["data"])  # "Hello world"
        """
        check = validate_not_empty(text, "text")
        if not check["valid"]:
            return ResponseModel.error(check["message"])

        nombres = {
            "es": "español", "en": "inglés", "pt": "portugués",
            "fr": "francés", "de": "alemán", "it": "italiano",
            "zh": "chino",   "ja": "japonés", "ar": "árabe",
        }
        destino = nombres.get(target_language, target_language)
        prompt = (
            f"Traduce al {destino}. Devuelve SOLO el texto traducido.\n\n"
            f"TEXTO:\n{text}"
        )

        respuesta = self.ai.generate_response(prompt, usar_cache=False)
        return ResponseModel.success(clean_response(respuesta))

    def analyze_code(self, code: str, task: str = "explica", language: str = "") -> dict:
        """
        Analiza código fuente.
        Ejemplo:
            r = ia.text.analyze_code(mi_codigo, task="revisa", language="python")
            print(r["data"])
        """
        check = validate_not_empty(code, "code")
        if not check["valid"]:
            return ResponseModel.error(check["message"])

        tareas = {
            "explica":  "Explica paso a paso qué hace este código.",
            "revisa":   "Revisa el código y detecta bugs, errores y malas prácticas.",
            "corrige":      "Corrige todos los errores y explica cada cambio.",
            "optimiza": "Optimiza para mejor rendimiento y legibilidad.",
            "documenta": "Agrega docstrings y comentarios detallados.",
            "tests":    "Genera tests unitarios completos.",
        }
        instruccion = tareas.get(task, task)
        lang_tag = language or ""
        prompt = f"{instruccion}\n\n```{lang_tag}\n{code}\n```"

        respuesta = self.ai.generate_response(prompt)
        return ResponseModel.success(clean_response(respuesta))

    def speak(self, text: str, language: str = "es") -> dict:
        """
        Convierte texto a voz y abre el audio 
        """
        check = validate_not_empty(text, "text")
        if not check["valid"]:
            return ResponseModel.error(check["message"])
        try:
            temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") #crea un archivo temporal para guardar el audio generado
            tts = gTTS(text=text, lang=language) #genera voz
            tts.save(temp_audio.name) #guarda el audio generado en el archivo temporal
            os.startfile(temp_audio.name) #abre el archivo de audio con el reproductor predeterminado del sistema
            return ResponseModel.success({"opened": True, "temp_file": temp_audio.name})
        except Exception as e:
            return ResponseModel.error(f"Error al generar voz: {e}")
        