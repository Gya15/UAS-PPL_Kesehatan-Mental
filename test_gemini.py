import os
from dotenv import load_dotenv
import google.generativeai as genai
import json

load_dotenv()
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
print(f"Key loaded: {'Yes' if GEMINI_API_KEY and GEMINI_API_KEY != 'taruh_api_key_anda_disini' else 'No'}")

if GEMINI_API_KEY and GEMINI_API_KEY != 'taruh_api_key_anda_disini':
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')
        prompt = """
        Sebagai konselor kesehatan mental yang empatik, berikan analisis singkat.
        Profil pengguna:
        - Jam tidur: 3.0 jam
        - Screen time: 10.0 jam
        - Tingkat aktivitas fisik (1-5): 2
        - Kualitas tidur (1-5): 2
        - Hasil prediksi tingkat stres dari sistem: Sedang
        
        Berikan respons dalam bahasa Indonesia dengan format JSON murni seperti ini (tanpa format markdown apapun):
        {
            "penjelasan": ["Satu kalimat penjelasan"],
            "saran": ["Saran 1", "Saran 2"]
        }
        """
        response = model.generate_content(prompt)
        text = response.text.strip()
        print("RAW RESPONSE:")
        print(text)
        
        if text.startswith("```json"):
            text = text[7:-3].strip()
        elif text.startswith("```"):
            text = text[3:-3].strip()
            
        print("PARSED TEXT:")
        print(text)
        
        result = json.loads(text)
        print("JSON SUCCESS:", result)
        
    except Exception as e:
        print("ERROR:", e)
