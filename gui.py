# gui.py
import tkinter as tk
from tkinter import messagebox
import time
from config import *
from logic import TypingLogic
from audio_manager import AudioManager


class SettingsWindow:
    """Settings window for configuring the typing app."""

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Settings")
        self.window.config(bg=BACKGROUND_COLOR, padx=20, pady=20)

        # Translation settings
        tk.Label(self.window, text="Translation Display:", bg=BACKGROUND_COLOR, fg=TEXT_COLOR, font=FONT_NORMAL).pack(
            anchor='w')

        self.chinese_var = tk.BooleanVar(value=SHOW_TRANSLATION["chinese"])
        tk.Checkbutton(self.window, text="Show Chinese", variable=self.chinese_var,
                       bg=BACKGROUND_COLOR, fg=TEXT_COLOR, selectcolor=PRIMARY_COLOR,
                       command=self.update_settings).pack(anchor='w')

        self.english_var = tk.BooleanVar(value=SHOW_TRANSLATION["english"])
        tk.Checkbutton(self.window, text="Show English", variable=self.english_var,
                       bg=BACKGROUND_COLOR, fg=TEXT_COLOR, selectcolor=PRIMARY_COLOR,
                       command=self.update_settings).pack(anchor='w')

    def update_settings(self):
        """Update the global translation settings."""
        global SHOW_TRANSLATION
        SHOW_TRANSLATION["chinese"] = self.chinese_var.get()
        SHOW_TRANSLATION["english"] = self.english_var.get()


class TypingAppGUI:
    """The main graphical user interface for the typing application."""

    def __init__(self, root, logic: TypingLogic):
        self.root = root
        self.logic = logic
        self.audio_manager = AudioManager()
        self.start_time = None
        self.timer_running = False

        self.root.title("Hangul Haste - Korean Typing Practice")
        self.root.config(padx=50, pady=30, bg=BACKGROUND_COLOR)

        self._setup_widgets()
        self.start_new_round()
        self.update_timer()

    def _setup_widgets(self):
        """Creates and places all the widgets on the screen."""
        # Settings Button (top-left)
        settings_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        settings_frame.pack(anchor='nw', pady=(0, 10))
        settings_btn = tk.Button(settings_frame, text="⚙", command=self.open_settings,
                                 font=FONT_NORMAL, bg=PRIMARY_COLOR, fg=TEXT_COLOR)
        settings_btn.pack(side=tk.LEFT)

        # Title
        self.title_label = tk.Label(self.root, text="Type the sentence below:",
                                    font=FONT_NORMAL, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.title_label.pack(pady=(0, 20))

        # Sentence Display Frame
        sentence_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        sentence_frame.pack(pady=(0, 5))

        # Korean Sentence Display
        self.sentence_label = tk.Label(sentence_frame, text="",
                                       font=FONT_LARGE, bg=BACKGROUND_COLOR, fg=PRIMARY_COLOR,
                                       wraplength=600)
        self.sentence_label.pack(side=tk.LEFT)

        # Play Button
        play_button = tk.Button(sentence_frame, text="▶", command=self.play_current_sentence,
                                font=FONT_NORMAL, bg=PRIMARY_COLOR, fg=TEXT_COLOR)
        play_button.pack(side=tk.LEFT, padx=(10, 0))
        play_button.config(takefocus=False)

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

        # Bottom Frame for Stats and Timer
        bottom_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        bottom_frame.pack(fill=tk.X, pady=(10, 20))

        # Timer Display (left side)
        self.timer_label = tk.Label(bottom_frame, text="Time: 0:00",
                                    font=FONT_STATS, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.timer_label.pack(side=tk.LEFT)

        # Stats Display (right side)
        self.stats_label = tk.Label(bottom_frame, text="WPM: 0 | Accuracy: 0%",
                                    font=FONT_STATS, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.stats_label.pack(side=tk.RIGHT)

        # New Sentence Button
        self.new_sentence_button = tk.Button(self.root, text="New Sentence (Ctrl+N)",
                                             command=self.start_new_round)
        self.root.bind("<Control-n>", lambda event: self.start_new_round())
        self.new_sentence_button.pack()

    def open_settings(self):
        """Opens the settings window."""
        SettingsWindow(self.root)

    def update_timer(self):
        """Updates the timer display every second."""
        if self.start_time and self.timer_running:
            elapsed = int(time.time() - self.start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            self.timer_label.config(text=f"Time: {minutes}:{seconds:02d}")
        self.root.after(1000, self.update_timer)

    def start_new_round(self):
        """Starts a new typing round."""
        new_sentence = self.logic.start_new_test()
        self.sentence_label.config(text=new_sentence["korean"])

        # Update translation labels based on settings
        if SHOW_TRANSLATION["chinese"]:
            self.chinese_label.config(text=f"中文: {new_sentence['chinese']}")
        else:
            self.chinese_label.config(text="")

        if SHOW_TRANSLATION["english"]:
            self.english_label.config(text=f"English: {new_sentence['english']}")
        else:
            self.english_label.config(text="")

        self.input_entry.delete(0, tk.END)
        self.stats_label.config(text="WPM: 0 | Accuracy: 0%")
        self.audio_manager.generate_audio(new_sentence["korean"])
        self.input_entry.focus_set()

        # Reset timer
        self.start_time = time.time()
        self.timer_running = True

    def check_answer(self, event=None):
        """Called when the user presses Enter."""
        user_input = self.input_entry.get()
        is_correct = self.logic.check_input(user_input)

        if is_correct:
            self.stats_label.config(text=f"WPM: {self.logic.wpm} | Accuracy: {self.logic.accuracy}%")
            messagebox.showinfo("Correct!", "Good job! Playing audio...")
            self.audio_manager.play_audio()
            self.start_new_round()
        else:
            messagebox.showerror("Incorrect", "Try again! Your input doesn't match.")
            self.input_entry.focus_set()

    def play_current_sentence(self):
        """Plays the audio for the current sentence."""
        self.audio_manager.play_audio()
        self.input_entry.focus_set()
