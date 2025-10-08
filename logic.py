# logic.py
import time


class TypingLogic:
    """Handles the logic for the typing application."""

    def __init__(self, sentence_provider):
        self.sentence_provider = sentence_provider
        self.current_sentence = None
        self.current_sentence_data = None
        self.wpm = 0
        self.accuracy = 0
        self.start_time = None
        self.load_next_sentence()  # Pre-load the first sentence

    def load_next_sentence(self):
        """Loads the next sentence from the provider."""
        self.current_sentence_data = self.sentence_provider.get_random_sentence()
        self.current_sentence = self.current_sentence_data["text"]["korean"]
        return {
            "korean": self.current_sentence_data["text"]["korean"],
            "chinese": self.current_sentence_data["text"]["chinese"],
            "english": self.current_sentence_data["text"]["english"]
        }

    def start_new_test(self):
        """Starts a new typing test with the pre-loaded sentence."""
        return self.load_next_sentence()

    def check_input(self, user_input):
        """Checks if the user's input matches the current sentence."""
        return user_input.strip() == self.current_sentence.strip()

    def validate_partial_input(self, user_input):
        """Validates partial input and returns correctly typed characters."""
        target = self.current_sentence
        correct_chars = []

        for i, char in enumerate(user_input):
            if i < len(target) and char == target[i]:
                correct_chars.append(True)
            else:
                correct_chars.append(False)

        # Add remaining characters as pending
        while len(correct_chars) < len(target):
            correct_chars.append(None)

        return correct_chars
