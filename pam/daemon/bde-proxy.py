#!/usr/bin/env python3
"""Minimal TCP proxy: localhost:4123 -> /var/run/bde-daemon.sock"""
import socket
import threading

SOCKET_PATH = "/var/run/bde-daemon.sock"
LISTEN_ADDR = ("127.0.0.1", 4123)

def handle(client):
    remote = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        remote.connect(SOCKET_PATH)
    except Exception:
        client.close()
        return
    threading.Thread(target=forward, args=(client, remote), daemon=True).start()
    forward(remote, client)

def forward(src, dst):
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except Exception:
        pass
    finally:
        try:
            src.close()
        except Exception:
            pass
        try:
            dst.close()
        except Exception:
            pass

def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(LISTEN_ADDR)
    srv.listen(50)
    print("BDE proxy listening on", LISTEN_ADDR, flush=True)
    while True:
        client, _ = srv.accept()
        threading.Thread(target=handle, args=(client,), daemon=True).start()

if __name__ == "__main__":
    main()
