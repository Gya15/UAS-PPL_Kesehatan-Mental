import os
import threading
import time
import sqlite3
from datetime import datetime
import webview
import pystray
from PIL import Image, ImageDraw
from pystray import MenuItem as item
from plyer import notification

# Import aplikasi Flask Anda dan module startup
from app import app
import startup_manager

window = None

def create_image():
    """Membuat ikon sederhana untuk System Tray"""
    width = 64
    height = 64
    image = Image.new('RGB', (width, height), color=(14, 165, 233))
    dc = ImageDraw.Draw(image)
    dc.ellipse((16, 16, 48, 48), fill=(255, 255, 255))
    return image

def show_window(icon, item):
    global window
    if window:
        window.show()

def exit_action(icon, item):
    icon.stop()
    if window:
        window.destroy()
    os._exit(0)

def tray_thread():
    """Menjalankan System Tray di background"""
    image = create_image()
    menu = (item('Buka Aplikasi', show_window), item('Keluar', exit_action))
    icon = pystray.Icon("MentalHealthApp", image, "Kesehatan Mental", menu)
    icon.run()

def start_flask():
    """Menjalankan server web Flask di background"""
    app.run(port=5000, use_reloader=False)

def notification_thread():
    """Mengecek setiap jam apakah pengguna sudah cek stres hari ini"""
    while True:
        now = datetime.now()
        # Jika sudah pukul 20:00 malam, kirim pengingat jika belum cek
        if now.hour == 20:
            try:
                # Dapatkan path persisten dari app.py
                app_data = os.path.join(os.path.expanduser('~'), 'AppData', 'Local', 'MentalHealthApp')
                db_path = os.path.join(app_data, 'database.db')
                
                if os.path.exists(db_path):
                    conn = sqlite3.connect(db_path)
                    cursor = conn.cursor()
                    cursor.execute("SELECT timestamp FROM history ORDER BY timestamp DESC LIMIT 1")
                    row = cursor.fetchone()
                    
                    send_notif = False
                    if row:
                        # Format timestamp SQLite: 2026-06-21 15:30:00
                        try:
                            last_time = datetime.strptime(row[0].split('.')[0], '%Y-%m-%d %H:%M:%S')
                            if (now - last_time).days >= 1:
                                send_notif = True
                        except:
                            send_notif = True
                    else:
                        send_notif = True
                        
                    if send_notif:
                        notification.notify(
                            title='Pengingat Kesehatan Mental',
                            message='Anda belum mengecek tingkat stres hari ini. Yuk luangkan waktu 1 menit!',
                            app_name='Mental Health App',
                            timeout=10
                        )
                    conn.close()
            except Exception as e:
                print("Notification Error:", e)
                
            # Tidur selama 20 jam agar tidak mengirim notif berulang di hari yang sama
            time.sleep(20 * 3600)
            
        time.sleep(1800) # Cek setiap 30 menit

def on_closing():
    """Dipanggil saat tombol (X) jendela ditekan.
    Kita sembunyikan jendelanya alih-alih mematikan aplikasinya."""
    global window
    window.hide()
    # Mengembalikan False untuk membatalkan penutupan jendela asli
    return False

if __name__ == '__main__':
    # 1. Daftarkan otomatis ke Startup Windows
    startup_manager.add_to_startup()
    
    # 2. Jalankan Flask di latar belakang
    t_flask = threading.Thread(target=start_flask)
    t_flask.daemon = True
    t_flask.start()
    
    # 3. Jalankan System Tray di latar belakang
    t_tray = threading.Thread(target=tray_thread)
    t_tray.daemon = True
    t_tray.start()
    
    # 4. Jalankan Pengingat Notifikasi di latar belakang
    t_notif = threading.Thread(target=notification_thread)
    t_notif.daemon = True
    t_notif.start()
    
    # Beri jeda sejenak agar Flask siap
    time.sleep(2)
    
    # 5. Tampilkan Jendela Desktop
    window = webview.create_window('Deteksi Kesehatan Mental', 'http://127.0.0.1:5000', width=1050, height=800)
    window.events.closing += on_closing
    webview.start()
