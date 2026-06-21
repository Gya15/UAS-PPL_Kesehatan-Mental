from flask import Flask, request, jsonify, render_template, redirect, url_for, flash
import joblib
import pandas as pd
import traceback
import json
import os
import requests
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

# AI & Env
import google.generativeai as genai
import sys
import sklearn # Required for PyInstaller to bundle scikit-learn for unpickling
from dotenv import load_dotenv

def get_resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

def get_data_path():
    """ Get path for persistent data (like database) """
    app_data = os.path.join(os.path.expanduser('~'), 'AppData', 'Local', 'MentalHealthApp')
    os.makedirs(app_data, exist_ok=True)
    return app_data

load_dotenv(get_resource_path('.env'))

app = Flask(__name__, 
            template_folder=get_resource_path('templates'),
            static_folder=get_resource_path('static'))
app.config['SECRET_KEY'] = 'sangat_rahasia_123'

db_path = os.path.join(get_data_path(), 'database.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = "Silakan login untuk mengakses halaman ini."

# Configure Gemini
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if GEMINI_API_KEY and GEMINI_API_KEY != 'taruh_api_key_anda_disini':
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("Warning: GEMINI_API_KEY belum dikonfigurasi. Akan menggunakan saran default.")

# Load models and preprocessing objects
model, scaler, encoder = None, None, None
try:
    model_path = get_resource_path('stress_model.pkl')
    scaler_path = get_resource_path('scaler.pkl')
    encoder_path = get_resource_path('label_encoder.pkl')
    
    if not os.path.exists(model_path):
        print(f"CRITICAL ERROR: Model file not found at {model_path}")
    
    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    encoder = joblib.load(encoder_path)
    print("Models loaded successfully.")
except Exception as e:
    import traceback
    print(f"Error loading models: {e}")
    traceback.print_exc()

FEATURES = [
    'Jam_Tidur',
    'Screen_Time_Jam',
    'Aktivitas_Harian_Numerik',
    'Jumlah_Komunikasi',
    'Kualitas_Tidur_Numerik'
]

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    
    # Biodata
    nama_lengkap = db.Column(db.String(150), nullable=True)
    tanggal_lahir = db.Column(db.String(50), nullable=True)
    pekerjaan = db.Column(db.String(150), nullable=True)
    foto_profil = db.Column(db.String(250), nullable=True, default='default.png')
    
    # Personalisasi AI
    hobi = db.Column(db.String(300), nullable=True)
    kesukaan = db.Column(db.String(300), nullable=True)
    tidak_disuka = db.Column(db.String(300), nullable=True)
    
    histories = db.relationship('History', backref='user', lazy=True)

class History(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    jam_tidur = db.Column(db.Float)
    screen_time = db.Column(db.Float)
    aktivitas = db.Column(db.Integer)
    komunikasi = db.Column(db.Integer)
    kualitas_tidur = db.Column(db.Integer)
    cerita = db.Column(db.Text, nullable=True)
    tipe_stres = db.Column(db.String(100), nullable=True)
    prediction = db.Column(db.String(50))
    prob_rendah = db.Column(db.Float)
    prob_sedang = db.Column(db.Float)
    prob_tinggi = db.Column(db.Float)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Generate Explanation and Recommendation
def get_ai_recommendation(data, prediction, cerita):
    jam_tidur = float(data.get('jam_tidur', 0))
    screen_time = float(data.get('screen_time', 0))
    aktivitas = int(data.get('aktivitas', 0))
    kualitas_tidur = int(data.get('kualitas_tidur', 0))
    
    hobi = current_user.hobi or "Belum diisi"
    kesukaan = current_user.kesukaan or "Belum diisi"
    tidak_disuka = current_user.tidak_disuka or "Belum diisi"
    
    # 1. Attempt using Gemini AI
    try:
        if GEMINI_API_KEY and GEMINI_API_KEY != 'taruh_api_key_anda_disini':
            generative_model = genai.GenerativeModel('gemini-3.5-flash')
            prompt = f"""
            Sebagai konselor kesehatan mental yang empatik, berikan analisis mendalam.
            Profil pengguna:
            - Jam tidur: {jam_tidur} jam
            - Screen time: {screen_time} jam
            - Tingkat aktivitas fisik (1-5): {aktivitas}
            - Kualitas tidur (1-5): {kualitas_tidur}
            - Hasil prediksi tingkat stres dari sistem: {prediction}
            
            Keluh Kesah/Cerita Pengguna (Jika ada): "{cerita}"
            
            Kustomisasi Personalisasi:
            - Hobi pengguna: {hobi}
            - Hal yang disukai pengguna: {kesukaan}
            - Hal yang TIDAK disukai pengguna: {tidak_disuka}
            
            TUGAS ANDA:
            1. Analisis cerita pengguna untuk menyimpulkan akar masalah/kategori stres yang spesifik (misal: "Stres Pekerjaan", "Stres Akademik/Kuliah", "Stres Hubungan", "Stres Finansial", "Kecemasan Umum", atau "Tidak Ada Stres" jika mereka merasa baik). Jika cerita kosong, simpulkan sebagai "Stres Umum".
            2. Berikan saran yang mengaitkan cerita mereka (jika ada), hobi, kesukaan, dan hindari ketidaksukaan mereka.
            
            Berikan respons dalam bahasa Indonesia dengan format JSON murni seperti ini (tanpa format markdown apapun):
            {{
                "tipe_stres": "Kategori spesifik (Maksimal 3-4 kata)",
                "penjelasan": ["Satu atau dua kalimat alasan empatik menganalisis cerita dan data fisiknya"],
                "saran": ["Saran 1 yang praktis terkait cerita/hobi", "Saran 2 yang suportif"]
            }}
            """
            
            response = generative_model.generate_content(prompt)
            text = response.text.strip()
            
            # Clean markdown JSON block if present
            if text.startswith("```json"):
                text = text[7:-3].strip()
            elif text.startswith("```"):
                text = text[3:-3].strip()
            
            result = json.loads(text)
            return result.get('penjelasan', []), result.get('saran', []), result.get('tipe_stres', 'Stres Umum')
    except Exception as e:
        print(f"Gemini API Error: {e}. Menggunakan fallback.")
    
    # 2. Fallback to Rule-based
    penjelasan = []
    saran = []
    tipe_stres = "Stres Umum"
    
    if jam_tidur < 7:
        penjelasan.append(f"Waktu tidur Anda ({jam_tidur} jam) tergolong kurang dari ideal (7-8 jam).")
        saran.append("Usahakan untuk menambah waktu istirahat malam. Tidur cukup sangat penting untuk pemulihan otak.")
    elif jam_tidur > 9:
        penjelasan.append(f"Waktu tidur Anda ({jam_tidur} jam) tergolong berlebih.")
        saran.append("Kurangi sedikit jam tidur agar tubuh tidak terasa lemas.")
        
    if screen_time > 6:
        penjelasan.append(f"Screen time Anda ({screen_time} jam) cukup tinggi.")
        saran.append("Kurangi paparan layar terutama 1-2 jam sebelum tidur untuk menurunkan ketegangan mata dan saraf.")
        
    if aktivitas <= 2:
        penjelasan.append("Aktivitas fisik harian Anda tergolong rendah.")
        saran.append("Sempatkan berolahraga ringan minimal 30 menit sehari (misal: jalan kaki) untuk melepaskan endorfin pereda stres.")
        
    if kualitas_tidur <= 2:
        penjelasan.append("Kualitas tidur Anda terpantau buruk.")
        saran.append("Ciptakan lingkungan tidur yang nyaman, hindari kafein di sore hari, dan buat jadwal tidur yang konsisten.")
        
    if len(penjelasan) == 0:
        if prediction == 'Tinggi':
            penjelasan.append("Walaupun pola hidup dasar Anda wajar, beban mental atau tekanan kerja mungkin sedang tinggi.")
            saran.append("Coba lakukan teknik relaksasi, meditasi, atau bercerita dengan orang terdekat / profesional.")
        elif prediction == 'Rendah':
            penjelasan.append("Pola hidup Anda sudah sangat seimbang dan terjaga dengan baik.")
            saran.append("Pertahankan rutinitas sehat ini!")
        else:
            penjelasan.append("Terdapat keseimbangan dari beberapa faktor yang menghasilkan tingkat stres moderat.")
            saran.append("Tetap jaga batasan antara waktu bekerja dan waktu beristirahat/rekreasi.")
            
    return penjelasan, saran, tipe_stres

# Routes
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        jam_tidur = float(data.get('jam_tidur'))
        screen_time = float(data.get('screen_time'))
        aktivitas = int(data.get('aktivitas'))
        komunikasi = int(data.get('komunikasi'))
        kualitas_tidur = int(data.get('kualitas_tidur'))
        cerita = data.get('cerita', '').strip()
        
        input_data = pd.DataFrame([[jam_tidur, screen_time, aktivitas, komunikasi, kualitas_tidur]], columns=FEATURES)
        input_scaled = scaler.transform(input_data)
        
        prediction = model.predict(input_scaled)
        probabilities = model.predict_proba(input_scaled)[0]
        
        # Original label e.g., 'Stres Sedang'
        original_label = encoder.inverse_transform(prediction)[0]
        predicted_label = original_label.replace('Stres ', '')
        
        prob_dict = {
            encoder.classes_[i].replace('Stres ', ''): float(probabilities[i])
            for i in range(len(encoder.classes_))
        }
        
        penjelasan, saran, tipe_stres = [], [], ""
        # Hanya berikan penjelasan & saran jika sudah login
        if current_user.is_authenticated:
            penjelasan, saran, tipe_stres = get_ai_recommendation(data, predicted_label, cerita)
            
            new_history = History(
                user_id=current_user.id,
                jam_tidur=jam_tidur,
                screen_time=screen_time,
                aktivitas=aktivitas,
                komunikasi=komunikasi,
                kualitas_tidur=kualitas_tidur,
                cerita=cerita,
                tipe_stres=tipe_stres,
                prediction=predicted_label,
                prob_rendah=prob_dict.get('Rendah', 0),
                prob_sedang=prob_dict.get('Sedang', 0),
                prob_tinggi=prob_dict.get('Tinggi', 0)
            )
            db.session.add(new_history)
            db.session.commit()
            
        return jsonify({
            'success': True,
            'prediction': predicted_label,
            'probabilities': prob_dict,
            'is_logged_in': current_user.is_authenticated,
            'penjelasan': penjelasan,
            'saran': saran,
            'tipe_stres': tipe_stres
        })
        
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({'success': False, 'error': str(e)}), 400

from werkzeug.utils import secure_filename
from flask import send_from_directory

UPLOAD_FOLDER = os.path.join(get_data_path(), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/download_app')
def download_app():
    dist_path = get_resource_path('dist')
    if os.path.exists(os.path.join(dist_path, 'KesehatanMental.exe')):
        return send_from_directory(dist_path, 'KesehatanMental.exe', as_attachment=True)
    flash('Aplikasi desktop sedang dalam proses pembuatan. Silakan coba beberapa saat lagi.', 'warning')
    return redirect(url_for('home'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.nama_lengkap = request.form.get('nama_lengkap')
        current_user.tanggal_lahir = request.form.get('tanggal_lahir')
        current_user.pekerjaan = request.form.get('pekerjaan')
        current_user.hobi = request.form.get('hobi')
        current_user.kesukaan = request.form.get('kesukaan')
        current_user.tidak_disuka = request.form.get('tidak_disuka')
        
        # Handle file upload
        if 'foto_profil' in request.files:
            file = request.files['foto_profil']
            if file.filename != '':
                filename = secure_filename(f"user_{current_user.id}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                current_user.foto_profil = filename
                
        db.session.commit()
        flash('Profil berhasil diperbarui!', 'success')
        return redirect(url_for('profile'))
        
    return render_template('profile.html')

# Auth Routes
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user:
            flash('Username sudah digunakan.', 'danger')
            return redirect(url_for('register'))
            
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registrasi berhasil! Silakan login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Login gagal. Periksa username dan password Anda.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Mengambil kutipan mental health dari ZenQuotes
    quote_text = "Fokus pada hal-hal yang bisa Anda kendalikan."
    quote_author = "Anonim"
    try:
        req = requests.get('https://zenquotes.io/api/random', timeout=3)
        if req.status_code == 200:
            data = req.json()
            if len(data) > 0:
                quote_text = data[0].get('q', quote_text)
                quote_author = data[0].get('a', quote_author)
    except Exception as e:
        print(f"Failed to fetch quote: {e}")

    histories = History.query.filter_by(user_id=current_user.id).order_by(History.timestamp.desc()).all()
    # Data for Chart
    dates = [h.timestamp.strftime('%d %b %H:%M') for h in reversed(histories)]
    val_map = {
        'Rendah': 1, 'Stres Rendah': 1,
        'Sedang': 2, 'Stres Sedang': 2,
        'Tinggi': 3, 'Stres Tinggi': 3
    }
    stress_values = [val_map.get(h.prediction, 0) for h in reversed(histories)]
    
    return render_template('dashboard.html', 
                           histories=histories, 
                           dates=dates, 
                           stress_values=stress_values,
                           quote_text=quote_text,
                           quote_author=quote_author)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
