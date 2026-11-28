#!/usr/bin/env python3
"""Serve the Yoyolov website on your home/local network.

Run with: python run_local.py
Then open the printed http:// address on another device on the same Wi-Fi.
"""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import socket


ROOT = Path(__file__).resolve().parent


class YoyolovHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        # Avoid stale HTML/CSS/JS while developing locally.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def list_directory(self, path):
        self.send_error(403, "Directory listing is disabled")
        return None


def get_lan_ip():
    """Find the IPv4 address used for the machine's default network route."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 80))  # No data is sent by this UDP probe.
        address = sock.getsockname()[0]
        if not address.startswith("127."):
            return address
    except OSError:
        pass
    finally:
        sock.close()

    try:
        for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            address = item[4][0]
            if not address.startswith("127."):
                return address
    except OSError:
        pass
    return None


def main():
    parser = argparse.ArgumentParser(description="Run Yoyolov on your local network.")
    parser.add_argument("--port", type=int, default=8000, help="HTTP port (default: 8000)")
    args = parser.parse_args()

    if not (1 <= args.port <= 65535):
        parser.error("--port must be between 1 and 65535")

    try:
        server = ThreadingHTTPServer(("0.0.0.0", args.port), YoyolovHandler)
    except OSError as exc:
        raise SystemExit(
            f"Could not start Yoyolov on port {args.port}: {exc}\n"
            "If the port is busy, try: python run_local.py --port 8080"
        )

    lan_ip = get_lan_ip()
    print("\nYoyolov local server is running.")
    print(f"On this PC:       http://127.0.0.1:{args.port}")
    if lan_ip:
        print(f"On your Chromebook: http://{lan_ip}:{args.port}")
    else:
        print("Could not detect your Wi-Fi IP. Find this PC's IPv4 address with ipconfig.")
    print("\nKeep this window open. Press Ctrl+C to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Yoyolov...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
