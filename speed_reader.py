#!/usr/bin/env python3
"""
Speed Reader - RSVP (Rapid Serial Visual Presentation) Trainer
Based on the principle that subvocalization is the bottleneck of reading speed.
Trains your visual cortex to absorb words as patterns, not sounds.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
import re


# ─── Speed presets ───────────────────────────────────────────────────────────
SPEED_PRESETS = {
    "Warm-up   (300 WPM)": 300,
    "Normal    (400 WPM)": 400,
    "Training  (500 WPM)": 500,
    "Fast      (600 WPM)": 600,
    "Sprint    (700 WPM)": 700,
    "Turbo     (800 WPM)": 800,
    "Max       (900 WPM)": 900,
}

RAMP_MODE_STEPS = [300, 400, 500, 600, 700, 800, 900]   # WPM ramp in auto mode


# ─── Helpers ─────────────────────────────────────────────────────────────────

def tokenize(text: str) -> list[str]:
    """Split text into words, stripping blank tokens."""
    return [w for w in re.split(r"\s+", text.strip()) if w]


def tokenize_with_positions(text: str) -> list[tuple[str, int, int]]:
    """
    Return list of (word, start_char, end_char) for every non-blank token.
    Positions are relative to the start of `text`.
    """
    return [(m.group(), m.start(), m.end())
            for m in re.finditer(r"\S+", text)]


def highlight_index(word: str) -> int:
    """
    Find the index of the letter to fix the eye on (Spritz-style ORP).
    Rule: roughly 30 % into the word, biased to vowels when possible.
    """
    if not word:
        return 0
    stripped = word.strip(".,!?;:\"'()-")
    if not stripped:
        return 0
    length = len(stripped)
    # 1-char → 0, 2-3 → 1, 4-5 → 1, 6-9 → 2, 10+ → 3
    pos = max(0, min(int(length * 0.3), 3))
    return pos


def split_word_around(word: str, idx: int):
    """Return (before, letter, after) tuple for the focal letter."""
    clean = word.lstrip(".,!?;:\"'()-")
    prefix = word[: len(word) - len(clean)]         # leading punctuation
    if idx >= len(clean):
        idx = max(0, len(clean) - 1)
    before = prefix + clean[:idx]
    letter = clean[idx]
    after  = clean[idx + 1:]
    return before, letter, after


# ─── Main App ─────────────────────────────────────────────────────────────────

class SpeedReaderApp:
    FONT_FAMILY = "Courier New"
    BG         = "#0d0d0d"
    FG         = "#e8e8e8"
    ACCENT     = "#ff3c3c"   # the focal red letter
    DIM        = "#555555"
    PANEL_BG   = "#161616"
    BTN_BG     = "#222222"
    BTN_FG     = "#cccccc"
    BTN_HOV    = "#333333"

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Speed Reader — RSVP Trainer")
        self.root.configure(bg=self.BG)
        self.root.minsize(780, 560)

        self._words: list[str] = []
        self._word_positions: list[tuple[int,int]] = []  # (start_char, end_char)
        self._index  = 0
        self._running = False
        self._paused  = False
        self._thread: threading.Thread | None = None
        self._wpm    = tk.IntVar(value=300)
        self._ramp   = tk.BooleanVar(value=False)
        self._progress = tk.DoubleVar(value=0.0)

        self._build_ui()

    # ── UI construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Title bar ──
        header = tk.Frame(self.root, bg=self.BG)
        header.pack(fill="x", padx=24, pady=(18, 0))
        tk.Label(header, text="S P E E D   R E A D E R", font=(self.FONT_FAMILY, 11, "bold"),
                 bg=self.BG, fg=self.ACCENT).pack(side="left")
        tk.Label(header, text="RSVP Trainer — eliminate subvocalization",
                 font=(self.FONT_FAMILY, 9), bg=self.BG, fg=self.DIM).pack(side="left", padx=12)

        # ── Text input ──
        input_frame = tk.LabelFrame(self.root, text=" Paste your text ",
                                    font=(self.FONT_FAMILY, 9), bg=self.PANEL_BG,
                                    fg=self.DIM, bd=1, relief="flat")
        input_frame.pack(fill="both", expand=True, padx=24, pady=(12, 0))

        self.text_input = scrolledtext.ScrolledText(
            input_frame, height=6, wrap="word",
            font=(self.FONT_FAMILY, 10), bg="#111111", fg=self.FG,
            insertbackground=self.ACCENT, relief="flat", bd=8,
            selectbackground="#2a2a2a"
        )
        self.text_input.pack(fill="both", expand=True, padx=4, pady=4)
        self.text_input.insert("1.0", self._placeholder())
        # Tag for the currently flashing word
        self.text_input.tag_config(
            "current_word",
            background="#ff3c3c", foreground="#0d0d0d",
            font=(self.FONT_FAMILY, 10, "bold")
        )

        # ── Controls row ──
        ctrl = tk.Frame(self.root, bg=self.BG)
        ctrl.pack(fill="x", padx=24, pady=(10, 0))

        # Speed preset dropdown
        tk.Label(ctrl, text="Speed:", font=(self.FONT_FAMILY, 9),
                 bg=self.BG, fg=self.DIM).pack(side="left")
        self.speed_var = tk.StringVar(value=list(SPEED_PRESETS)[0])
        speed_menu = ttk.Combobox(ctrl, textvariable=self.speed_var,
                                  values=list(SPEED_PRESETS), state="readonly",
                                  width=22, font=(self.FONT_FAMILY, 9))
        speed_menu.pack(side="left", padx=(4, 16))
        speed_menu.bind("<<ComboboxSelected>>", self._on_speed_select)

        # Ramp checkbox
        tk.Checkbutton(ctrl, text="Auto-ramp (300→900)", variable=self._ramp,
                       font=(self.FONT_FAMILY, 9), bg=self.BG, fg=self.FG,
                       selectcolor=self.BG, activebackground=self.BG,
                       activeforeground=self.FG).pack(side="left", padx=(0, 16))

        # Buttons
        for (label, cmd, fg) in [
            ("▶  START",  self._start,  "#44cc44"),
            ("⏸  PAUSE",  self._pause,  "#ccaa00"),
            ("⏹  STOP",   self._stop,   "#cc4444"),
        ]:
            b = tk.Button(ctrl, text=label, command=cmd,
                          font=(self.FONT_FAMILY, 9, "bold"),
                          bg=self.BTN_BG, fg=fg, activebackground=self.BTN_HOV,
                          relief="flat", bd=0, padx=12, pady=5, cursor="hand2")
            b.pack(side="left", padx=4)

        # ── Display panel ──
        disp = tk.Frame(self.root, bg=self.PANEL_BG, bd=0)
        disp.pack(fill="both", expand=True, padx=24, pady=(12, 0))

        # Guide lines
        guide_frame = tk.Frame(disp, bg=self.PANEL_BG)
        guide_frame.pack(expand=True)

        self.lbl_before = tk.Label(guide_frame, text="", anchor="e",
                                   font=(self.FONT_FAMILY, 36),
                                   bg=self.PANEL_BG, fg=self.FG, width=14)
        self.lbl_before.pack(side="left")

        # Focal letter + underline
        focal = tk.Frame(guide_frame, bg=self.PANEL_BG)
        focal.pack(side="left")
        self.lbl_focal = tk.Label(focal, text="",
                                  font=(self.FONT_FAMILY, 36, "bold"),
                                  bg=self.PANEL_BG, fg=self.ACCENT)
        self.lbl_focal.pack()
        tk.Frame(focal, bg=self.ACCENT, height=3, width=28).pack()

        self.lbl_after = tk.Label(guide_frame, text="", anchor="w",
                                  font=(self.FONT_FAMILY, 36),
                                  bg=self.PANEL_BG, fg=self.FG, width=14)
        self.lbl_after.pack(side="left")

        # Vertical guide line (top)
        tk.Frame(disp, bg=self.ACCENT, width=2, height=14).place(
            relx=0.5, rely=0.0, anchor="n")

        # ── Progress & stats ──
        bottom = tk.Frame(self.root, bg=self.BG)
        bottom.pack(fill="x", padx=24, pady=(8, 16))

        self.progress_bar = ttk.Progressbar(bottom, variable=self._progress,
                                            maximum=100, length=400)
        self.progress_bar.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.lbl_stats = tk.Label(bottom, text="0 / 0 words  •  0 WPM",
                                  font=(self.FONT_FAMILY, 9), bg=self.BG, fg=self.DIM)
        self.lbl_stats.pack(side="left")

        # Style the combobox
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TCombobox", fieldbackground="#111", background="#111",
                        foreground=self.FG, arrowcolor=self.DIM)
        style.configure("TProgressbar", troughcolor="#1a1a1a",
                        background=self.ACCENT, thickness=6)

    # ── Callbacks ───────────────────────────────────────────────────────────

    def _placeholder(self) -> str:
        return (
            "Paste any text here and hit START. Your visual cortex can handle "
            "far more than 200 words per minute — this trainer will prove it. "
            "The red letter is your focal anchor; let words wash in as shapes, "
            "not sounds."
        )

    def _on_speed_select(self, _evt=None):
        preset = self.speed_var.get()
        self._wpm.set(SPEED_PRESETS[preset])

    def _display_word(self, word: str):
        idx = highlight_index(word)
        before, letter, after = split_word_around(word, idx)
        self.lbl_before.config(text=before)
        self.lbl_focal.config(text=letter)
        self.lbl_after.config(text=after)

    def _clear_display(self):
        for lbl in (self.lbl_before, self.lbl_focal, self.lbl_after):
            lbl.config(text="")

    def _highlight_text_word(self, word_idx: int):
        """Highlight the current word in the source text box and scroll to it."""
        self.text_input.tag_remove("current_word", "1.0", "end")
        if word_idx < 0 or word_idx >= len(self._word_positions):
            return
        start_char, end_char = self._word_positions[word_idx]
        # Convert char offsets to tkinter line.col indices
        start_idx = f"1.0 + {start_char} chars"
        end_idx   = f"1.0 + {end_char} chars"
        self.text_input.tag_add("current_word", start_idx, end_idx)
        self.text_input.see(start_idx)  # auto-scroll

    def _update_stats(self, idx: int, total: int, wpm: int):
        pct = (idx / total * 100) if total else 0
        self._progress.set(pct)
        self.lbl_stats.config(
            text=f"{idx} / {total} words  •  {wpm} WPM"
        )

    # ── Playback thread ─────────────────────────────────────────────────────

    def _run(self):
        words   = self._words
        total   = len(words)
        ramp    = self._ramp.get()
        base_wpm = self._wpm.get()

        ramp_step_size = max(1, total // len(RAMP_MODE_STEPS)) if ramp else 0

        idx = self._index
        while idx < total and self._running:
            # Handle pause
            while self._paused and self._running:
                time.sleep(0.05)

            if not self._running:
                break

            # Determine current WPM
            if ramp:
                step  = min(idx // ramp_step_size, len(RAMP_MODE_STEPS) - 1)
                wpm   = RAMP_MODE_STEPS[step]
            else:
                wpm = base_wpm

            delay = 60.0 / wpm

            word = words[idx]
            self.root.after(0, self._display_word, word)
            self.root.after(0, self._highlight_text_word, idx)
            self.root.after(0, self._update_stats, idx + 1, total, wpm)

            # Slightly longer pause on sentence-ending punctuation
            extra = 1.8 if word[-1] in ".!?" else (1.3 if word[-1] in ",;:" else 1.0)
            time.sleep(delay * extra)

            idx += 1
            self._index = idx

        # Done
        if self._running and idx >= total:
            self.root.after(0, self._on_complete)

    def _on_complete(self):
        self._running = False
        self.text_input.tag_remove("current_word", "1.0", "end")
        self.lbl_before.config(text="")
        self.lbl_focal.config(text="✓", fg=self.ACCENT)
        self.lbl_after.config(text="")
        self.lbl_stats.config(text=f"Complete! {len(self._words)} words read.")
        self._progress.set(100)

    # ── Controls ────────────────────────────────────────────────────────────

    def _start(self):
        if self._running and not self._paused:
            return  # already running

        if self._paused:
            self._paused = False
            return

        raw = self.text_input.get("1.0", "end").strip()
        if not raw or raw == self._placeholder().strip():
            messagebox.showwarning("No text", "Please paste some text first.")
            return

        tokens = tokenize_with_positions(raw)
        self._words          = [t[0] for t in tokens]
        self._word_positions = [(t[1], t[2]) for t in tokens]
        self._index   = 0
        self._running = True
        self._paused  = False
        self._on_speed_select()

        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _pause(self):
        if self._running:
            self._paused = not self._paused

    def _stop(self):
        self._running = False
        self._paused  = False
        self._index   = 0
        self._clear_display()
        self.text_input.tag_remove("current_word", "1.0", "end")
        self._progress.set(0)
        self.lbl_stats.config(text="0 / 0 words  •  0 WPM")


# ─── Entry point ──────────────────────────────────────────────────────────────

def main():
    root = tk.Tk()
    root.geometry("860x560")
    app = SpeedReaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
