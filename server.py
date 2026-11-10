import socket, sys, subprocess
import socket, sys, subprocess

# cmd line check
if len(sys.argv) < 2:
    print("USAGE python " + sys.argv[0] + " <port number>")
    sys.exit()

# port on which to listen
serverPort = int(sys.argv[1])

# TCP socket
serverSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Binding socket to port
serverSocket.bind(('', serverPort))

serverSocket.listen(1)

print("Server ready to receive")

# -----------------------------------

def recv_all(socket, byte_num): # receive specified byte number from socket
    recv_buffer = b""
    temp_buffer = b""
    while len(recv_buffer) < byte_num:
        temp_buffer = socket.recv(byte_num)
        if not temp_buffer:
            break
        recv_buffer += temp_buffer
    return recv_buffer

def send_all(socket, data): # sends all data on socket
    bytes_sent = 0
    while bytes_sent != len(data):
        bytes_sent += socket.send(data[bytes_sent:])

def send_with_header(socket, data): # sends data with a 10 byte header
    size_string_data = str(len(data))
    while len(size_string_data) < 10:
        size_string_data = "0" + size_string_data
    send_all(socket, size_string_data.encode() + data)

def recv_with_header(socket): # returns data with a 10 byte size header
    buffer_size = recv_all(socket, 10)
    data_size = int(buffer_size)
    return recv_all(socket, data_size)

# connections and integration part added here
def connect_data_socket(address, port): #server connects to port
    data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    data_socket.connect((address[0], port))
    return data_socket

while True:
    print("Waiting on connection...")
    client_socket, address = serverSocket.accept()
    print("Accepted connection from: ", address)

    # start here!
    try:
        while True:
            command = recv_with_header(client_socket).decode().split()

    # ls

    # get

    # put

    except Exception:
        print("FAILURE: client disconnected")

    client_socket.close()
