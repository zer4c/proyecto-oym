from .ai.engine import AIEngine
from .text.processor import TextProcessor
from .audio.processor import AudioProcessor
from .image.processor import ImageProcessor
from .files.processor import FileProcessor 

class IAMultimodal:

    def __init__(self, api_key):
     
        self.ai_engine = AIEngine(api_key)

        self.text = TextProcessor(self.ai_engine)

        self.audio = AudioProcessor(self.ai_engine)

        self.image = ImageProcessor(self.ai_engine)

        self.files = FileProcessor(self.ai_engine)