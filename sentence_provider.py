# sentence_provider.py
import json
import random
from collections import deque

class SentenceProvider:
    """Provides sentences for the typing practice."""

    def __init__(self, sentences_file):
        self.sentences_file = sentences_file
        self.sentences = self._load_sentences()
        self.sentence_queue = deque(maxlen=4)  # Keep current + 3 next sentences
        self._fill_queue()

    def _load_sentences(self):
        """Loads sentences from the JSON file."""
        try:
            with open(self.sentences_file, 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception as e:
            print(f"Error loading sentences: {e}")
            return []

    def _fill_queue(self):
        """Fills the sentence queue with random sentences."""
        while len(self.sentence_queue) < 4:
            if not self.sentences:
                sentence = {
                    "text": {
                        "korean": "안녕하세요",
                        "chinese": "你好",
                        "english": "Hello"
                    },
                    "difficulty": "easy"
                }
            else:
                sentence = random.choice(self.sentences)

            # Only add if not already in queue
            if sentence not in self.sentence_queue:
                self.sentence_queue.append(sentence)

    def get_random_sentence(self):
        """Returns the next sentence and pre-loads another one."""
        if not self.sentence_queue:
            self._fill_queue()

        current_sentence = self.sentence_queue.popleft()
        self._fill_queue()  # Ensure queue is filled after removing one
        return current_sentence
