from pathlib import Path
from PIL import Image

from ..utils.validators import validate_image
from ..utils.cleaners   import validate_not_empty, clean_response
from ..core.response    import ResponseModel

class ImageProcessor:
    """
    Análisis de imágenes con IA (multimodal).
    """
    def __init__(self, ai_engine):
        self.ai = ai_engine

    def ask_image(self, image_path: str, question: str, *, response_format=None) -> dict:
        """
        Envía una imagen con una pregunta al motor de IA.
        """
        # validators verifica que la imagen exista y sea válida
        check = validate_image(image_path)
        if not check["valid"]:
            return ResponseModel.error(check["message"])

        # cleaners valida la pregunta
        q_check = validate_not_empty(question, "question")
        if not q_check["valid"]:
            return ResponseModel.error(q_check["message"])

        try:   #protege el sistema de errores

            prompt = (   #educamos a la IA
                f"Responde de forma clara y directa.\n\n"
                f"Pregunta: {question}"
            )

            with Image.open(image_path) as img:
                if response_format is None:
                    respuesta = self.ai.generate_multimodal_response([prompt, img])
                else:
                    respuesta = self.ai.generate_multimodal_response([prompt, img], response_format=response_format)
            respuesta_limpia = clean_response(respuesta)

            if respuesta_limpia.startswith("Error en visión:"):   #detecta error del modelo
                return ResponseModel.error(respuesta_limpia)

            return ResponseModel.success(respuesta_limpia)

        except Exception as e:   #capturasmos errores inesperados
            return ResponseModel.error(f"Error al procesar imagen: {e}")

    def describe(self, image_path: str, detailed: bool = False) -> dict:
        """
        Genera una descripción de la imagen.
        """
        nivel = (
            "Describe esta imagen de forma muy detallada: objetos, colores, contexto, personas, texto visible." #descripcion muy detallada
            if detailed else
            "Describe esta imagen brevemente en 2-3 oraciones."  #descripcion breve
        )
        return self.ask_image(image_path, nivel)   #reutilizamos la función ask_image para enviar la imagen y la pregunta a la IA

    def extract_text(self, image_path: str) -> dict:
        """
        Extrae todo el texto visible en una imagen (OCR).
        """
        return self.ask_image(
            image_path,
            "Extrae TODO el texto visible en esta imagen exactamente como aparece. "  #prompt para extraer texto
            "Sin interpretarlo ni resumirlo. Solo el texto tal cual."
        )