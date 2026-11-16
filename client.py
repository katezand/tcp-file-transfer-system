import socket, sys

# command line checks
if len(sys.argv) < 3:
    print("USAGE python " + sys.argv[0] + " <server machine> <server port>")
    sys.exit()

server_name = sys.argv[1]
server_port = int(sys.argv[2])

# -----------------------------------

def recv_all(socket, byte_num):
    recv_buffer = b""
    temp_buffer = b""
    while len(recv_buffer) < byte_num:
        temp_buffer = socket.recv(byte_num)
        if not temp_buffer:
            break
        recv_buffer += temp_buffer
    return recv_buffer

def send_all(socket, data):
    bytes_sent = 0
    while bytes_sent != len(data):
        bytes_sent += socket.send(data[bytes_sent:])

def send_with_header(socket, data):
    data_size_string = str(len(data))
    while len(data_size_string) < 10:
        data_size_string = "0" + data_size_string
    send_all(socket, data_size_string.encode() + data)

def recv_with_header(socket):
    size_buffer = recv_all(socket, 10)
    data_size = int(size_buffer)
    return recv_all(socket, data_size)

def get_ephermeral_socket(): # generate ephermeral port
    welcome_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    welcome_socket.bind(('',0))
    welcome_socket.listen(1)
    return welcome_socket, welcome_socket.getsockname()[1]

# connections/integration part added here
# send "request" "port" and return data socket, no return if there is a failure
def open_data_channel(request):
    welcome_socket, port = get_ephermeral_socket()
    send_with_header(client_socket, (request + " " + str(port)).encode())
    status = recv_with_header(client_socket).decode()
    if status != "SUCCESS":
        print(status)
        welcome_socket.close()
        return None
    data_socket, address = welcome_socket.accept()
    welcome_socket.close()
    return data_socket

# create socket and connect to server
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((server_name, server_port))

while True:
    command = input("ftp> ").split()
    if not command:
        continue

#----------------------------------------------------------------// LS //-------------------------------------------------------------------------#
    if command[0] == "ls":
        # start ls command here
        
        # send the LS request and open the data connection
        data_socket = open_data_channel("LS")

        if data_socket is None:
            continue

        try:
            # first 10 bytes tell us the listing size
            header = recv_all(data_socket, 10)

            if len(header) != 10 or not header.isdigit():
                raise ValueError("Invalid size header")

            listing_size = int(header)

            # receive the file list from the server
            listing = recv_all(data_socket, listing_size)

        except (OSError, ValueError) as error:
            print("LS: " + str(error))
            continue

        finally:
            data_socket.close()

        # get the final response from the server 
        status = recv_with_header(client_socket).decode()
        if status == "DONE" and len(listing) == listing_size:
            # display the files
            if listing:
                print(listing.decode(), end="")
            else:
                print("No files found")
            print("ls: " + str(len(listing)) + " bytes transferred")
        elif len(listing) != listing_size:
            print("LS: incomplete transfer")
        else:
            print(status)

        pass


#----------------------------------------------------------------// GET //-------------------------------------------------------------------------#
    elif command[0] == "get" and len(command) == 2: # GET command

        file_name = command[1]

        # sends "GET <file_name> <port>", waits for SUCCESS, returns the data socket
        data_socket = open_data_channel("GET " + file_name)
        if data_socket is None:
            continue   # server sent an error; open_data_channel already printed it

        # first 10 bytes on the data channel = file size
        try:
            file_size = int(recv_all(data_socket, 10))
        except ValueError:
            print("GET: bad response from server")
            data_socket.close()
            continue

        # receive file contents and write to disk
        bytes_received = 0
        with open(file_name, "wb") as file:
            while bytes_received < file_size:
                chunk = recv_all(data_socket, min(65536, file_size - bytes_received))
                if not chunk:
                    break
                file.write(chunk)
                bytes_received += len(chunk)

        # close the data connection
        data_socket.close()

        status = recv_with_header(client_socket).decode()

        # check the transfer and server response
        if bytes_received == file_size and status == "DONE":
            print(file_name + " has been transferred and there were " + str(bytes_received) + " bytes transferred")
        else:
            print("GET: incomplete transfer of " + file_name)



#----------------------------------------------------------------// PUT //-------------------------------------------------------------------------#
    elif command[0] == "put" and len(command) == 2: # PUT command
        # check local file and get size
        file_name = command[1]
        try:
            file = open(file_name, "rb")
        except OSError:
            print("PUT: local file not found: " + file_name)
            continue
        file.seek(0,2)
        file_size = file.tell()
        file.seek(0)

        # send PUT <file_name> <port> <size> and wait for response
        welcome_socket, port = get_ephermeral_socket()

        send_with_header(client_socket, ("Put " + file_name + " " + str(port) + " " + str(file_size)).encode())
        status = recv_with_header(client_socket).decode()
        if status != "SUCCESS":
            print(status)
            welcome_socket.close()
            file.close()
            continue

        # server connects to port and sends file contents
        data_socket, data_address = welcome_socket.accept()
        welcome_socket.close()
        bytes_sent = 0
        while True:
            chunk = file.read(65536) # buffer size 65536
            if not chunk:
                break
            send_all(data_socket, chunk)
            bytes_sent += len(chunk)
        file.close()
        data_socket.close()

        # wait for completion and print transfer results
        status = recv_with_header(client_socket).decode()
        if status == "DONE":
            print(file_name + " has been transferred and there were " + str(bytes_sent) + " bytes transferred")
        else:
            print(status)

    elif command[0] == "quit":
        # close command here
        send_with_header(client_socket, b"QUIT")
        response = recv_with_header(client_socket).decode()
        print(response)
        client_socket.close()
        break

    else:
        print("ftp> commands: get <file name>, put <file name>, ls, quit")
