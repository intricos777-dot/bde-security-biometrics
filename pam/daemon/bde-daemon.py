#!/usr/bin/env python3
"""
BDE Bioelectrical Daemon
Unix-domain socket server for biometric enrollment + challenge/response.
"""
import os, json, hashlib, hmac, signal, sys
from pathlib import Path
import socketserver, threading

STATE_DIR = Path("/var/lib/bde-daemon")
SECRET_FILE = STATE_DIR / "secret.bin"
SOCKET_PATH = "/var/run/bde-daemon.sock"

def ensure_state():
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    if not SECRET_FILE.exists():
        SECRET_FILE.write_bytes(os.urandom(32))
        SECRET_FILE.chmod(0o600)

def enroll(identity: str, payload: bytes) -> dict:
    ref = hashlib.sha256(payload).hexdigest()[:32]
    profile = STATE_DIR / f"{identity}.profile"
    profile.write_bytes(payload)
    profile.chmod(0o600)
    return {"status": "enrolled", "identity": identity, "ref": ref}

def verify(identity: str, payload: bytes) -> dict:
    profile = STATE_DIR / f"{identity}.profile"
    if not profile.exists():
        return {"status": "denied", "reason": "no_profile"}
    stored = profile.read_bytes()
    mac = hmac.new(SECRET_FILE.read_bytes(), stored, hashlib.sha256).hexdigest()
    probe = hmac.new(SECRET_FILE.read_bytes(), payload, hashlib.sha256).hexdigest()
    if hmac.compare_digest(mac, probe):
        return {"status": "granted", "identity": identity}
    return {"status": "denied", "reason": "mismatch"}

class BDEHandler(socketserver.BaseRequestHandler):
    def handle(self):
        try:
            data = self.request.recv(65536)
            if not data:
                return
            text = data.decode("utf-8", errors="ignore")
            if text.startswith("GET "):
                body = json.dumps({"status": "ok", "socket": SOCKET_PATH}).encode()
                resp = (
                    "HTTP/1.1 200 OK\r\n"
                    "Content-Type: application/json\r\n"
                    f"Content-Length: {len(body)}\r\n"
                    "Connection: close\r\n\r\n"
                ).encode() + body
                self.request.sendall(resp)
                return
            if "Content-Length:" in text:
                length = int(text.split("Content-Length:")[1].split("\r\n")[0].strip())
                header_end = text.find("\r\n\r\n")
                body = text[header_end + 4:]
                while len(body) < length:
                    body += self.request.recv(65536)
            else:
                body = text
            try:
                data = json.loads(body)
            except Exception:
                data = {}
            action = data.get("action")
            identity = data.get("identity", "default")
            payload = data.get("payload", b"")
            if isinstance(payload, str):
                payload = payload.encode("utf-8", errors="ignore")
            if action == "enroll":
                result = enroll(identity, payload)
            elif action == "verify":
                result = verify(identity, payload)
            else:
                result = {"status": "error", "reason": "unknown_action"}
            out = json.dumps(result).encode("utf-8")
            resp = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: application/json\r\n"
                f"Content-Length: {len(out)}\r\n"
                "Connection: close\r\n\r\n"
            ).encode() + out
            self.request.sendall(resp)
        except Exception as e:
            try:
                self.request.sendall(json.dumps({"status": "error", "reason": str(e)}).encode())
            except Exception:
                pass

def serve():
    ensure_state()
    os.makedirs(os.path.dirname(SOCKET_PATH), exist_ok=True)
    if os.path.exists(SOCKET_PATH):
        os.remove(SOCKET_PATH)
    server = socketserver.UnixStreamServer(SOCKET_PATH, BDEHandler)
    os.chmod(SOCKET_PATH, 0o777)
    print(f"BDE daemon listening on {SOCKET_PATH}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            server.server_close()
            if os.path.exists(SOCKET_PATH):
                os.remove(SOCKET_PATH)
        except Exception:
            pass

if __name__ == "__main__":
    serve()
