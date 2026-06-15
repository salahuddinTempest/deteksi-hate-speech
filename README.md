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

Aplikasi web untuk mendeteksi ujaran kebencian (hate speech) dalam teks Bahasa Indonesia-Inggris campuran menggunakan algoritma **Support Vector Machine (SVM)**.

## Fitur
- Deteksi otomatis hate speech vs non-hate speech
- Preprocessing teks lengkap (cleaning, normalization, stemming)
- Confidence score untuk setiap prediksi
- Riwayat analisis
- Antarmuka responsif dan modern

## Teknologi
- **Model**: SVM dengan TF-IDF Vectorizer
- **Backend**: Flask + Gunicorn
- **Frontend**: HTML/CSS/JS
