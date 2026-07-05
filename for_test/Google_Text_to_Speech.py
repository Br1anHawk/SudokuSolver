from gtts import gTTS
from pydub import AudioSegment
import io

words = [1, 2, 3, 4, 5, 6, 7, 8, 9]
pause = AudioSegment.silent(duration=400)  # 400 мс тишины

combined = AudioSegment.empty()
for word in words:
    tts = gTTS(text=str(word), lang='en')
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    word_audio = AudioSegment.from_file(buf, format="mp3")
    combined += word_audio + pause

combined.export("../audio/output.mp3", format="mp3")