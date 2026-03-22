# ⚡ RSVP Speed Reader

> Train your brain to read at 300–900 WPM by eliminating the one habit that's been slowing you down your entire life.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python)
![Tkinter](https://img.shields.io/badge/UI-Tkinter-lightgrey?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Windows%20%7C%20Linux-informational?style=flat-square)

---

## The Problem

You read at ~200–250 WPM right now. Not because your brain is slow — because you **subvocalize**: you silently pronounce every word in your head as you read. That inner voice is the bottleneck. It caps your reading speed at the speed of speech.

Your visual cortex can process words as shapes, not sounds. This app trains it to do exactly that.

---

## How It Works

This app uses **RSVP — Rapid Serial Visual Presentation**, the same technique used in academic reading research and professional speed-reading tools.

Words are flashed one at a time at a fixed focal point. A single letter in each word is highlighted in red — the **Optimal Recognition Point (ORP)** — positioned at roughly 30% into the word. Your eye never moves. Words flow to you.

Over time, your brain stops reaching for the inner voice and starts recognizing words as pure visual patterns. That's when the speed jumps.

---

## Features

- 🔴 **ORP focal letter** — Spritz-style red anchor letter per word so your eye stays locked
- 📈 **Speed presets** — 300, 400, 500, 600, 700, 800, 900 WPM
- 🚀 **Auto-ramp mode** — automatically accelerates from 300 → 900 WPM across your text
- ⏸ **Pause / resume** — pick up exactly where you left off
- 🔤 **Punctuation-aware pacing** — slight natural pauses after `.!?` and `,;:` to preserve comprehension
- 📊 **Live progress bar** — word count and current WPM displayed in real time
- 🖤 **Dark theme** — easy on the eyes during long sessions

---
Final Mental Model
| Stage       | Speed       | What Happens                 |
| ----------- | ----------- | ---------------------------- |
| 200 WPM     | Normal      | Full understanding           |
| 300–400 WPM | Optimized   | Efficient reading            |
| 500–700 WPM | Skimming    | Partial comprehension        |
| 800+ WPM    | Recognition | Almost no deep understanding |
---

## Getting Started

### Requirements

- Python 3.10+
- `tkinter` (see installation notes below)

### Install & Run

```bash
# Clone the repo
git clone https://github.com/yourusername/rsvp-speed-reader.git
cd rsvp-speed-reader

# Run
python speed_reader.py
```

### Installing Tkinter

**macOS (Homebrew):**
```bash
brew install python-tk@3.14   # match your Python version
```

**Ubuntu / Debian:**
```bash
sudo apt install python3-tk
```

**Windows:** Tkinter is bundled with the standard Python installer from python.org. No extra steps needed.

---

## Usage

1. Paste any text into the input box
2. Choose a starting speed from the dropdown (recommend **300 WPM** to start)
3. Optionally enable **Auto-ramp** to let the app push your speed gradually
4. Hit **▶ START** and keep your eyes on the red letter
5. Use **⏸ PAUSE** to take a break and **⏹ STOP** to reset

**Tip:** Start at 300 WPM for a few sessions. Once it feels effortless, jump to 500. Most people find a noticeable shift in focus somewhere between 500–700 WPM — that's your brain switching gears.

---

## The Science

The core principle is breaking the **subvocalization loop**:

```
Traditional reading:  Eyes → Inner voice → Brain understands
RSVP training:        Eyes → Brain understands
```

At high RSVP speeds, your inner voice simply can't keep up. Your brain is forced to process words visually. With repetition, this becomes the default mode — and comprehension follows.

> Note: RSVP is most effective for comprehension at 400–600 WPM. Above 700 WPM it works better as a training stimulus than for retaining complex material. Use high speeds to train the pattern, then apply the skill at moderate speeds for real reading.

---

## Roadmap

- [ ] Import text from `.txt` / `.pdf` files
- [ ] Comprehension quiz after each session
- [ ] Per-session WPM history and progress graph
- [ ] Adjustable font size and theme
- [ ] Browser extension version

---

## Contributing

PRs welcome. If you hit a bug or have a feature idea, open an issue.

---

## License
![License](https://img.shields.io/badge/License-CC%20BY--NC--ND%204.0-lightgrey?style=flat-square)
