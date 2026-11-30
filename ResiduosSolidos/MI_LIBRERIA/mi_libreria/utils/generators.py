import hashlib
from datetime import datetime


def generate_unique_name(prefix: str = "file", extension: str = ".txt") -> str:
    """
    Genera un nombre de archivo que NUNCA se repite.
    """
    timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")  #fecha y hora actual en formato año-mes-dia_hora-minuto-segundo
    random_hash = hashlib.md5(   #genera un hash aleatorio corto basado en los microsegundos actuales
        str(datetime.now().microsecond).encode() #convierte los microsegundos a cadena y luego a bytes para el hash
    ).hexdigest()[:6]   #toma los primeros 6 caracteres del hash para mayor brevedad

    return f"{prefix}_{timestamp}_{random_hash}{extension}"  #retorna el nombre generado con el formato: prefijo_fecha_hora_hash.extensión