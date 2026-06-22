---
title: Sistem Deteksi Hate Speech
emoji: 🛡️
colorFrom: indigo
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
---

# Sistem Deteksi Hate Speech

Aplikasi web untuk mendeteksi ujaran kebencian (hate speech) dalam teks Bahasa Indonesia-Inggris campuran menggunakan algoritma **Support Vector Machine (SVM)** dan **Random Forest**.

---

## System Requirements

### Minimum Hardware
| Komponen | Minimum | Rekomendasi |
|----------|---------|-------------|
| CPU | 2 core | 4 core |
| RAM | 2 GB | 4 GB |
| Storage | 1 GB | 2 GB |
| Internet | Diperlukan saat install | — |

### Software
| Komponen | Versi |
|----------|-------|
| Python | 3.10+ |
| pip | Latest |
| Docker (opsional) | Latest |

---

## Tools & Technologies

### Backend
| Tool | Fungsi | Versi |
|------|--------|-------|
| **Flask** | Web framework | ≥ 3.0.0 |
| **Gunicorn** | WSGI HTTP server (production) | ≥ 21.2.0 |
| **Scikit-learn** | Machine learning library (SVM & Random Forest) | 1.6.1 |
| **NLTK** | Natural Language Processing (tokenisasi, stopwords) | ≥ 3.8 |
| **Sastrawi** | Stemming Bahasa Indonesia | ≥ 1.0.1 |
| **Joblib** | Model serialization (.joblib) | ≥ 1.3.0 |
| **NumPy** | Numerical computation | Latest |

### Frontend
| Tool | Fungsi |
|------|--------|
| **HTML5** | Struktur halaman |
| **CSS3** | Desain antarmuka (OKLCH color system) |
| **Vanilla JavaScript** | Interaktivitas (tanpa framework) |

### Machine Learning
| Komponen | Detail |
|----------|--------|
| **Algoritma** | Support Vector Machine (SVM), Random Forest |
| **Vectorizer** | TF-IDF (Term Frequency-Inverse Document Frequency) |
| **Preprocessing** | Cleaning, Case Folding, Normalization, Tokenization, Stopword Removal, Stemming |
| **Output** | Binary classification: HATE SPEECH (1) / NOT HATE SPEECH (0) |

### Deployment
| Tool | Fungsi |
|------|--------|
| **Docker** | Containerization |
| **Hugging Face Spaces** | Hosting & deployment |

---

## Cara Penggunaan

### 1. Install Dependensi

```bash
pip install -r requirements.txt
```

### 2. Jalankan Aplikasi (Development)

```bash
python app.py
```

Aplikasi akan berjalan di `http://localhost:7860`

### 3. Jalankan dengan Gunicorn (Production)

```bash
gunicorn --bind 0.0.0.0:7860 --workers 2 --timeout 120 app:app
```

### 4. Jalankan dengan Docker

```bash
# Build image
docker build -t hate-speech-detector .

# Run container
docker run -p 7860:7860 hate-speech-detector
```

Aplikasi akan berjalan di `http://localhost:7860`

### 5. Deploy ke Hugging Face Spaces(gaperlu karena sudah di deploy)

```bash
# Install HF CLI
pip install huggingface_hub

# Login
huggingface-cli login

# Upload files
huggingface-cli upload Wafha/deteksi_ujaran_kebencian --repo-type space .
```

---

## API Endpoints

### `GET /`
Halaman utama antarmuka web.

### `POST /predict`
Melakukan prediksi hate speech.

**Request Body (JSON):**
```json
{
  "text": "teks yang ingin dianalisis",
  "model": "svm"
}
```

**Parameter:**
| Field | Tipe | Wajib | Deskripsi |
|-------|------|-------|-----------|
| `text` | string | Ya | Teks yang akan dianalisis |
| `model` | string | Tidak | Pilihan model: `svm` (default) atau `rf` |

**Response (JSON):**
```json
{
  "success": true,
  "original_text": "teks asli",
  "processed_text": "teks setelah preprocessing",
  "prediction": 0,
  "label": "NOT HATE SPEECH",
  "confidence": 87.5,
  "model_used": "svm",
  "model_label": "SVM",
  "model_full_name": "Support Vector Machine"
}
```

### `GET /api/models`
Mengembalikan daftar model yang tersedia.

### `GET /api/health`
Health check endpoint.

---

## Preprocessing Pipeline

Teks melewati tahap preprocessing berikut (urutan harus sama dengan pipeline training):

1. **Cleaning** — Hapus username, link, emoji, emotikon, simbol, angka, karakter berulang, newline
2. **Case Folding** — Ubah ke lowercase
3. **Normalization** — Ganti kata tidak baku dengan kata baku (menggunakan `kamus/kamuskatabaku.json`)
4. **Tokenization** — Pecah teks menjadi list kata
5. **Stopword Removal** — Hapus kata umum (kecuali kata negasi: tidak, bukan, belum, jangan, dll.)
6. **Stemming** — Kembalikan kata ke bentuk dasar (menggunakan Sastrawi Stemmer)

---

## Struktur Proyek

```
.
├── app.py                    # Backend Flask (seluruh logic)
├── requirements.txt          # Dependensi Python
├── Dockerfile                # Konfigurasi Docker
├── .dockerignore             # File yang diabaikan saat build
├── README.md                 # Dokumentasi ini
├── DESIGN.md                 # Design system (OKLCH colors)
├── PRODUCT.md                # Spesifikasi produk
├── templates/
│   └── index.html            # Halaman utama (single-page UI)
├── static/
│   └── css/
│       └── style.css         # Stylesheet
├── models/
│   ├── svm_model_full.joblib # Model SVM (pre-trained)
│   └── rf_model_full.joblib  # Model Random Forest (pre-trained)
├── kamus/
│   └── kamuskatabaku.xlsx    # Kamus normalisasi (generate dari Excel)
├── convert_kamus.py          # Script konversi kamus Excel → JSON
└── project/                  # Notebook Colab (referensi training)
```

---

## Generate Kamus Normalisasi

Jika file `kamus/kamuskatabaku.json` belum ada:

```bash
python convert_kamus.py path/to/kamuskatabaku.xlsx
```

Aplikasi akan tetap berjalan tanpa kamus (normalization dilewati).

---

## Catatan Penting

- **Sastrawi Stemmer** membutuhkan ~20 detik untuk inisialisasi pertama kali
- **Port default** adalah 7860 (konvensi Hugging Face Spaces). Override dengan env var `PORT`
- **Kata negasi** (tidak, bukan, belum, jangan, nggak, dll.) **tidak dihapus** dari stopword karena penting untuk deteksi makna
- **Tidak ada test suite** dalam repository ini
