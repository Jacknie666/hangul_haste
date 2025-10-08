# sentence_provider.py
import json
import random

class SentenceProvider:
    """Provides sentences for the typing practice."""

    def __init__(self, sentences_file):
        self.sentences_file = sentences_file
        self.sentences = self._load_sentences()

    def _load_sentences(self):
        """Loads sentences from the JSON file."""
        try:
            with open(self.sentences_file, 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception as e:
            print(f"Error loading sentences: {e}")
            return []

    def get_random_sentence(self):
        """Returns a random sentence with its translations."""
        if not self.sentences:
            return {
                "text": {
                    "korean": "안녕하세요",
                    "chinese": "你好",
                    "english": "Hello"
                },
                "difficulty": "easy"
            }
        return random.choice(self.sentences)
