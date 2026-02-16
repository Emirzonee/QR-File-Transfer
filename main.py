"""
QR-File-Transfer — Share files over local network via QR code.

Starts a temporary HTTP server on your LAN and generates a QR
code so phones/tablets can connect instantly by scanning it.
Supports both downloading and uploading files.

Usage:
    python main.py                      # share current directory
    python main.py -f report.pdf        # share a specific file
    python main.py -p 9000              # custom port
    python main.py --upload             # enable file uploads
"""

import http.server
import socketserver
import socket
import os
import sys
import argparse
import json
import urllib.parse
from datetime import datetime

try:
    import qrcode
except ImportError:
    print("[!] 'qrcode' is required: pip install qrcode[pil]")
    sys.exit(1)


def get_local_ip():
    """Find this machine's LAN IP address."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # connect to external address to determine local IP
        # no data is actually sent
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def print_qr_terminal(url):
    """Print QR code directly in the terminal using ASCII."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=1,
        border=1,
    )
    qr.add_data(url)
    qr.make(fit=True)

    # print to terminal using unicode blocks
    matrix = qr.get_matrix()
    for row in matrix:
        line = ""
        for col in row:
            line += "██" if col else "  "
        print(line)


def show_qr_image(url):
    """Open QR code as an image window."""
    try:
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        img.show()
    except Exception:
        pass  # if image display fails, terminal QR is enough


def format_size(size_bytes):
    """Convert bytes to human-readable format."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def build_upload_page():
    """HTML page for file upload."""
    return """<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>QR Transfer - Upload</title>
    <style>
        body { font-family: -apple-system, sans-serif; max-width: 600px;
               margin: 40px auto; padding: 0 20px; background: #1a1a2e; color: #e0e0e0; }
        h2 { color: #00d4ff; }
        .upload-box { border: 2px dashed #444; border-radius: 12px;
                      padding: 40px; text-align: center; margin: 20px 0; }
        input[type=file] { margin: 10px 0; }
        button { background: #00d4ff; color: #1a1a2e; border: none;
                 padding: 12px 24px; border-radius: 8px; font-size: 16px;
                 cursor: pointer; font-weight: bold; }
        button:hover { background: #00b8d9; }
        .status { margin-top: 15px; color: #4caf50; }
    </style>
</head>
<body>
    <h2>QR Transfer</h2>
    <div class="upload-box">
        <p>Select a file to upload</p>
        <form method="POST" enctype="multipart/form-data">
            <input type="file" name="file" required><br><br>
            <button type="submit">Upload</button>
        </form>
    </div>
    <p><a href="/" style="color: #00d4ff;">Browse files</a></p>
</body>
</html>"""


class TransferHandler(http.server.SimpleHTTPRequestHandler):
    """Custom handler with upload support and logging."""

    upload_enabled = False
    upload_dir = "."
    single_file = None

    def do_GET(self):
        # if serving a single file, redirect root to that file
        if self.single_file and self.path == "/":
            fname = os.path.basename(self.single_file)
            self.send_response(302)
            self.send_header("Location", f"/{urllib.parse.quote(fname)}")
            self.end_headers()
            return

        # upload page
        if self.path == "/upload" and self.upload_enabled:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(build_upload_page().encode())
            return

        super().do_GET()

    def do_POST(self):
        if not self.upload_enabled:
            self.send_error(403, "Uploads disabled")
            return

        content_type = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in content_type:
            self.send_error(400, "Bad request")
            return

        # parse boundary
        boundary = content_type.split("boundary=")[-1].encode()
        content_length = int(self.headers["Content-Length"])
        body = self.rfile.read(content_length)

        # extract filename and data from multipart
        parts = body.split(b"--" + boundary)
        for part in parts:
            if b"filename=" not in part:
                continue

            # get filename
            header_end = part.find(b"\r\n\r\n")
            header = part[:header_end].decode("utf-8", errors="replace")
            fname_start = header.find('filename="') + 10
            fname_end = header.find('"', fname_start)
            filename = header[fname_start:fname_end]

            if not filename:
                continue

            # get file data
            file_data = part[header_end + 4:]
            if file_data.endswith(b"\r\n"):
                file_data = file_data[:-2]

            # save
            save_path = os.path.join(self.upload_dir, filename)
            with open(save_path, "wb") as f:
                f.write(file_data)

            size = format_size(len(file_data))
            ts = datetime.now().strftime("%H:%M:%S")
            print(f"  [{ts}] Uploaded: {filename} ({size})")

        # redirect back
        self.send_response(303)
        self.send_header("Location", "/upload")
        self.end_headers()

    def log_message(self, format, *args):
        """Custom log format."""
        ts = datetime.now().strftime("%H:%M:%S")
        client = self.client_address[0]
        print(f"  [{ts}] {client} {args[0]}")


def main():
    parser = argparse.ArgumentParser(description="QR File Transfer — share files via LAN")
    parser.add_argument("-f", "--file", help="share a specific file instead of directory")
    parser.add_argument("-p", "--port", type=int, default=8000, help="port (default: 8000)")
    parser.add_argument("--upload", action="store_true", help="enable file upload from phone")
    parser.add_argument("--no-image", action="store_true", help="skip opening QR as image")
    args = parser.parse_args()

    # if sharing a specific file, cd to its directory
    if args.file:
        if not os.path.isfile(args.file):
            print(f"[!] File not found: {args.file}")
            sys.exit(1)
        abs_path = os.path.abspath(args.file)
        os.chdir(os.path.dirname(abs_path))
        TransferHandler.single_file = abs_path

    # configure handler
    TransferHandler.upload_enabled = args.upload
    TransferHandler.upload_dir = os.getcwd()

    ip = get_local_ip()
    url = f"http://{ip}:{args.port}"

    # display info
    print()
    print("=" * 45)
    print("  QR File Transfer")
    print("=" * 45)
    print(f"  URL:       {url}")
    if args.file:
        fname = os.path.basename(args.file)
        fsize = format_size(os.path.getsize(args.file))
        print(f"  File:      {fname} ({fsize})")
    else:
        print(f"  Directory: {os.getcwd()}")
    if args.upload:
        print(f"  Upload:    {url}/upload")
    print("=" * 45)
    print()

    # QR code
    print_qr_terminal(url)
    print()
    print("  Scan the QR code with your phone camera")
    print("  Press Ctrl+C to stop\n")

    if not args.no_image:
        show_qr_image(url)

    # start server
    try:
        with socketserver.TCPServer(("", args.port), TransferHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Server stopped.")
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"[!] Port {args.port} is busy. Try: python main.py -p 9000")
        else:
            raise


if __name__ == "__main__":
    main()