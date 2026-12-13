# TCP File Transfer System

A simplified FTP client and server built in Python with TCP sockets. Commands travel over a persistent control connection, and each file transfer uses its own data connection on an ephemeral port.

## Project Structure
```
tcp-file-transfer-system/
├── src/
│   ├── server.py              # FTP server
│   ├── client.py              # FTP client with ftp> prompt
│   └── client_files/          # Client working directory
└── docs/
    └── design-protocol.pdf    # Protocol specification
```

## Getting Started

**Requirements:** Python 3 (standard library only)

**1. Start the server** from the project directory:
```bash
python3 server.py <port_number>
```

**2. Start the client** in a second terminal:
```bash
cd client_files
python3 ../client.py <server_IP> <server_port>
```
Use `127.0.0.1` as the server IP when both run on the same computer, and the same port number the server was started with.

## Commands
| Command | Description |
|---|---|
| `get <filename>` | Download a file from the server |
| `put <filename>` | Upload a file to the server |
| `ls` | List files on the server |
| `quit` | Close the connection |

## Example
```text
$ python3 ../client.py 127.0.0.1 5000
ftp> put notes.txt
notes.txt has been transferred and there were 1024 bytes transferred
ftp> ls
client.py
notes.txt
server.py
ls: 30 bytes transferred
ftp> quit
BYE
```

## Notes
- Files to upload must be in the `client_files` directory.
- The client runs in its own working directory, so client and server files stay separate.

## Contributors

- Ekaterina Zandian
- Ryan Franson
- Kyle Tran
- Daniel Felix