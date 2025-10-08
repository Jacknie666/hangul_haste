# gui.py
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import threading
import time
from config import *
from logic import TypingLogic
from audio_manager import AudioManager


class SettingsWindow:
    """Settings window for configuring the typing app."""

    def __init__(self, parent, callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Settings")
        self.window.config(bg=BACKGROUND_COLOR, padx=20, pady=20)
        self.callback = callback

        # Translation settings
        tk.Label(self.window, text="Translation Display:", bg=BACKGROUND_COLOR, fg=TEXT_COLOR, font=FONT_NORMAL).pack(
            anchor='w')

        self.translation_var = tk.StringVar(value="none")
        if SHOW_TRANSLATION["chinese"]:
            self.translation_var.set("chinese")
        elif SHOW_TRANSLATION["english"]:
            self.translation_var.set("english")

        tk.Radiobutton(self.window, text="None", variable=self.translation_var, value="none",
                      bg=BACKGROUND_COLOR, fg=TEXT_COLOR, selectcolor=PRIMARY_COLOR,
                      command=self.update_settings).pack(anchor='w')
        tk.Radiobutton(self.window, text="Chinese", variable=self.translation_var, value="chinese",
                      bg=BACKGROUND_COLOR, fg=TEXT_COLOR, selectcolor=PRIMARY_COLOR,
                      command=self.update_settings).pack(anchor='w')
        tk.Radiobutton(self.window, text="English", variable=self.translation_var, value="english",
                      bg=BACKGROUND_COLOR, fg=TEXT_COLOR, selectcolor=PRIMARY_COLOR,
                      command=self.update_settings).pack(anchor='w')

    def update_settings(self):
        """Update the global translation settings."""
        global SHOW_TRANSLATION
        selected = self.translation_var.get()
        SHOW_TRANSLATION["chinese"] = (selected == "chinese")
        SHOW_TRANSLATION["english"] = (selected == "english")
        if self.callback:
            self.callback()


class TypingAppGUI:
    """The main graphical user interface for the typing application."""

    def __init__(self, root, logic: TypingLogic):
        self.root = root
        self.logic = logic
        self.audio_manager = AudioManager()
        self.start_time = None
        self.timer_running = False
        self.is_playing = False
        self.audio_lock = threading.Lock()

        self.root.title("Hangul Haste - Korean Typing Practice")
        self.root.config(padx=50, pady=30, bg=BACKGROUND_COLOR)

        # Load icons
        self.settings_icon = ImageTk.PhotoImage(Image.open('setting_icon.png').resize((24, 24)))
        self.play_icon = ImageTk.PhotoImage(Image.open('play_icon.png').resize((24, 24)))

        self.korean_chars = []  # Store character labels
        self.last_input_length = 0

        self._setup_widgets()
        self.start_new_round()
        self.update_timer()

    def _setup_widgets(self):
        """Creates and places all the widgets on the screen."""
        # Settings Button (top-left)
        top_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        top_frame.pack(fill=tk.X, pady=(0, 10))

        settings_btn = tk.Button(top_frame, image=self.settings_icon, command=self.open_settings,
                                bg=PRIMARY_COLOR, relief=tk.FLAT)
        settings_btn.pack(side=tk.LEFT)

        # Next Button (top-right)
        next_btn = tk.Button(top_frame, text="Next →", command=self.next_sentence,
                            bg=PRIMARY_COLOR, fg=TEXT_COLOR, font=FONT_NORMAL)
        next_btn.pack(side=tk.RIGHT)

        # Title
        self.title_label = tk.Label(self.root, text="Type the sentence below:",
                                    font=FONT_NORMAL, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.title_label.pack(pady=(0, 20))

        # Main sentence display container
        self.sentence_display_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        self.sentence_display_frame.pack(pady=(0, 5))

        # Character display frame (on the left)
        self.char_frame = tk.Frame(self.sentence_display_frame, bg=BACKGROUND_COLOR)
        self.char_frame.pack(side=tk.LEFT)

        # Play Button (on the right)
        self.play_button = tk.Button(self.sentence_display_frame, image=self.play_icon,
                                   command=self.play_current_sentence,
                                   bg=PRIMARY_COLOR, relief=tk.FLAT)
        self.play_button.pack(side=tk.RIGHT)
        self.play_button.config(takefocus=False)

        # Translation Labels
        self.chinese_label = tk.Label(self.root, text="", font=FONT_SMALL,
                                      bg=BACKGROUND_COLOR, fg=TEXT_COLOR, wraplength=600)
        self.chinese_label.pack(pady=(0, 5))

        self.english_label = tk.Label(self.root, text="", font=FONT_SMALL,
                                      bg=BACKGROUND_COLOR, fg=TEXT_COLOR, wraplength=600)
        self.english_label.pack(pady=(0, 10))

        # User Input
        self.input_entry = tk.Entry(self.root, font=FONT_NORMAL, width=50,
                                    bg=INPUT_BG_COLOR, fg=TEXT_COLOR, insertbackground=TEXT_COLOR)
        self.input_entry.pack(pady=(0, 20), ipady=5)
        self.input_entry.bind("<Return>", self.check_answer)
        # Modify input entry to bind key events
        self.input_entry.bind('<KeyRelease>', self.on_input_change)

        # Stats Label
        self.stats_label = tk.Label(self.root, text="WPM: 0 | Accuracy: 0%",
                                   font=FONT_STATS, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.stats_label.pack(pady=(0, 10))

        # Timer Label (bottom-left)
        self.timer_label = tk.Label(self.root, text="00:00", font=FONT_NORMAL,
                                   bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.timer_label.pack(side=tk.BOTTOM, anchor='sw')

    def play_current_sentence(self):
        if not self.is_playing:
            with self.audio_lock:
                self.is_playing = True
                threading.Thread(target=self._play_audio_thread).start()

    def _play_audio_thread(self):
        try:
            self.audio_manager.play_current_sentence()
        finally:
            self.is_playing = False

    def open_settings(self):
        """Open the settings window"""
        SettingsWindow(self.root, self.update_display)

    def next_sentence(self):
        """Skip to the next sentence."""
        self.start_new_round()

    def update_display(self):
        """Update the display based on current settings"""
        current_sentence = self.logic.current_sentence_data
        if current_sentence:
            self.sentence_label.config(text=current_sentence["korean"])

            if SHOW_TRANSLATION["chinese"]:
                self.chinese_label.config(text=current_sentence["chinese"])
                self.english_label.config(text="")
            elif SHOW_TRANSLATION["english"]:
                self.chinese_label.config(text="")
                self.english_label.config(text=current_sentence["english"])
            else:
                self.chinese_label.config(text="")
                self.english_label.config(text="")

    def update_character_display(self, text):
        """Updates the character display with individual labels."""
        # Clear existing character labels
        for label in self.korean_chars:
            label.destroy()
        self.korean_chars.clear()

        # Create new character labels
        for char in text:
            char_label = tk.Label(self.char_frame, text=char,
                                font=FONT_LARGE,
                                bg=BACKGROUND_COLOR,
                                fg=TEXT_COLOR)
            char_label.pack(side=tk.LEFT)
            self.korean_chars.append(char_label)

    def on_input_change(self, event=None):
        """Handle input changes and update character colors."""
        current_input = self.input_entry.get()

        # Skip if the length hasn't changed (e.g., for arrow keys)
        if len(current_input) == self.last_input_length and event.keysym in ['Left', 'Right', 'Up', 'Down']:
            return

        self.last_input_length = len(current_input)

        # Get validation results
        validation = self.logic.validate_partial_input(current_input)

        # Update character colors
        for i, (char_label, is_correct) in enumerate(zip(self.korean_chars, validation)):
            if is_correct is True:
                char_label.config(fg=CORRECT_COLOR)
            elif is_correct is False:
                char_label.config(fg=INCORRECT_COLOR)
            else:  # None (pending)
                char_label.config(fg=TEXT_COLOR)

    def update_timer(self):
        """Updates the timer display every second."""
        if self.start_time and self.timer_running:
            elapsed = int(time.time() - self.start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            self.timer_label.config(text=f"Time: {minutes}:{seconds:02d}")
        self.root.after(1000, self.update_timer)

    def start_new_round(self):
        """Starts a new typing round with pre-loaded content."""
        new_sentence = self.logic.start_new_test()
        if "korean" in new_sentence:
            # Update character display
            self.update_character_display(new_sentence["korean"])

            # Update translation labels based on settings
            if SHOW_TRANSLATION["chinese"]:
                self.chinese_label.config(text=new_sentence["chinese"])
            else:
                self.chinese_label.config(text="")

            if SHOW_TRANSLATION["english"]:
                self.english_label.config(text=new_sentence["english"])
            else:
                self.english_label.config(text="")

            self.input_entry.delete(0, tk.END)
            self.stats_label.config(text="WPM: 0 | Accuracy: 0%")
            self.input_entry.focus_set()

            # Reset timer
            self.start_time = time.time()
            self.timer_running = True

            # Pre-generate audio for current sentence (but don't play automatically)
            self.audio_manager.generate_audio(new_sentence["korean"])

    def check_answer(self, event=None):
        """Called when the user presses Enter."""
        user_input = self.input_entry.get()
        is_correct = self.logic.check_input(user_input)

        if is_correct:
            self.stats_label.config(text=f"WPM: {self.logic.wpm} | Accuracy: {self.logic.accuracy}%")
            messagebox.showinfo("Correct!", "축하해요 🎉")  # Updated feedback message
            self.start_new_round()
        else:
            messagebox.showerror("Incorrect", "Try again!")
            self.input_entry.focus_set()
