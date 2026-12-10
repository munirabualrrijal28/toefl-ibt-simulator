# TOEFL iBT Simulator — 2026 Adaptive Edition

A full-stack TOEFL iBT 2026 practice simulator aligned to the official 1.0–6.0 CEFR band scale. Simulates the complete 4-section exam flow (120 questions & tasks across ~90 minutes) with two-stage adaptive difficulty routing, ETS-style dual-pane and module-based interfaces, embedded spoken audio, microphone recording, and detailed post-test review.

---

## Tech Stack

| Layer    | Technology                                                  |
| -------- | ----------------------------------------------------------- |
| Backend  | Python · FastAPI · SQLModel · SQLite                        |
| Frontend | React 19 · TypeScript · Vite · TailwindCSS 4 · Lucide React |
| Audio    | Pre-generated TTS `.wav` clips + Web Speech API fallback    |
| Database | SQLite (`toefl_simulator.db`)                               |

---

## Test Structure (2026 Format · 120 Total Items)

### 1. Reading (50 questions · Adaptive)
- **Module 1 (Router · 35 questions · 21:00):**
  - 2 × *Complete the Words* paragraphs (20 inline missing-letter gaps)
  - 4 × *Read in Daily Life* stimuli (Email, Text Chain in phone UI, Notice, Email — 10 questions)
  - 1 × *Academic Passage* with optional highlighted reference text (5 questions)
- **Adaptive Routing:** ≥ 60% on Module 1 routes to **Hard Module 2**; < 60% routes to **Standard/Easy Module 2**.
- **Module 2 (15 questions · 9:00):**
  - 1 × *Complete the Words* paragraph (10 gaps)
  - 1 × *Academic Passage* (5 questions)
- Includes **Back**, **Review Grid** (Answered / Unanswered / Not Seen), **Time Remaining**, and **End of Module** screens.

### 2. Listening (47 questions · Adaptive)
- **Module 1 (Router · 32 questions):**
  - 12 × *Listen and Choose a Response* (speaker portrait, options unlock after audio, 20s timer)
  - 3 × *Conversations* (2 questions each, 20s per question)
  - 3 × *Announcements* (2 questions each, 20s per question)
  - 2 × *Academic Talks* (4 questions each, 30s per question)
- **Module 2 (15 questions · Adaptive Hard/Easy):**
  - 5 × *Choose a Response* + 2 × *Conversations* (4q) + 1 × *Announcement* (2q) + 1 × *Academic Talk* (4q)
- Audio plays **once** automatically with volume control and click-to-play fallback if blocked by browser autoplay policy.

### 3. Writing (12 tasks · 3 Timed Modules)
- **Module 1 — Build a Sentence** (10 items · 6:00): Two-avatar dialogue with clickable/draggable word chunks, optional extra distractor word, Back, and Review.
- **Module 2 — Write an Email** (1 task · 7:00): Split-pane prompt + email editor (`To:`, `Subject:`, Cut/Paste/Undo/Redo, toggleable Word Count).
- **Module 3 — Write for an Academic Discussion** (1 task · 10:00): Professor prompt + 2 classmate posts + response editor.

### 4. Speaking (11 tasks · ~8 min)
- **Part 1 — Listen and Repeat** (7 tasks): Shared University Library scene with dynamic SVG area highlighting, spoken prompt, 880 Hz beep, live mic waveform, and 8s/10s/12s countdown.
- **Part 2 — Take an Interview** (4 tasks): Overview → Scenario narration → 4 interview prompts, immediate beep, and 45s auto-recording (0s prep time).

---

## Replacing Audio / Visual Assets

All audio and visual assets live in `frontend/public/assets/` and are referenced by `backend/test_bank.py`:
- `frontend/public/assets/audio/listening/test-1/*.wav` — Listening clips (replace with your own `.mp3`/`.wav` and update paths if changing extension).
- `frontend/public/assets/audio/speaking/test-1/*.wav` — Listen & Repeat and Interview clips.
- `frontend/public/assets/images/speaking/library-scene.svg` — Scene illustration matched to `sceneParts` boxes in `backend/test_bank.py`.
- `frontend/public/assets/images/avatars/*.svg` & `listening/*.svg` — Speaker avatars and scene cards.
- Optional `.mp4` interviewer videos can be added by setting `videoSrc` on each question in `backend/test_bank.py`.

To regenerate the default TTS `.wav` files and SVG placeholders:
```powershell
py scripts/prepare_assets.py
powershell -ExecutionPolicy Bypass -File scripts/generate_audio.ps1
```

---

## How to Run

### Backend (Zero-dependency Python stdlib server — recommended)
```powershell
py -m backend.server
```

Or with FastAPI / Uvicorn (if `backend/requirements.txt` is installed):
```powershell
pip install -r backend/requirements.txt
python -m backend.seed
uvicorn backend.main:app --reload --port 8000
```

### Frontend
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173` in your browser.
