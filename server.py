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


#----------------------------------------------------------------// LS //-------------------------------------------------------------------------#
            if command[0].upper() == "LS":

                continue


#----------------------------------------------------------------// GET //-------------------------------------------------------------------------#
            if command[0].upper() == "GET":
            # check GET <file name> <port>
                if len(command) != 3 or not command[2].isdigit():
                    send_with_header(client_socket, b"Error: bad GET request")
                    print("FAILURE: bad GET request")
                    continue

                file_name = command[1]
                data_port = int(command[2])

                try:
                    file = open(file_name, "rb")
                except OSError:
                    send_with_header(client_socket, ("Error: file not found: " + file_name).encode())
                    print("FAILURE: get " + file_name + ": file not found")
                    continue

                file.seek(0, 2)
                file_size = file.tell()
                file.seek(0)

                send_with_header(client_socket, b"SUCCESS")

                bytes_sent = 0
                try:
                    data_socket = connect_data_socket(address, data_port)
                    try:
                        send_all(data_socket, str(file_size).zfill(10).encode())
                        while True:
                            chunk = file.read(65536)
                            if not chunk:
                                break
                            send_all(data_socket, chunk)
                            bytes_sent += len(chunk)

                    finally:
                        data_socket.close()
                except OSError as error:
                    print("FAILURE: get " + file_name + ": " + str(error))
                    file.close()
                    continue

                file.close()
                print("SUCCESS: get " + file_name + " and bytes sent: " + str(bytes_sent))
                continue


#----------------------------------------------------------------// PUT //-------------------------------------------------------------------------#
            if command[0].upper() == "PUT":
            # check for right input command
                if len(command) != 4 or not command[2].isdigit() or not command[3].isdigit():
                    send_with_header(client_socket, b"Error: bad PUT request")
                    print("Failure: bad PUT request")
                    continue
            
            file_name = command[1]
            data_port = int(command[2])
            file_size = int(command[3])

            # check for invalid file names
            if file_name == "":
                send_with_header(client_socket, b"Error: invalid file name")
                print("Failure: invalid file name")
                continue

            # accept request and connect to client port
            send_with_header(client_socket, b"OK")

            bytes_received = 0

            try:
                data_socket = connect_data_socket(address, data_port)
                try:
                    with open(file_name, "wb") as file:
                        while bytes_received < file_size:
                            chunk = recv_all(data_socket, min(65536, file_size - bytes_received))
                            if not chunk:
                                break
                            file.write(chunk)
                            bytes_received += len(chunk)
                finally:
                    data_socket.close()
            except OSError as error:
                send_with_header(client_socket, ("Error " + str(error)).encode())
                print("Failure: put " + file_name + ": " + str(error))
                continue

            if bytes_received != file_size:
                send_with_header(client_socket, b"Error: incomplete transfer")
                print("Failure: put " + file_name + " " + " had an incomplete transfer")
                continue

            send_with_header(client_socket, b"DONE")
            print("Success: put " + file_name + " and bytes received: " + str(bytes_received))



#----------------------------------------------------------------// QUIT //-------------------------------------------------------------------------#
            if command[0].upper() == "QUIT":
                print("Client quitting...")
                break
            
    except Exception:
        import traceback
        traceback.print_exc()
        print("FAILURE: client disconnected")

    client_socket.close()
