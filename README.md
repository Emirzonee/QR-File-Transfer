# QR-File-Transfer

Share files between your computer and phone over the local network by scanning a QR code. No cables, no cloud services, no accounts. Just scan and download.

Starts a temporary HTTP server on your LAN, generates a QR code with the URL, and your phone can browse and download files instantly. Also supports uploading files from phone to computer.

## Usage

**Share current directory:**
```bash
python main.py
```

**Share a specific file:**
```bash
python main.py -f presentation.pdf
```

**Enable uploads from phone:**
```bash
python main.py --upload
```

**Custom port:**
```bash
python main.py -p 9000
```

```
=============================================
  QR File Transfer
=============================================
  URL:       http://192.168.1.42:8000
  Directory: /home/emir/Documents
  Upload:    http://192.168.1.42:8000/upload
=============================================

  (QR code appears here)

  Scan the QR code with your phone camera
  Press Ctrl+C to stop
```

## Features

- **QR code in terminal** — no need to open a separate window, works over SSH too
- **QR code as image** — also opens as a popup for easier scanning
- **Single file mode** — share one specific file with direct download
- **Upload support** — phone can send files back to your computer
- **Access logging** — see who connects and what they download
- **Zero config** — auto-detects your LAN IP, picks a port, generates the QR

## How It Works

1. Finds your computer's LAN IP using a UDP socket trick (connects to 8.8.8.8 without sending data)
2. Starts Python's built-in HTTP server on that IP
3. Generates a QR code encoding the URL
4. Phone scans QR, opens browser, sees file listing
5. Upload mode adds a simple HTML form at /upload

Both devices need to be on the same Wi-Fi network.

## Installation

```bash
git clone https://github.com/Emirzonee/QR-File-Transfer.git
cd QR-File-Transfer
pip install -r requirements.txt
```

## Project Structure

```
QR-File-Transfer/
|-- main.py             # Main script
|-- requirements.txt    # Dependencies
|-- .gitignore
|-- LICENSE
|-- README.md
```

## Limitations

- Works only on the same LAN (not over the internet)
- No encryption (HTTP, not HTTPS) — don't use on public networks
- Upload has no authentication — anyone on the network can upload when enabled
- Large files may be slow depending on Wi-Fi speed

## License

MIT