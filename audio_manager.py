# audio_manager.py
import os
from gtts import gTTS
import pygame
from collections import deque
import threading
from config import AUDIO_FILE

class AudioManager:
    """Handles Text-to-Speech conversion and audio playback."""

    def __init__(self):
        self.current_audio_file = AUDIO_FILE
        pygame.mixer.init()
        self.audio_queue = deque(maxlen=4)  # Keep current + 3 next audios
        self.audio_lock = threading.Lock()

    def generate_audio(self, text, is_preload=False):
        """Generates audio for the given text."""
        try:
            if is_preload:
                temp_file = f"temp_{len(self.audio_queue)}.mp3"
            else:
                temp_file = self.current_audio_file

            tts = gTTS(text=text, lang='ko')
            tts.save(temp_file)

            if is_preload:
                with self.audio_lock:
                    self.audio_queue.append((text, temp_file))
        except Exception as e:
            print(f"Error generating audio: {e}")

    def preload_audio(self, text):
        """Preloads audio in a separate thread."""
        threading.Thread(target=self.generate_audio, args=(text, True)).start()

    def prepare_next_audio(self):
        """Prepares the next audio file for playback."""
        with self.audio_lock:
            if self.audio_queue:
                _, audio_file = self.audio_queue.popleft()
                if os.path.exists(self.current_audio_file):
                    os.remove(self.current_audio_file)
                os.rename(audio_file, self.current_audio_file)

    def cleanup_temp_files(self):
        """Cleans up temporary audio files."""
        for i in range(4):
            temp_file = f"temp_{i}.mp3"
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def play_audio(self):
        """Plays the current audio file."""
        try:
            pygame.mixer.music.load(self.current_audio_file)
            pygame.mixer.music.play()
        except Exception as e:
            print(f"Error playing audio: {e}")

    def play_current_sentence(self):
        """Plays the current sentence audio."""
        if os.path.exists(self.current_audio_file):
            self.play_audio()

    def __del__(self):
        """Cleanup temporary files when the object is destroyed."""
        self.cleanup_temp_files()
