# main.py
import tkinter as tk
from gui import TypingAppGUI
from logic import TypingLogic
from sentence_provider import SentenceProvider
from config import SENTENCES_FILE


def main():
    """Initializes and runs the typing application."""
    # 1. Create dependencies
    sentence_provider = SentenceProvider(SENTENCES_FILE)
    typing_logic = TypingLogic(sentence_provider)

    # 2. Setup the main window
    root = tk.Tk()

    # 3. Create and run the GUI
    app = TypingAppGUI(root, typing_logic)

    # 4. Start the main event loop
    root.mainloop()


if __name__ == "__main__":
    main()
