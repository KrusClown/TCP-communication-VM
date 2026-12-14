#!/usr/bin/env python3
"""
Bidirectional TCP chat server (run on VM 1).

Both sides can send messages at any time:
  - Messages from clients are printed here.
  - Anything you type here is sent to every connected client.

Usage: python3 server.py [port]
Type 'exit' to stop the server.
"""
import socket
import sys
import threading

HOST = "0.0.0.0"  # Listen on all of the VM's network interfaces
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
EXIT_COMMAND = "exit"

clients = {}  # socket -> "ip:port"
clients_lock = threading.Lock()


def log(text):
    """Print a message without breaking the input prompt."""
    print(f"\r{text}\n> ", end="", flush=True)


def send_line(conn, text):
    """Send one newline-terminated message."""
    conn.sendall((text + "\n").encode("utf-8"))


def broadcast(text):
    """Send a message to every connected client."""
    with clients_lock:
        targets = list(clients)
    for conn in targets:
        try:
            send_line(conn, text)
        except OSError:
            remove_client(conn)


def remove_client(conn):
    with clients_lock:
        name = clients.pop(conn, None)
    if name:
        try:
            conn.close()
        except OSError:
            pass
        log(f"[-] Disconnected: {name}")


def handle_client(conn, addr):
    """Receive messages from one client until it disconnects."""
    name = f"{addr[0]}:{addr[1]}"
    with clients_lock:
        clients[conn] = name
    log(f"[+] Connected: {name}")
    try:
        send_line(conn, "Connected to the server. Type 'exit' to leave.")
        # Messages are newline-delimited, so read the stream line by line
        for raw in conn.makefile("r", encoding="utf-8", errors="replace"):
            message = raw.strip()
            if not message:
                continue
            if message.lower() == EXIT_COMMAND:
                send_line(conn, "Goodbye")
                break
            log(f"[{name}] {message}")
    except OSError:
        pass
    finally:
        remove_client(conn)


def accept_loop(server_socket):
    """Accept new clients and handle each one in its own thread."""
    while True:
        try:
            conn, addr = server_socket.accept()
        except OSError:
            break  # Server socket was closed
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"Server listening on {HOST}:{PORT}")
        print("Type a message to send it to all clients ('exit' to stop).")

        threading.Thread(target=accept_loop, args=(server_socket,), daemon=True).start()

        try:
            while True:
                text = input("> ").strip()
                if not text:
                    continue
                if text.lower() == EXIT_COMMAND:
                    break
                with clients_lock:
                    count = len(clients)
                if count == 0:
                    log("(no clients connected)")
                    continue
                broadcast(f"[Server] {text}")
        except (KeyboardInterrupt, EOFError):
            pass

        print("\nShutting down server...")
        broadcast("[Server] The server is shutting down.")
        with clients_lock:
            for conn in list(clients):
                try:
                    conn.close()
                except OSError:
                    pass
            clients.clear()


if __name__ == "__main__":
    main()
