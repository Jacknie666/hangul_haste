# logic.py
import time


class TypingLogic:
    """Handles the logic for the typing application."""

    def __init__(self, sentence_provider):
        self.sentence_provider = sentence_provider
        self.current_sentence = None
        self.wpm = 0
        self.accuracy = 0
        self.start_time = None

    def start_new_test(self):
        """Starts a new typing test with a random sentence."""
        sentence_data = self.sentence_provider.get_random_sentence()
        self.current_sentence = sentence_data["text"]["korean"]  # Store only Korean text for comparison
        return {
            "korean": sentence_data["text"]["korean"],
            "chinese": sentence_data["text"]["chinese"],
            "english": sentence_data["text"]["english"]
        }

    def check_input(self, user_input):
        """Checks if the user's input matches the current sentence."""
        return user_input.strip() == self.current_sentence.strip()
