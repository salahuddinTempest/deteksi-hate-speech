# AGENTS.md

## Project Overview

Flask web app that detects hate speech in Indonesian-English mixed text using SVM + TF-IDF. Deployed on Hugging Face Spaces (Docker). Single-file backend (`app.py`), single-page vanilla frontend (`templates/index.html`).

## Run Locally

```bash
pip install -r requirements.txt
python app.py
# Server starts on http://localhost:7860
```

Production: `gunicorn --bind 0.0.0.0:7860 --workers 2 --timeout 120 app:app`

## Architecture

- `app.py` — Flask app, preprocessing pipeline, prediction endpoint. This is the entire backend.
- `templates/index.html` — Single-page UI with inline JS (no build step, no framework).
- `static/css/style.css` — OKLCH color system per `DESIGN.md`.
- `models/svm_model_full.joblib` — Pre-trained SVM pipeline (TF-IDF + SVM). **Binary, not re trainable from this repo.**
- `nltk_data/` — NLTK data (punkt, stopwords). Downloaded at startup, git-ignored.
- `kamus/kamuskatabaku.json` — Normalization dictionary. **Not committed.** Generate from Excel via `python convert_kamus.py path/to/file.xlsx`.
- `project/` — Colab training notebook. Reference only, not used at runtime.

## Preprocessing Order (Critical)

The preprocessing pipeline in `app.py:209-220` must match the training pipeline exactly or predictions degrade:

1. `clean_text` — remove usernames, links, emoji, emoticons, symbols, numbers, repeated chars, newlines, extra whitespace
2. `case_folding` — lowercase
3. `normalize_text` — replace informal words with standard forms (requires `kamus/kamuskatabaku.json`)
4. `tokenize` — split on whitespace
5. `remove_stopwords` — remove Indonesian stopwords **except negation words** (tidak, bukan, belum, jangan, etc.)
6. `stem_text` — Sastrawi stemmer

If you change any preprocessing function, verify the change is idempotent and matches training behavior.

## Key Quirks

- **Sastrawi stemmer** is lazy-loaded on first request (`app.py:48-56`). Takes ~20s to init. Do not eager-load at module level.
- **Port 7860** is the default (Hugging Face Spaces convention). Override via `PORT` env var.
- **No tests, no linting, no CI** exist in this repo.
- **`kamus/` directory** is not committed. The app gracefully skips normalization if the dictionary is missing (`app.py:71-73`).
- **Negation words** are explicitly removed from the stopword list (`app.py:61-66`). Removing them from `negation_words` set will change model behavior.

## UI Conventions

- Design system in `DESIGN.md` — OKLCH colors, Inter font, 12px radius, 200ms transitions.
- Product spec in `PRODUCT.md` — clarity over decoration, verdict must be immediately obvious.
- Verdict colors: emerald green for safe, crimson for hate (OKLCH values in CSS variables).
- Impeccable design hooks run on file edits to UI files (`.claude/settings.local.json`, `.codex/hooks.json`).

## Deployment

- `Dockerfile` builds for Hugging Face Spaces: Python 3.10-slim, NLTK data pre-downloaded, gunicorn CMD.
- `.dockerignore` excludes `__pycache__`, `.venv`, `project/`, `nltk_data/` (rebuilt in container).
- Frontmatter in `README.md` is HF Spaces metadata (sdk: docker, app_port: 7860).

## Endpoints

- `GET /` — Main UI
- `POST /predict` — JSON body `{ "text": "..." }`, returns `{ prediction, label, confidence, processed_text }`
- `GET /api/health` — Returns `{ status: "ok", model_loaded: true }`
