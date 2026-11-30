from pathlib import Path
from gtts import gTTS
import speech_recognition as sr

from ..utils.generators import generate_unique_name
from ..utils.validators import validate_file
from ..utils.cleaners   import validate_not_empty
from ..core.response    import ResponseModel

class AudioProcessor:
    """
    Generación y transcripción de audio.
    """
    IDIOMAS = {
        "es": "Español", "en": "English",  "pt": "Português",
        "fr": "Français", "de": "Deutsch", "it": "Italiano",
        "zh": "中文",      "ja": "日本語",
    }

    def __init__(self, ai_engine=None, default_language: str = "es"):
        self.ai = ai_engine
        self.default_language = default_language

        # Carpeta de salida relativa a la raíz del proyecto
        BASE_DIR = Path(__file__).resolve().parent.parent.parent
        self.output_folder = BASE_DIR / "outputs" / "audios"
        self.output_folder.mkdir(parents=True, exist_ok=True)

        # Registro de audios generados en la sesión
        self._generados: list[str] = []

    def text_to_speech(self, text: str, language: str = None) -> dict:
        """
        Convierte texto a voz y guarda el MP3.
        Ejemplo:
            r = ia.audio.text_to_speech("Hola mundo", language="es")
            print(r["data"]["path"])
        """
        # cleaners valida que no esté vacío
        check = validate_not_empty(text, "text")
        if not check["valid"]:
            return ResponseModel.error(check["message"])

        lang = language or self.default_language
        if lang not in self.IDIOMAS:
            lang = "es"

        # generators crea nombre único → no sobreescribe mp3 anteriores
        file_name = generate_unique_name(prefix="audio", extension=".mp3")
        file_path = self.output_folder / file_name

        try:
            tts = gTTS(text=text, lang=lang)   #se crea el audio con gTTS
            tts.save(str(file_path))     #se guarda el audio en la carpeta de salida

            self._generados.append(str(file_path))

            return ResponseModel.success({
                "path":     str(file_path),
                "language": lang,
                "chars":    len(text),
                "duration_est_sec": round(len(text) / 15),
                "note":     "Audio guardado. Reprodúcelo con tu reproductor externo.",
            })

        except Exception as e:
            return ResponseModel.error(f"Error al generar audio: {e}")

    def speech_to_text(self, audio_path: str, language: str = "es-ES") -> dict:
        """
        Transcribe un archivo de audio a texto usando Google Speech Recognition.
        Ejemplo:
            r = ia.audio.speech_to_text("grabacion.wav")
            print(r["data"])
        """
        # validators verifica que el archivo existe y es seguro
        check = validate_file(audio_path)
        if not check["valid"]:
            return ResponseModel.error(check["message"])

        try:
            recognizer = sr.Recognizer()  #crea un reconocedor de voz
            with sr.AudioFile(audio_path) as source:  #abre el archivo de audio
                audio = recognizer.record(source)  #lee el audio para procesarlo
                texto = recognizer.recognize_google(audio, language=language)   #google interpreta el audio y devuelve el texto
            return ResponseModel.success(texto)

        except sr.UnknownValueError:
            return ResponseModel.error("No se pudo entender el audio. Intenta con mejor calidad de sonido.")
        except sr.RequestError as e:
            return ResponseModel.error(f"Error con el servicio de reconocimiento: {e}")
        except Exception as e:
            return ResponseModel.error(f"Error al procesar audio: {e}")

    def record_and_listen(self, language: str = "es-ES") -> dict:
        """
        Escucha el micrófono en vivo y transcribe lo que se diga.
        """
        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=1) #ajusta el reconocimiento para el ruido ambiental
                audio_data = recognizer.listen(source, timeout=10)

            # Guardar audio temporal para procesarlo
            temp_path = self.output_folder / "input_live.wav"
            with open(temp_path, "wb") as f:
                f.write(audio_data.get_wav_data())  #convierte el audio grabado a formato WAV y lo guarda temporalmente

            return self.speech_to_text(str(temp_path), language=language)

        except sr.WaitTimeoutError:
            return ResponseModel.error("No se detectó voz. Intenta hablar más cerca del micrófono.")
        except Exception as e:
            return ResponseModel.error(f"Error de hardware: {e}")

    def get_stats(self) -> dict:
        """Lista de audios generados en esta sesión."""
        return {
            "total_generados": len(self._generados),
            "archivos": self._generados,
        }