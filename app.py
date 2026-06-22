# -*- coding: utf-8 -*-
"""
Sistem Deteksi Hate Speech - Flask Web Application
Mendukung dua model: SVM (Support Vector Machine) dan Random Forest.
Teks Bahasa Indonesia-Inggris campuran.
"""

import os
import re
import json
import joblib
import numpy as np
from flask import Flask, render_template, request, jsonify

print("[STARTUP] Memuat dependensi...", flush=True)

# --- NLTK Setup ---
import nltk

# Set NLTK data path relative to app directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NLTK_DATA_DIR = os.path.join(BASE_DIR, "nltk_data")
os.makedirs(NLTK_DATA_DIR, exist_ok=True)
nltk.data.path.insert(0, NLTK_DATA_DIR)

# Download required NLTK data
print("[STARTUP] Mengunduh data NLTK...", flush=True)
nltk.download("punkt", download_dir=NLTK_DATA_DIR, quiet=True)
nltk.download("punkt_tab", download_dir=NLTK_DATA_DIR, quiet=True)
nltk.download("stopwords", download_dir=NLTK_DATA_DIR, quiet=True)

from nltk.corpus import stopwords
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

# --- Initialize Flask App ---
app = Flask(__name__)

# ============================================================
# MODEL LOADING — Both SVM and Random Forest pipelines
# ============================================================

MODELS_DIR = os.path.join(BASE_DIR, "models")

MODEL_REGISTRY = {
    "svm": {
        "path": os.path.join(MODELS_DIR, "svm_model_full.joblib"),
        "label": "SVM",
        "full_name": "Support Vector Machine",
        "loaded": None,
        "available": False,
    },
    "rf": {
        "path": os.path.join(MODELS_DIR, "rf_model_full.joblib"),
        "label": "Random Forest",
        "full_name": "Random Forest",
        "loaded": None,
        "available": False,
    },
}

def load_models():
    """Load both model pipelines at startup.
    Each .joblib must be an sklearn Pipeline([TfidfVectorizer, Classifier]).
    """
    for key, info in MODEL_REGISTRY.items():
        if not os.path.exists(info["path"]):
            print(f"[STARTUP] Model {info['label']} tidak ditemukan di: {info['path']}", flush=True)
            continue

        try:
            model_obj = joblib.load(info["path"])

            if not (hasattr(model_obj, "predict") and hasattr(model_obj, "steps")):
                info["available"] = False
                print(
                    f"[STARTUP] Model {info['label']} bukan Pipeline. "
                    f"Simpan dari Colab: Pipeline([('tfidf', tfidf), ('{key}', model)]). "
                    f"Dilewati.",
                    flush=True,
                )
                continue

            vectorizer = model_obj.steps[0][1]
            vocab_size = len(vectorizer.vocabulary_) if hasattr(vectorizer, "vocabulary_") else 0
            info["loaded"] = model_obj
            info["available"] = True
            print(f"[STARTUP] Model {info['label']} OK ({vocab_size} features)", flush=True)

        except Exception as e:
            info["available"] = False
            print(f"[STARTUP] Gagal memuat model {info['label']}: {e}", flush=True)

print("[STARTUP] Memuat model...", flush=True)
load_models()

available_models = [k for k, v in MODEL_REGISTRY.items() if v["available"]]
if not available_models:
    raise RuntimeError(
        "Tidak ada model yang berhasil dimuat. Pastikan file .joblib adalah sklearn Pipeline."
    )

DEFAULT_MODEL = available_models[0]
print(f"[STARTUP] Model tersedia: {available_models}. Default: {DEFAULT_MODEL}", flush=True)


# --- Lazy-loaded Stemmer (Sastrawi takes ~20s to init) ---
_stemmer = None


def get_stemmer():
    """Lazy-load the Sastrawi stemmer on first use."""
    global _stemmer
    if _stemmer is None:
        print("[RUNTIME] Menginisialisasi Sastrawi Stemmer...", flush=True)
        factory = StemmerFactory()
        _stemmer = factory.create_stemmer()
        print("[RUNTIME] Stemmer siap!", flush=True)
    return _stemmer


# --- Stopword Setup ---
stop_words = set(stopwords.words("indonesian"))
negation_words = {
    "tidak", "tak", "bukan", "belum", "jangan",
    "enggak", "nggak", "ga", "gak", "kurang",
    "tanpa", "gasi"
}
stop_words = stop_words - negation_words

# --- Load Normalization Dictionary ---
KAMUS_PATH = os.path.join(BASE_DIR, "kamus", "kamuskatabaku.json")
kamus_tidak_baku = {}
if os.path.exists(KAMUS_PATH):
    with open(KAMUS_PATH, "r", encoding="utf-8") as f:
        kamus_tidak_baku = json.load(f)

print("[STARTUP] Server siap!", flush=True)


# ============================================================
# PREPROCESSING FUNCTIONS
# (Identik dengan pipeline training agar hasil konsisten)
# ============================================================

def remove_emoji(text):
    """Menghapus emoji dan simbol Unicode dari teks."""
    if text is not None and isinstance(text, str):
        emoji_pattern = re.compile(
            "["
            u"\U0001F600-\U0001F64F"
            u"\U0001F300-\U0001F5FF"
            u"\U0001F680-\U0001F6FF"
            u"\U0001F700-\U0001F77F"
            u"\U0001F780-\U0001F7FF"
            u"\U0001F800-\U0001F8FF"
            u"\U0001F900-\U0001F9FF"
            u"\U0001FA00-\U0001FA6F"
            u"\U0001FA70-\U0001FAFF"
            u"\U00002702-\U000027B0"
            u"\U000024C2-\U0001F251"
            u"\U0001F1E0-\U0001F1FF"
            "]+",
            flags=re.UNICODE,
        )
        return emoji_pattern.sub(r"", text)
    return text


def remove_emoticon(text):
    """Menghapus emotikon berbasis karakter seperti :) :( :v"""
    if text is not None and isinstance(text, str):
        emoticon_pattern = r"[:;=8xX][-^o*]?[)(DPpOo3|/\\]"
        return re.sub(emoticon_pattern, "", text)
    return text


def remove_username(text):
    """Menghapus mention (@username)."""
    return re.sub(r"@\w+", "", text)


def remove_links(text):
    """Menghapus URL / link."""
    return re.sub(r"http\S+|www\S+|https\S+", "", text, flags=re.MULTILINE)


def remove_symbols(text):
    """Menghapus simbol selain huruf dan angka."""
    if text is not None and isinstance(text, str):
        return re.sub(r"[^a-zA-Z0-9\s]", "", text)
    return text


def remove_numbers(text):
    """Menghapus angka."""
    return re.sub(r"\d+", "", text)


def remove_repeated_chars(text):
    """Menghapus karakter berulang (misal: 'aaaaaa' → 'a')."""
    return re.sub(r"(.)\1{2,}", r"\1", text)


def remove_newline(text):
    """Mengubah newline menjadi spasi."""
    return text.replace("\n", " ").replace("\r", " ")


def remove_extra_whitespace(text):
    """Menghapus spasi berlebihan."""
    return re.sub(r"\s+", " ", text).strip()


def clean_text(text):
    """Pipeline pembersihan teks lengkap."""
    text = remove_username(text)
    text = remove_links(text)
    text = remove_emoji(text)
    text = remove_emoticon(text)
    text = remove_symbols(text)
    text = remove_numbers(text)
    text = remove_repeated_chars(text)
    text = remove_newline(text)
    text = remove_extra_whitespace(text)
    return text


def case_folding(text):
    """Mengubah teks menjadi lowercase."""
    if isinstance(text, str):
        return text.lower()
    return text


def normalize_text(text):
    """Mengganti kata tidak baku dengan kata baku menggunakan kamus."""
    if isinstance(text, str) and kamus_tidak_baku:
        words = text.split()
        replaced_words = []
        for word in words:
            if word in kamus_tidak_baku:
                baku_word = kamus_tidak_baku[word]
                if isinstance(baku_word, str) and all(
                    char.isalpha() for char in baku_word
                ):
                    replaced_words.append(baku_word)
                else:
                    replaced_words.append(word)
            else:
                replaced_words.append(word)
        return " ".join(replaced_words)
    return text


def tokenize(text):
    """Tokenisasi teks menjadi list kata."""
    return text.split()


def remove_stopwords(tokens):
    """Menghapus stopword dari list token."""
    return [word for word in tokens if word not in stop_words]


def stem_text(tokens):
    """Stemming setiap kata ke bentuk dasarnya."""
    s = get_stemmer()
    return [s.stem(word) for word in tokens]


def preprocess(text):
    """
    Pipeline preprocessing lengkap dari teks mentah → teks siap prediksi.
    Urutan identik dengan proses training.
    """
    text = clean_text(text)
    text = case_folding(text)
    text = normalize_text(text)
    tokens = tokenize(text)
    tokens = remove_stopwords(tokens)
    tokens = stem_text(tokens)
    return " ".join(tokens)


# ============================================================
# PREDICTION HELPERS
# ============================================================

def get_confidence(model_pipeline, processed_text, model_key):
    """
    Menghitung confidence score berdasarkan tipe model:
    - SVM: menggunakan decision_function → sigmoid
    - RF : menggunakan predict_proba → max probability
    """
    try:
        classifier = model_pipeline.steps[-1][1]

        # Random Forest → predict_proba
        if hasattr(classifier, "predict_proba"):
            proba = model_pipeline.predict_proba([processed_text])[0]
            return float(max(proba))

        # SVM linear → decision_function → sigmoid
        if hasattr(model_pipeline, "decision_function"):
            decision = model_pipeline.decision_function([processed_text])[0]
            return float(1 / (1 + np.exp(-abs(decision))))

    except Exception:
        pass
    return 0.0


# ============================================================
# FLASK ROUTES
# ============================================================

@app.route("/")
def index():
    """Halaman utama."""
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    """API endpoint untuk prediksi hate speech dengan pilihan model."""
    try:
        data = request.get_json()
        if not data or "text" not in data:
            return jsonify({"error": "Teks tidak boleh kosong"}), 400

        raw_text = data["text"].strip()
        if not raw_text:
            return jsonify({"error": "Teks tidak boleh kosong"}), 400

        # Pilih model — default ke model pertama yang tersedia
        requested_model = data.get("model", DEFAULT_MODEL).lower()
        if requested_model not in MODEL_REGISTRY:
            return jsonify({"error": f"Model '{requested_model}' tidak dikenal. Gunakan: {list(MODEL_REGISTRY.keys())}"}), 400

        model_info = MODEL_REGISTRY[requested_model]
        if not model_info["available"]:
            return jsonify({"error": f"Model '{model_info['label']}' tidak tersedia."}), 503

        model_pipeline = model_info["loaded"]

        # Preprocessing
        processed_text = preprocess(raw_text)

        if not processed_text.strip():
            return jsonify({
                "error": "Teks tidak mengandung kata yang dapat dianalisis setelah preprocessing"
            }), 400

        # Prediksi
        prediction = model_pipeline.predict([processed_text])[0]

        # Confidence score
        confidence = get_confidence(model_pipeline, processed_text, requested_model)

        label_map = {0: "NOT HATE SPEECH", 1: "HATE SPEECH"}
        label = label_map.get(int(prediction), "UNKNOWN")

        return jsonify({
            "success": True,
            "original_text": raw_text,
            "processed_text": processed_text,
            "prediction": int(prediction),
            "label": label,
            "confidence": round(confidence * 100, 2),
            "model_used": requested_model,
            "model_label": model_info["label"],
            "model_full_name": model_info["full_name"],
        })

    except Exception as e:
        return jsonify({"error": f"Terjadi kesalahan: {str(e)}"}), 500


@app.route("/api/models", methods=["GET"])
def get_models():
    """Mengembalikan daftar model yang tersedia."""
    models_list = []
    for key, info in MODEL_REGISTRY.items():
        models_list.append({
            "key": key,
            "label": info["label"],
            "full_name": info["full_name"],
            "available": info["available"],
        })
    return jsonify({
        "models": models_list,
        "default": DEFAULT_MODEL,
        "available_keys": available_models,
    })


@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "models": {
            key: {
                "available": info["available"],
                "label": info["label"],
            }
            for key, info in MODEL_REGISTRY.items()
        },
        "default_model": DEFAULT_MODEL,
    })


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    app.run(host="0.0.0.0", port=port, debug=False)
