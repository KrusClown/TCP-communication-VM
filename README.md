# TCP-communication-VM

<p align="center">
  <img src="https://skillicons.dev/icons?i=linux,python&perline=6" />
</p>

A simple TCP client/server written in Python to send messages between two virtual machines (or two terminals on the same machine) over a network.

## Features

- Multi-client TCP server: each client is handled in its own thread
- Interactive client that sends messages and prints the server's reply
- Configurable port (default `5000`)
- Type `salir` to close the connection cleanly
- Uses only the Python standard library, so there is nothing to install

## Project structure

```
TCP-communication-VM/
├── README.md
└── Socket_Communication/
    ├── server.py   # TCP server (run on VM 1)
    └── client.py   # TCP client (run on VM 2)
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

### 3. Send messages

```
Conectado a 192.168.56.101:5000. Escribe mensajes ('salir' para terminar).
> hola
Servidor recibió: hola
> salir
Adiós
```

On the server side:

```
Servidor escuchando en 0.0.0.0:5000 (Ctrl+C para detener)
[+] Conectado: 192.168.56.102:59490
[192.168.56.102] hola
[192.168.56.102] salir
[-] Desconectado: 192.168.56.102:59490
```

Press `Ctrl+C` to stop the server.

## How it works

1. The server creates a TCP socket (`AF_INET`, `SOCK_STREAM`), binds it to `0.0.0.0:<port>` and listens for connections.
2. For each incoming connection it starts a new thread that receives data (up to 1024 bytes at a time), prints it, and echoes back `Servidor recibió: <message>`.
3. The client connects with a 5-second timeout, then loops: it reads input, sends it, and prints the reply.
4. When the message is `salir`, the server replies `Adiós` and both sides close the connection.

## Troubleshooting

| Problem | Possible fix |
|---|---|
| `No se pudo conectar ... Connection refused` | Make sure the server is running and that the IP and port are correct |
| `timed out` | Check that both VMs are on the same network and can `ping` each other |
| Firewall blocking | Allow the port, e.g. `sudo ufw allow 5000/tcp` |
| `Address already in use` | Use a different port or wait for the previous server to close |
