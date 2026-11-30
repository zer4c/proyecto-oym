import cv2
import numpy as np
import os
import re
import heapq
import threading
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ObjetoDetectado:
    """Representa un objeto individual recortado de la imagen."""
    indice:       int
    ruta_recorte: str    # ruta del recorte guardado en disco
    area:         float  # área en píxeles (más grande = más prioritario)
    bbox:         tuple  # (x, y, w, h) posición en la imagen ORIGINAL
    prioridad:    int = 0

    def __lt__(self, other):
        return self.prioridad < other.prioridad


class ProcesadorOpenCV:
    """
    Detecta múltiples objetos en una imagen con OpenCV.
    Cada objeto queda recortado y listo para enviar a la IA por separado.
    """

    # ── Parámetros ajustables ───────────────────────────────────────
    DIMENSION_MAX_PROC = 900     # lado máximo al redimensionar (preserva aspecto)
    MARGEN_RECT_GRABCUT = 0.03   # margen inicial del rectángulo para GrabCut (3%)
    ITERACIONES_GRABCUT = 6
    CANNY_LO = 45                # umbral bajo de Canny (subir = menos líneas/ruido)
    CANNY_HI = 130               # umbral alto de Canny
    AREA_MIN_REL = 0.015         # área mínima de un objeto válido (0.8% de la foto)
    MAX_OBJETOS = 10

    def __init__(self, carpeta_recortes: str = "media/recortes_temp"):
        self.carpeta = carpeta_recortes
        os.makedirs(self.carpeta, exist_ok=True)
        self._lock = threading.Lock()  # hilo-seguro al escribir archivos

    # ── API pública (sin cambios de firma respecto a la versión anterior) ──

    def detectar_objetos(self, ruta_imagen: str) -> list:
        """
        Detecta cada objeto en la imagen y retorna lista de ObjetoDetectado.
        Los objetos vienen ordenados: el más grande primero (mayor prioridad).
        """
        img_original = cv2.imread(ruta_imagen)
        if img_original is None:
            return []

        h0, w0 = img_original.shape[:2]
        img_proc, escala = self._redimensionar_proporcional(img_original)
        hp, wp = img_proc.shape[:2]
        area_proc_total = hp * wp

        mask_fg = self._segmentar_fondo(img_proc)
        etiquetas, n_objetos = self._separar_objetos_tocantes(img_proc, mask_fg)

        if n_objetos == 0 or etiquetas is None:
            return [self._recortar_completo(img_original)]

        cola = []
        ts = datetime.now().strftime('%Y%m%d_%H%M%S_%f')

        for offset in range(n_objetos):
            etiqueta = offset + 2  # 1 = fondo, 2..n+1 = objetos
            m = (etiquetas == etiqueta).astype(np.uint8) * 255
            area_px_proc = int((m > 0).sum())
            if area_px_proc < area_proc_total * self.AREA_MIN_REL:
                continue

            contornos, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contornos:
                continue
            contorno = max(contornos, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(contorno)

            # Reescalar coordenadas de la resolución de proceso -> resolución original
            # (este es el bug #1 corregido: antes no se reescalaba)
            x = int(round(x / escala)); y = int(round(y / escala))
            w = int(round(w / escala)); h = int(round(h / escala))

            margen = 10
            x1 = max(0, x - margen); y1 = max(0, y - margen)
            x2 = min(w0, x + w + margen); y2 = min(h0, y + h + margen)
            recorte = img_original[y1:y2, x1:x2]
            if recorte.size == 0:
                continue

            nombre = f"obj_{ts}_{offset}.jpg"
            ruta = os.path.join(self.carpeta, nombre)
            with self._lock:
                cv2.imwrite(ruta, recorte, [cv2.IMWRITE_JPEG_QUALITY, 90])

            area_real = float(w * h)
            obj = ObjetoDetectado(
                indice=offset, ruta_recorte=ruta,
                area=area_real, bbox=(x, y, w, h),
                prioridad=int(-area_real)
            )
            heapq.heappush(cola, obj)

        if not cola:
            return [self._recortar_completo(img_original)]

        resultado = []
        while cola:
            resultado.append(heapq.heappop(cola))
        resultado = resultado[:self.MAX_OBJETOS]

        # Re-numerar en orden de aparición final
        for idx, obj in enumerate(resultado):
            obj.indice = idx

        return resultado

    def dibujar_detecciones(self, ruta_imagen: str,
                             objetos: list,
                             clasificaciones: list) -> str:
        """
        Dibuja un rectángulo y etiqueta sobre cada objeto detectado.
        Retorna la ruta de la imagen anotada guardada en disco.
        """
        img = cv2.imread(ruta_imagen)
        if img is None:
            return ruta_imagen

        COLORES = {
            'RECICLABLE':    (39, 174, 96),
            'NO_RECICLABLE': (52, 73, 219),
            'APROVECHABLE':  (18, 156, 243),
            'INFECCIOSO':    (34, 126, 230),
            'ESPECIAL':      (142, 68, 173),
        }

        for i, obj in enumerate(objetos):
            x, y, w, h = obj.bbox
            cls    = clasificaciones[i] if i < len(clasificaciones) else {}
            cat    = cls.get('categoria', 'NO_RECICLABLE').upper()
            nombre = cls.get('objeto', f'Objeto {i+1}')[:25]
            color  = COLORES.get(cat, (127, 127, 127))

            cv2.rectangle(img, (x, y), (x+w, y+h), color, 2)

            etiqueta = f"{i+1}. {nombre}"
            (tw, th), _ = cv2.getTextSize(
                etiqueta, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
            cv2.rectangle(img, (x, y - th - 10), (x + tw + 8, y), color, -1)
            cv2.putText(img, etiqueta, (x + 4, y - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)

        ts   = datetime.now().strftime('%Y%m%d_%H%M%S')
        ruta = os.path.join(self.carpeta, f"anotada_{ts}.jpg")
        cv2.imwrite(ruta, img)
        return ruta

    def limpiar(self, objetos: list) -> None:
        """Elimina los recortes temporales del disco."""
        for obj in objetos:
            try:
                if os.path.exists(obj.ruta_recorte):
                    os.remove(obj.ruta_recorte)
            except Exception:
                pass

    # ── Métodos privados: preprocesamiento ──────────────────────────

    def _redimensionar_proporcional(self, img: np.ndarray):
        """
        Redimensiona conservando la relación de aspecto (corrige el bug
        de deformación en fotos verticales de celular). Devuelve la
        imagen redimensionada y el factor de escala usado.
        """
        h, w = img.shape[:2]
        lado_mayor = max(h, w)
        if lado_mayor <= self.DIMENSION_MAX_PROC:
            return img.copy(), 1.0
        escala = self.DIMENSION_MAX_PROC / lado_mayor
        nuevo_w = max(1, int(round(w * escala)))
        nuevo_h = max(1, int(round(h * escala)))
        img_r = cv2.resize(img, (nuevo_w, nuevo_h), interpolation=cv2.INTER_AREA)
        return img_r, escala

    # ── Métodos privados: separación fondo / objetos (GrabCut) ──────

    def _segmentar_fondo(self, img: np.ndarray) -> np.ndarray:
        """
        Separa fondo de objetos con GrabCut. Devuelve máscara binaria
        (255 = objeto/residuo, 0 = fondo), ya limpia de ruido pequeño.
        """
        h, w = img.shape[:2]
        mask = np.zeros((h, w), np.uint8)
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)

        m = max(1, int(min(h, w) * self.MARGEN_RECT_GRABCUT))
        rect = (m, m, max(1, w - 2 * m), max(1, h - 2 * m))

        try:
            cv2.grabCut(img, mask, rect, bgd_model, fgd_model,
                        self.ITERACIONES_GRABCUT, cv2.GC_INIT_WITH_RECT)
            mask_fg = np.where(
                (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0
            ).astype('uint8')
        except cv2.error:
            mask_fg = None

        # Si GrabCut falló o el resultado no es confiable (casi nada o
        # casi toda la imagen es "objeto"), usamos un respaldo con Otsu.
        proporcion = (mask_fg.mean() / 255.0) if mask_fg is not None else 0.0
        if mask_fg is None or proporcion < 0.03 or proporcion > 0.97:
            mask_fg = self._segmentar_fondo_otsu(img)

        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask_fg = cv2.morphologyEx(mask_fg, cv2.MORPH_OPEN, kernel, iterations=1)
        mask_fg = cv2.morphologyEx(mask_fg, cv2.MORPH_CLOSE, kernel, iterations=1)
        return mask_fg

    def _segmentar_fondo_otsu(self, img: np.ndarray) -> np.ndarray:
        """Respaldo si GrabCut no es confiable: umbral de Otsu."""
        gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gris, (5, 5), 0)
        _, m1 = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        _, m2 = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        # Asumimos que el fondo es la región que más toca los bordes de la foto
        if self._proporcion_borde(m1) > self._proporcion_borde(m2):
            return cv2.bitwise_not(m1)
        return cv2.bitwise_not(m2)

    @staticmethod
    def _proporcion_borde(mask: np.ndarray) -> float:
        """Qué fracción del borde de la imagen es parte de la máscara."""
        borde = np.concatenate([mask[0, :], mask[-1, :], mask[:, 0], mask[:, -1]])
        return float((borde > 0).mean())

    # ── Métodos privados: separar objetos que se tocan (watershed) ──

    def _separar_objetos_tocantes(self, img: np.ndarray, mask_fg: np.ndarray):
        """
        A partir de la máscara de "objetos" (fondo ya eliminado), separa
        los objetos que se tocan entre sí.

        Retorna (etiquetas, n_objetos):
          etiquetas: matriz int32 del tamaño de la imagen de proceso,
                     con 1 = fondo, 2..n+1 = cada objeto.
          n_objetos: cantidad de objetos encontrados (0 si no hay nada).
        """
        h, w = mask_fg.shape
        area_total = h * w
        if mask_fg.sum() == 0:
            return None, 0

        bordes = self._bordes_multicanal(img)
        bordes_d = cv2.dilate(bordes, np.ones((3, 3), np.uint8), iterations=1)

        # "Cortamos" la máscara de objetos con los bordes de color: si dos
        # objetos se tocan pero hay algún cambio de color en el punto de
        # contacto, esto los separa en componentes distintas.
        cortada = cv2.bitwise_and(mask_fg, cv2.bitwise_not(bordes_d))

        n, labels, stats, _ = cv2.connectedComponentsWithStats(cortada, connectivity=8)
        candidatos = [i for i in range(1, n)
                      if stats[i, cv2.CC_STAT_AREA] > area_total * self.AREA_MIN_REL]
        candidatos.sort(key=lambda i: stats[i, cv2.CC_STAT_AREA], reverse=True)
        candidatos = candidatos[:self.MAX_OBJETOS]

        if not candidatos:
            # No se pudo sub-dividir: toda la máscara de primer plano se
            # trata como un solo objeto (mejor que devolver nada).
            markers = np.where(mask_fg > 0, 2, 1).astype(np.int32)
            return markers, 1

        markers = np.zeros((h, w), np.int32)
        markers[mask_fg == 0] = 1  # fondo seguro
        for idx, i in enumerate(candidatos):
            markers[labels == i] = idx + 2

        # Watershed: cada marcador "crece" hasta el límite real de
        # mask_fg, recuperando los píxeles de borde usados para cortar.
        img_w = img.copy()
        cv2.watershed(img_w, markers)

        return markers, len(candidatos)

    def _bordes_multicanal(self, img: np.ndarray) -> np.ndarray:
        """
        Combina bordes Canny de varios canales de color (gris, azul,
        verde, rojo y saturación HSV). Esto detecta la línea de contacto
        entre dos objetos aunque tengan un brillo parecido, siempre que
        difieran en algún canal de color.
        """
        h, w = img.shape[:2]
        canales = []

        gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        canales.append(cv2.GaussianBlur(gris, (5, 5), 0))

        b, g, r = cv2.split(img)
        for c in (b, g, r):
            canales.append(cv2.GaussianBlur(c, (5, 5), 0))

        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        canales.append(cv2.GaussianBlur(hsv[:, :, 1], (5, 5), 0))  # saturación

        total = np.zeros((h, w), np.uint8)
        for c in canales:
            e = cv2.Canny(c, self.CANNY_LO, self.CANNY_HI)
            total = cv2.bitwise_or(total, e)
        return total

    def _recortar_completo(self, img: np.ndarray) -> "ObjetoDetectado":
        """Si no se detecta ningún objeto separado, usa la imagen completa."""
        nombre = f"completo_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
        ruta   = os.path.join(self.carpeta, nombre)
        cv2.imwrite(ruta, img)
        h, w = img.shape[:2]
        return ObjetoDetectado(
            indice=0, ruta_recorte=ruta,
            area=float(w * h), bbox=(0, 0, w, h), prioridad=0)


# ── Función: contar y resumir objetos detectados (sin cambios) ────────

def contar_y_resumir(clasificaciones: list) -> dict:
    """
    Cuenta cuántos objetos iguales hay usando Regex para normalizar nombres.

    Ejemplo de entrada:
        [
          {"objeto": "Botella de plástico PET", "categoria": "RECICLABLE"},
          {"objeto": "Botella PET transparente", "categoria": "RECICLABLE"},
          {"objeto": "Hoja cuadriculada",        "categoria": "NO_RECICLABLE"},
          {"objeto": "Hoja de cuaderno",         "categoria": "NO_RECICLABLE"},
          {"objeto": "Envoltorio de papel",      "categoria": "APROVECHABLE"},
        ]

    Ejemplo de salida:
        {
          "resumen_texto": "Se encontraron: 2 botellas, 2 hojas, 1 envoltorio.",
          "conteo": {"botella": 2, "hoja": 2, "envoltorio": 1},
          "total_objetos": 5,
          "por_categoria": {"RECICLABLE": 2, "NO_RECICLABLE": 2, "APROVECHABLE": 1}
        }
    """

    PATRONES = [
        (re.compile(r'botell[ao]',          re.I), 'botella'),
        (re.compile(r'\blata\b',            re.I), 'lata'),
        (re.compile(r'hoja|cuadern|papel cuad', re.I), 'hoja'),
        (re.compile(r'envoltori|envoltura', re.I), 'envoltorio'),
        (re.compile(r'resaltad|marcador',   re.I), 'resaltador'),
        (re.compile(r'cart[oó]n',           re.I), 'cartón'),
        (re.compile(r'vidrio|frasco',       re.I), 'vidrio'),
        (re.compile(r'pl[aá]stico|pet\b',   re.I), 'plástico'),
        (re.compile(r'bolsa',               re.I), 'bolsa'),
        (re.compile(r'jeringa|aguja',       re.I), 'jeringa'),
        (re.compile(r'bater[ií]a',          re.I), 'batería'),
        (re.compile(r'electr[oó]nic',       re.I), 'electrónico'),
        (re.compile(r'org[aá]nic|comida',   re.I), 'residuo orgánico'),
        (re.compile(r'metal|fierro|lata.*alum', re.I), 'metal'),
        (re.compile(r'tela|ropa|textil',    re.I), 'textil'),
    ]

    conteo:        dict = {}
    por_categoria: dict = {}

    for item in clasificaciones:
        nombre_raw = item.get('objeto', 'desconocido').lower()
        categoria  = item.get('categoria', 'NO_RECICLABLE').upper()

        nombre = nombre_raw
        for patron, reemplazo in PATRONES:
            if patron.search(nombre_raw):
                nombre = reemplazo
                break

        conteo[nombre]            = conteo.get(nombre, 0) + 1
        por_categoria[categoria]  = por_categoria.get(categoria, 0) + 1

    partes = []
    for nombre, n in conteo.items():
        if n == 1:
            partes.append(f"1 {nombre}")
        else:
            if nombre[-1] in 'aeiouáéíóú':
                plural = nombre + 's'
            elif nombre.endswith('s'):
                plural = nombre
            else:
                plural = nombre + 'es'
            partes.append(f"{n} {plural}")

    resumen = ("Se encontraron: " + ", ".join(partes) + ".") \
              if partes else "No se identificaron objetos claros."

    return {
        "resumen_texto":  resumen,
        "conteo":         conteo,
        "total_objetos":  len(clasificaciones),
        "por_categoria":  por_categoria,
    }