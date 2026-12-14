#!/usr/bin/env python3
"""
Bidirectional TCP chat client (run on VM 2).

Both sides can send messages at any time:
  - Anything you type here is sent to the server.
  - Messages from the server are printed as soon as they arrive.

Usage: python3 client.py <server_ip> [port]
Type 'exit' to disconnect.
"""
import socket
import sys
import threading

if len(sys.argv) < 2:
    print("Usage: python3 client.py <server_ip> [port]")
    sys.exit(1)

SERVER = sys.argv[1]
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
EXIT_COMMAND = "exit"

connected = threading.Event()


def log(text):
    """Print a message without breaking the input prompt."""
    print(f"\r{text}\n> ", end="", flush=True)


def receive_loop(sock):
    """Print every message the server sends until the connection closes."""
    try:
        for raw in sock.makefile("r", encoding="utf-8", errors="replace"):
            message = raw.strip()
            if message:
                log(message)
    except OSError:
        pass
    if connected.is_set():
        connected.clear()
        log("The server closed the connection. Press Enter to quit.")


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(5)
        try:
            sock.connect((SERVER, PORT))
        except (ConnectionRefusedError, socket.timeout, OSError) as e:
            print(f"Could not connect to {SERVER}:{PORT} -> {e}")
            sys.exit(1)
        sock.settimeout(None)
        connected.set()
        print(f"Connected to {SERVER}:{PORT}. Type messages ('exit' to quit).")

        threading.Thread(target=receive_loop, args=(sock,), daemon=True).start()

        try:
            while connected.is_set():
                text = input("> ").strip()
                if not connected.is_set():
                    break
                if not text:
                    continue
                sock.sendall((text + "\n").encode("utf-8"))
                if text.lower() == EXIT_COMMAND:
                    break
        except (KeyboardInterrupt, EOFError):
            pass
        except OSError as e:
            print(f"\nConnection error: {e}")

        connected.clear()
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        print("\nDisconnected.")


if __name__ == "__main__":
    main()
