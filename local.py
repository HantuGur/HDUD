"""Jalankan satu server lokal dan buka browser saat server siap."""

from pathlib import Path
import os
import socket
import subprocess
import sys
import time
import webbrowser


def run():
    os.chdir(Path(__file__).resolve().parent)
    host = "127.0.0.1"
    with socket.socket() as s:
        try:
            s.bind((host, 8501))
        except OSError:
            s.bind((host, 0))
        port = s.getsockname()[1]
    url = f"http://{host}:{port}"
    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "app.py",
        "--server.headless=true",
        "--browser.gatherUsageStats=false",
        f"--server.address={host}",
        f"--browser.serverAddress={host}",
        f"--server.port={port}",
    ]
    process = subprocess.Popen(command)
    try:
        for _ in range(150):
            if process.poll() is not None:
                return process.returncode
            try:
                with socket.create_connection((host, port), timeout=0.3):
                    break
            except OSError:
                time.sleep(0.1)
        print(
            f"Buka {url} jika browser belum muncul. Tekan Ctrl+C untuk berhenti.",
            flush=True,
        )
        webbrowser.open(url)
        return process.wait()
    except KeyboardInterrupt:
        return 0
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait()


if __name__ == "__main__":
    sys.exit(run())
