import re

def anonymize_text(text: str) -> str:
    """
    Oculta datos sensibles antes de enviarlos a la IA.
    """
    if not isinstance(text, str):  #verifica que sea texto
        return text

    # Correos
    text = re.sub(
        r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        '[EMAIL]', text
    )
    # Teléfonos y carnets (7-10 dígitos)
    text = re.sub(r'\b\d{7,10}\b', '[NUMBER]', text)

    # Tarjetas de crédito (grupos de 4 dígitos)
    text = re.sub(
        r'\b\d{4}[\s\-]\d{4}[\s\-]\d{4}[\s\-]\d{4}\b',
        '[CARD]', text
    )
    # Direcciones IP
    text = re.sub(
        r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
        '[IP]', text
    )
    return text

def clean_response(text: str) -> str:
    """
    Limpia la respuesta de la IA de formato innecesario como ```json, ```python, etc.
    """
    if not text: #si no hay texto, retorna cadena vacía
        return ""
    # Quitar bloques ``` con o sin lenguaje
    text = re.sub(r'```[\w]*\n?', '', text)
    text = text.replace('```', '')

    return text.strip()  #elimina espacios al inicio y al final

def validate_not_empty(text: str, field: str = "texto") -> dict:
    """
    Verifica que un texto no esté vacío antes de enviarlo a la IA.
    """
    if not text or not str(text).strip():  #verifica que no sea None, vacío o solo espacios
        return {"valid": False, "message": f"El campo '{field}' no puede estar vacío."}
    if len(text.strip()) < 2:
        return {"valid": False, "message": f"El campo '{field}' es demasiado corto."}
    return {"valid": True}