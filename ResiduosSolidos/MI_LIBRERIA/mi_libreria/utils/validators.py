from pathlib import Path


def validate_file(path: str) -> dict:
    """
    Verifica que un archivo existe y es seguro antes de abrirlo.
    """
    p = Path(path)

    if not p.exists():
        return {"valid": False, "message": f"No se encontró el archivo: '{path}'"}

    if not p.is_file():
        return {"valid": False, "message": f"La ruta no es un archivo: '{path}'"}

    if not secure_extension(p.name):
        return {"valid": False, "message": f"Tipo de archivo bloqueado por seguridad: '{p.suffix}'"}

    return {"valid": True, "path": p}

def secure_extension(file_name: str) -> bool:
    """
    Verifica que la extensión no sea peligrosa.
    """
    forbidden = ['.exe', '.bat', '.cmd', '.sh', '.vbs', '.ps1', '.jar', '.msi']
    return not any(file_name.lower().endswith(ext) for ext in forbidden)   #verifica que el nombre del archivo no termine con ninguna de las extensiones prohibidas


def validate_image(path: str) -> dict:
    """
    Valida que el archivo sea una imagen soportada y no sea muy grande.
    """
    MIME_MAP = {  #mapa de extensiones a tipos MIME
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".png": "image/png",  ".webp": "image/webp",
        ".gif": "image/gif",
    }
    MAX_MB = 20

    check = validate_file(path)
    if not check["valid"]:
        return check

    p = check["path"]
    ext = p.suffix.lower()  #obtiene la extensión del archivo en minúscula

    if ext not in MIME_MAP:
        return {
            "valid": False,
            "message": f"Formato de imagen no soportado: '{ext}'. Usa: {list(MIME_MAP.keys())}"  #mensaje de error si el formato no es soportado
        }

    size_mb = p.stat().st_size / (1024 * 1024)  #calcula el tamaño del archivo en megabytes
    if size_mb > MAX_MB:
        return {
            "valid": False,
            "message": f"La imagen pesa {size_mb:.1f} MB. El máximo es {MAX_MB} MB."
        }
    return {"valid": True, "mime": MIME_MAP[ext]}  #retorna que es válido y el tipo MIME correspondiente a la extensión