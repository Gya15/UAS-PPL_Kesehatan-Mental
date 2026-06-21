import os
import sys
import winreg

APP_NAME = "MentalHealthApp"

def get_startup_command():
    """Mendapatkan perintah untuk menjalankan aplikasi di background"""
    if getattr(sys, 'frozen', False):
        # Jika dijalankan dari .exe hasil PyInstaller
        return f'"{sys.executable}"'
        
    script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'main_desktop.py'))
    python_exe = sys.executable
    # Jika menggunakan venv, sys.executable adalah path ke python.exe
    # Kita ubah jadi pythonw.exe agar tidak muncul terminal hitam saat startup
    if python_exe.endswith("python.exe"):
        pythonw_exe = python_exe.replace("python.exe", "pythonw.exe")
        if os.path.exists(pythonw_exe):
            python_exe = pythonw_exe
            
    return f'"{python_exe}" "{script_path}"'

def is_in_startup():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_READ)
        value, _ = winreg.QueryValueEx(key, APP_NAME)
        winreg.CloseKey(key)
        return True
    except WindowsError:
        return False

def add_to_startup():
    """Menambahkan aplikasi ke Windows Startup Registry"""
    try:
        if not is_in_startup():
            cmd = get_startup_command()
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_SET_VALUE)
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, cmd)
            winreg.CloseKey(key)
            print("Berhasil didaftarkan ke Startup Windows.")
    except Exception as e:
        print(f"Gagal menambahkan ke startup: {e}")

def remove_from_startup():
    """Menghapus aplikasi dari Windows Startup"""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_SET_VALUE)
        winreg.DeleteValue(key, APP_NAME)
        winreg.CloseKey(key)
        print("Berhasil dihapus dari Startup Windows.")
    except Exception as e:
        pass
