import http.server
import socketserver
import socket
import qrcode
import os
import webbrowser

# --- AYARLAR ---
PORT = 8000
# Paylaşılacak dosyanın olduğu klasör (Neredeysek orası)
DIRECTORY = "." 

def get_local_ip():
    """Bilgisayarın ağdaki IP adresini bulur (örn: 192.168.1.20)"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Google'a bağlanıyormuş gibi yapıp IP'yi alıyoruz (Veri gitmez)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

def start_qr_server():
    ip = get_local_ip()
    url = f"http://{ip}:{PORT}"
    
    print(f"\n🚀 QR TRANSFER BAŞLADI!")
    print(f"📂 Paylaşılan Klasör: {os.getcwd()}")
    print(f"🔗 Link: {url}")
    print("📱 Telefonun kamerasını aç ve aşağıdaki QR kodu okut!\n")
    
    # QR Kodu Oluştur ve Göster
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img.show() # Bu satır QR kodu resim olarak ekrana açar
    
    # Sunucuyu Başlat
    Handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"📡 Sunucu {PORT} portunda dinleniyor... (Kapatmak için CTRL+C)")
        httpd.serve_forever()

if __name__ == "__main__":
    start_qr_server()