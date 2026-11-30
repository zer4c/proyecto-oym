class ResponseModel:
    """
    Formato estándar de respuesta para toda la librería.
    Usada por TextProcessor, AudioProcessor, FileProcessor e ImageProcessor.
    """
    @staticmethod
    def success(data) -> dict:
        """
        Retorna una respuesta exitosa con los datos.
        """
        return {
            "status": "success",
            "data": data
        }

    @staticmethod
    def error(message: str) -> dict:
        """
        Retorna una respuesta de error con el mensaje.
        """
        return {
            "status": "error",
            "message": message
        }

    @staticmethod
    def is_success(response: dict) -> bool:
        """
        Verifica rápidamente si una respuesta fue exitosa.
        """
        return isinstance(response, dict) and response.get("status") == "success"  #verifica que sea diccionario y comprueba exito

    @staticmethod
    def get_data(response: dict, default=None):
        """
        Extrae el campo 'data' de una respuesta exitosa.
        """
        if ResponseModel.is_success(response):
            return response.get("data", default)
        return default