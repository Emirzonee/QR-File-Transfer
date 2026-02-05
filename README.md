# Local QR File Transfer Utility

A lightweight Python script designed to facilitate rapid file transfer between a host computer and mobile devices within a Local Area Network (LAN). It eliminates the need for external cloud services or physical cables by establishing a temporary HTTP server and generating a strictly local access QR code.

## Technical Overview

This tool leverages Python's standard `http.server` module to expose the current working directory over the HTTP protocol. It dynamically resolves the host machine's local IP address using a UDP socket connection (without sending data) to ensure accurate network routing. The generated URL is then encoded into a QR code for immediate scanning by client devices.

### Key Features
* **Zero Configuration:** Automatically detects the local IP address and assigns an available port.
* **Cross-Platform:** Compatible with Windows, macOS, and Linux systems running Python.
* **Minimal Dependencies:** Relies primarily on Python standard libraries, with `qrcode` being the only external requirement.

## Prerequisites

* Python 3.x installed on the host machine.
* Network connectivity (Host and Client must be on the same subnet/Wi-Fi).

## Installation

1.  Clone the repository or download the source code.
2.  Install the required dependencies using pip:

```bash
pip install -r requirements.txt