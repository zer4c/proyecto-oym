from pathlib import Path
import PyPDF2
from docx import Document
from fpdf import FPDF

from ..utils.validators import validate_file
from ..utils.generators import generate_unique_name
from ..core.response    import ResponseModel


class FileProcessor:
    """
    Lectura y creación de documentos.
    """
    TEXT_FORMATS = [".txt", ".py", ".md", ".csv", ".json", ".html"]
    WORD_FORMATS = [".docx"]
    PDF_FORMATS  = [".pdf"]

    def __init__(self, ia_engine):
        self.ia_engine = ia_engine
        BASE_DIR = Path(__file__).resolve().parent.parent.parent  #obtinen la raiz del proyecto
        self.output_folder = BASE_DIR / "outputs" / "documents"
        self.output_folder.mkdir(parents=True, exist_ok=True)

        # Registro de archivos creados en la sesión
        self._creados: list[str] = []

    def process_file(self, file_path: str) -> dict:
        """
        Lee un archivo y retorna su contenido como texto.
        Ejemplo:
            r = ia.files.process_file("reporte.pdf")
            if r["status"] == "success":
                contenido = r["data"]["content"]
        """
        # validators verifica que exista y sea seguro
        check = validate_file(file_path)
        if not check["valid"]:
            return ResponseModel.error(check["message"])

        file = check["path"]  #obtiene la ruta validada
        ext  = file.suffix.lower()   #obtiene la extensión del archivo en minúscula

        try:
            if ext in self.TEXT_FORMATS:
                content = file.read_text(encoding="utf-8")
                return ResponseModel.success({"type": "text", "content": content})

            elif ext in self.WORD_FORMATS:
                content = self._read_word(file)
                return ResponseModel.success({"type": "word", "content": content})

            elif ext in self.PDF_FORMATS:
                content = self._read_pdf(file)
                return ResponseModel.success({"type": "pdf", "content": content})

            else:
                soportados = self.TEXT_FORMATS + self.WORD_FORMATS + self.PDF_FORMATS
                return ResponseModel.error(
                    f"Formato '{ext}' no soportado. Formatos válidos: {soportados}"
                )

        except Exception as e:
            return ResponseModel.error(f"Error al leer el archivo: {e}")

    def create_txt(self, content: str, filename: str = "") -> dict:
        """
        Crea un archivo de texto plano (.txt) con el contenido dado.
        Si no se da nombre, genera uno único con generate_unique_name().
        Ejemplo:
            r = ia.files.create_txt(respuesta_ia, filename="resumen.txt")
            print(r["data"]["path"])
        """
        nombre = filename or generate_unique_name(prefix="nota", extension=".txt")  #genera un nombre único si no se proporciona uno
        path = self.output_folder / nombre

        try:
            path.write_text(content, encoding="utf-8")   #guarada el contenido 
            self._creados.append(str(path))   #registra el archivo creado
            return ResponseModel.success({"path": str(path), "filename": nombre})
        except Exception as e:
            return ResponseModel.error(f"Error al crear TXT: {e}")

    def create_word(self, content: str, filename: str = "", title: str = "") -> dict:
        """
        Crea un documento Word (.docx) con el contenido dado.
        Ejemplo:
            r = ia.files.create_word(respuesta_ia, title="Reporte IA")
            print(r["data"]["path"])
        """
        nombre = filename or generate_unique_name(prefix="documento", extension=".docx")
        path   = self.output_folder / nombre

        try:
            doc = Document()  #crea un nuevo documento Word
            if title:
                doc.add_heading(title, level=1)  #agrega un título si se proporciona
            doc.add_paragraph(content)  #agrega texto
            doc.save(str(path))    #guarda el documento en la ruta especificada
            self._creados.append(str(path))
            return ResponseModel.success({"path": str(path), "filename": nombre})
        except Exception as e:
            return ResponseModel.error(f"Error al crear Word: {e}")

    def create_pdf(self, content: str, filename: str = "", title: str = "") -> dict:
        """
        Crea un documento PDF con el contenido dado.
        """
        nombre = filename or generate_unique_name(prefix="documento", extension=".pdf")
        path   = self.output_folder / nombre

        try:
            pdf = FPDF()  #crea un nuevo documento PDF
            pdf.add_page()  #agrega paginas
            pdf.set_font("Arial", size=12)  #define la fuente y tamaño para el texto

            if title:
                pdf.set_font("Arial", "B", size=16)
                pdf.cell(0, 12, txt=title, ln=True, align="C")  #agrega el título centrado
                pdf.ln(4)
                pdf.set_font("Arial", size=12)

            # multi_cell maneja textos largos con saltos de línea automáticos
            # Limpiar caracteres no-latin1 que FPDF no soporta
            content_safe = content.encode("latin-1", errors="replace").decode("latin-1")
            pdf.multi_cell(0, 10, txt=content_safe)

            pdf.output(str(path))
            self._creados.append(str(path))
            return ResponseModel.success({"path": str(path), "filename": nombre})
        except Exception as e:
            return ResponseModel.error(f"Error al crear PDF: {e}")

    def get_stats(self) -> dict:
        """Archivos creados en esta sesión."""
        return {
            "total_creados": len(self._creados),
            "archivos": self._creados,
        }

    def _read_word(self, path: Path) -> str:
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

    def _read_pdf(self, path: Path) -> str:
        text = ""
        with open(path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        return text.strip()