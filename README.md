# CPSC 471 - Programming Assignment

## Group Members
- Ekaterina Zandian: kmiakotina@csu.fullerton.edu
- Ryan Franson: ryanfranson@csu.fullerton.edu
- Kyle Tran: 23ktran14@csu.fullerton.edu
- Daniel Felix: danfelix@csu.fullerton.edu

## Programming Language
- Python

## How to Run the Program
The program consists of a server (server.py) and a client (client.py).
Both programs should be run in separate terminals.

### 1. Start the Server
Open a terminal in the project directory and run:
```bash
python3 server.py <port_number>
```

Replace `<port_number>` with an available port number that the server will use to accept client connections.
The server will listen for incoming client connections on the specified port.

### 2. Start the Client
Open another terminal and run:
```bash
cd client_files
python3 ../client.py <server_IP> <server_port>
```

Replace `<server_IP>` with the IP address of the server. Use `127.0.0.1` if both programs are running on the same computer.

Replace `<server_port>` with the same port number that was used when starting the server.
The client and server must use the same server port number.

Once connected, the client displays the `ftp>` prompt.

### 3. Available Commands
- `get <filename>` - Download a file from the server.
- `put <filename>` - Upload a file to the server.
- `ls` - List the files on the server
- `quit` - Disconnect from the server

## Additional Notes
Files for uploading should be placed in the client_files directory.
The client uses a separate working directory to prevent files from being overwritten during transfers.