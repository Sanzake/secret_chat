import os
from config import CHUNK_SIZE, BUFFER_SIZE


def send_file(client_socket, file_path):
    size = str(os.path.getsize(file_path))
    name_only = os.path.basename(file_path)

    client_socket.sendall(f"{name_only}\n".encode())
    client_socket.sendall(f"{size}\n".encode())
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            client_socket.sendall(chunk)


def authenticate(sock):
    sock.sendall(b"CONNECT_TCP")

    while True:
        data = sock.recv(BUFFER_SIZE)
        if not data:
            print("Server closed connection.")
            return False
        response = data.decode()

        if "Login failed" in response:
            clean_error = response.replace("REQ_LOGIN", "").strip()
            print(clean_error)
        elif "Welcome" in response:
            print(response)
            return True
        if "REQ_LOGIN" in response:
            nickname = input("Enter nickname: ")
            sock.sendall(nickname.encode())
        elif "REQ_PASSWORD" in response:
            password = input("Enter password: ")
            sock.sendall(password.encode())
