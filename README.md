# TCP-communication-VM

<p align="center">
  <img src="https://skillicons.dev/icons?i=linux,python&perline=6" />
</p>

A simple **bidirectional** TCP chat written in Python, for sending messages between two virtual machines (or two terminals on the same machine) over a network. Both the server and the client can send messages at any time.

## Features

- Two-way, real-time messaging: each side sends and receives at the same time
- Multi-client server: each client is handled in its own thread
- Messages typed on the server are sent to every connected client
- Newline-delimited messages, so they are never merged or split
- Configurable port (default `5000`)
- Type `exit` (or press `Ctrl+C`) to close the connection cleanly
- Uses only the Python standard library, so there is nothing to install

## Project structure

```
TCP-communication-VM/
├── README.md
└── Socket_Communication/
    ├── server.py   # Bidirectional TCP chat server (run on VM 1)
    └── client.py   # Bidirectional TCP chat client (run on VM 2)
```

## Requirements

- Python 3.6+
- Two VMs on the same network (for example VirtualBox/VMware with a *Bridged* or *Internal/Host-only* adapter), or a single machine using `127.0.0.1`
- The chosen port open in the server VM's firewall

## Usage

### 1. Start the server (VM 1)

```bash
cd Socket_Communication
python3 server.py            # listens on 0.0.0.0:5000
python3 server.py 6000       # or pick a custom port
```

Find the server VM's IP address with:

```bash
ip a        # or: hostname -I
```

### 2. Start the client (VM 2)

```bash
cd Socket_Communication
python3 client.py <SERVER_IP>          # e.g. python3 client.py 192.168.56.101
python3 client.py <SERVER_IP> 6000     # if the server uses a custom port
```

### 3. Chat in both directions

Type on either side and the message appears on the other.

Client (VM 2):

```
Connected to 192.168.56.101:5000. Type messages ('exit' to quit).
Connected to the server. Type 'exit' to leave.
> hello from VM 2
[Server] hi VM 2, got your message
> exit
Disconnected.
```

Server (VM 1):

```
Server listening on 0.0.0.0:5000
Type a message to send it to all clients ('exit' to stop).
[+] Connected: 192.168.56.102:59490
[192.168.56.102:59490] hello from VM 2
> hi VM 2, got your message
[-] Disconnected: 192.168.56.102:59490
```

Type `exit` on the server to notify all clients and shut it down.

## How it works

1. The server creates a TCP socket (`AF_INET`, `SOCK_STREAM`), binds it to `0.0.0.0:<port>` and accepts connections in a background thread.
2. Each client gets its own receiving thread, which prints that client's messages. The server's main thread reads your keyboard input and broadcasts it to all clients.
3. The client connects with a 5-second timeout, then starts a receiving thread that prints server messages as they arrive, while the main thread sends whatever you type.
4. Each message ends with a newline, and the receiver reads the stream line by line, so messages are never merged or split.
5. When a client sends `exit`, the server replies `Goodbye` and closes that connection. When the server types `exit`, every client is notified and disconnected.

## Troubleshooting

| Problem | Possible fix |
|---|---|
| `Could not connect ... Connection refused` | Make sure the server is running and that the IP and port are correct |
| `timed out` | Check that both VMs are on the same network and can `ping` each other |
| Firewall blocking | Allow the port, e.g. `sudo ufw allow 5000/tcp` |
| `Address already in use` | Use a different port or wait for the previous server to close |
