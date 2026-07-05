import os
from typing import List

from gtts import gTTS
from pydub import AudioSegment
import io

class GoogleTextToSpeech:
    def __init__(self,
                 source_directory:str,
                 output_file_name:str):
        self.speech_silence_duration:int = 400 # ms
        self.source_directory = source_directory
        self.output_file_name = output_file_name
        pass

    async def tts(self, list_of_digits:List[int]):
        _, file_extension = os.path.splitext(self.output_file_name)
        file_extension = file_extension.replace('.','')
        pause = AudioSegment.silent(duration=self.speech_silence_duration)
        combined = AudioSegment.empty()
        for digit in list_of_digits:
            tts = gTTS(text=str(digit), lang='en')
            buf = io.BytesIO()
            tts.write_to_fp(buf)
            buf.seek(0)
            word_audio = AudioSegment.from_file(buf, format=file_extension)
            combined += word_audio + pause

        combined.export(f"{self.source_directory}{self.output_file_name}", format=file_extension)