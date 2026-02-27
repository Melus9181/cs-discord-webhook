from flask import Flask
from threading import Thread
import requests
import time
from ftplib import FTP
import io
import os

app = Flask('')

@app.route('/')
def home():
    return "Bot dziala! CS 1.6 Webhook System"

def run():
    app.run(host='0.0.0.0', port=10000)

def keep_alive():
    t = Thread(target=run)
    t.start()

WEBHOOK_URL = os.environ.get('WEBHOOK_URL')
FTP_HOST = os.environ.get('FTP_HOST')
FTP_USER = os.environ.get('FTP_USER')
FTP_PASS = os.environ.get('FTP_PASS')
FTP_FILE = os.environ.get('FTP_FILE', '/cstrike/addons/amxmodx/configs/zgloszenia.txt')

def send_to_discord(data):
    parts = data.strip().split('|')
    if len(parts) < 10:
        return
    
    embed = {
        "embeds": [{
            "title": "📢 Nowe zgłoszenie gracza",
            "color": 16711680,
            "fields": [
                {"name": "👤 Zgłaszający", "value": f"**Nick:** {parts[0]}\n**SteamID:** `{parts[1]}`\n**IP:** `{parts[2]}`", "inline": True},
                {"name": "🎯 Zgłoszony", "value": f"**Nick:** {parts[3]}\n**SteamID:** `{parts[4]}`\n**IP:** `{parts[5]}`", "inline": True},
                {"name": "📝 Powód", "value": parts[6], "inline": False},
                {"name": "🖥️ Serwer", "value": parts[7], "inline": True},
                {"name": "🗺️ Mapa", "value": parts[8], "inline": True},
                {"name": "🕐 Czas", "value": parts[9], "inline": True}
            ],
            "footer": {"text": "System zgłoszeń CS 1.6"}
        }]
    }
    
    try:
        response = requests.post(WEBHOOK_URL, json=embed)
        print(f"✅ Wyslano: {parts[0]} -> {parts[3]}" if response.status_code == 204 else f"❌ Blad: {response.status_code}")
    except Exception as e:
        print(f"❌ Blad: {e}")

def check_reports():
    print("🔍 Uruchamiam sprawdzanie zgloszen...")
    while True:
        try:
            ftp = FTP(FTP_HOST, timeout=30)
            ftp.login(FTP_USER, FTP_PASS)
            
            try:
                bio = io.BytesIO()
                ftp.retrbinary(f'RETR {FTP_FILE}', bio.write)
                content = bio.getvalue().decode('utf-8', errors='ignore')
                
                if content.strip():
                    print(f"📨 Znaleziono {len(content.strip().split(chr(10)))} zgloszen")
                    lines = content.strip().split('\n')
                    ftp.storbinary(f'STOR {FTP_FILE}', io.BytesIO(b''))
                    
                    for line in lines:
                        if line.strip():
                            send_to_discord(line)
                            time.sleep(1)
            except Exception as e:
                if "550" not in str(e):
                    print(f"⚠️ Brak pliku lub pusty")
            
            ftp.quit()
        except Exception as e:
            print(f"❌ FTP Error: {e}")
        
        time.sleep(15)

if __name__ == "__main__":
    print("="*50)
    print("🚀 CS 1.6 Discord Webhook Bot")
    print("="*50)
    keep_alive()
    check_reports()