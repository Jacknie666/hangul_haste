# audio_manager.py
import os
from gtts import gTTS
from playsound import playsound
from threading import Thread
from config import AUDIO_FILE

class AudioManager:
    """Handles Text-to-Speech conversion and audio playback."""

    def __init__(self):
        self.audio_ready = False

    def generate_audio(self, text: str):
        """Generates an MP3 file from the given text using gTTS."""
        try:
            if os.path.exists(AUDIO_FILE):
                os.remove(AUDIO_FILE)
            tts = gTTS(text=text, lang='ko')
            tts.save(AUDIO_FILE)
            self.audio_ready = True
            return True
        except Exception as e:
            print(f"Error generating audio: {e}")
            self.audio_ready = False
            return False

    def play_audio(self):
        """Plays the generated audio file in a separate thread."""
        if not self.audio_ready or not os.path.exists(AUDIO_FILE):
            return

        def play_in_thread():
            try:
                playsound(AUDIO_FILE)
            except Exception as e:
                print(f"Error playing audio file: {e}")

        Thread(target=play_in_thread, daemon=True).start()
