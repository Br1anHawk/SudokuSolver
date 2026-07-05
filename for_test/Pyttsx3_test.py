import pyttsx3

engine = pyttsx3.init()
engine.setProperty('rate', 100)    # скорость речи
engine.setProperty('volume', 1.0)  # громкость

engine.say("1 2 3 4 5 6 7 8 9")
engine.runAndWait()