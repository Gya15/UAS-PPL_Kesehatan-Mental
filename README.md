# 🧠 Aplikasi Kesehatan Mental (UAS PPL)

Aplikasi Kesehatan Mental berbasis Web dan Desktop yang dirancang untuk mendeteksi tingkat stres berdasarkan aktivitas harian, serta memberikan analisis mendalam dan saran yang dipersonalisasi menggunakan AI (Gemini).

## 📂 Penjelasan Struktur Folder & File (Untuk Dosen)

Berikut adalah struktur penyusun aplikasi ini:

- **`app.py`** : Jantung utama aplikasi (Backend). Di sini terdapat logika server (menggunakan Flask), pengaturan database, sistem Login/Register, serta integrasi pemanggilan AI Gemini untuk analisis cerita pengguna.
- **`main_desktop.py`** : File jembatan yang mengubah website Flask menjadi Aplikasi Desktop interaktif menggunakan library `webview`.
- **`Stress_detection_model.py`** : Script Data Science / Machine Learning. File ini digunakan untuk melatih (training) model prediksi stres menggunakan algoritma *Random Forest* dari dataset CSV.
- **`*.pkl` (`stress_model.pkl`, `scaler.pkl`, `label_encoder.pkl`)** : File "otak" buatan. Ini adalah hasil akhir dari training Machine Learning yang sudah disimpan agar aplikasi tidak perlu melakukan training ulang setiap kali dijalankan.
- **`templates/`** : Folder antarmuka pengguna (Frontend HTML). Berisi halaman muka (`index.html`), `dashboard.html`, `login.html`, `register.html`, dan `profile.html`.
- **`static/`** : Folder penyimpan aset tambahan, seperti desain warna `css/style.css`, logika interaktif `js/script.js`, dan foto profil yang diunggah pengguna.
- **`requirements.txt`** : Daftar belanjaan library Python yang wajib di-*install* agar aplikasi dapat berjalan (seperti Flask, scikit-learn, dll).
- **`.env.example`** : Contoh file konfigurasi rahasia. Digunakan sebagai patokan untuk memasukkan API Key Gemini.

---

## 🚀 Panduan Instalasi & Penggunaan (Untuk Teman Kelompok)

Jika teman Anda ingin menjalankan proyek ini di laptop mereka setelah mengunduhnya dari GitHub, ikuti langkah-langkah berikut:

### 1. Unduh Proyek (Clone)
Buka terminal/Command Prompt dan jalankan:
```bash
git clone https://github.com/Gya15/UAS-PPL_Kesehatan-Mental.git
cd UAS-PPL_Kesehatan-Mental
```

### 2. Siapkan Environment (Sangat Disarankan)
Untuk menghindari bentrok dengan library aplikasi Python lainnya di laptop:
```bash
# Membuat virtual environment bernama .venv
python -m venv .venv

# Mengaktifkan environment (Windows)
.venv\Scripts\activate

# Mengaktifkan environment (Mac/Linux)
source .venv/bin/activate
```

### 3. Install Library yang Dibutuhkan
Setelah environment aktif (ada tulisan `(.venv)` di terminal), jalankan:
```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Kunci AI (API Key)
Aplikasi ini membutuhkan akses ke AI Google Gemini.
1. Buat file baru di dalam folder utama dengan nama persis: **`.env`** (titik env).
2. Buka file tersebut dan masukkan baris berikut:
```env
GEMINI_API_KEY=masukkan_api_key_anda_disini
```
*(Catatan: Anda bisa mendapatkan API Key gratis dari Google AI Studio).*

### 5. Jalankan Aplikasi!
**Pilihan A: Versi Web (Browser)**
```bash
python app.py
```
Lalu buka browser dan kunjungi `http://127.0.0.1:5000/`

**Pilihan B: Versi Desktop (Aplikasi Standalone)**
Pastikan server Web (`app.py`) **TIDAK** sedang berjalan agar tidak bentrok, lalu jalankan:
```bash
python main_desktop.py
```
