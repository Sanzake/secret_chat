from config import BUFFER_SIZE
from utils import recv_file
from auth import login_user


def tcp_handler(request, conn, addr):
    try:
        while True:
            conn.sendall(b"REQ_LOGIN")
            data = conn.recv(BUFFER_SIZE)
            if not data:
                return
            nickname = data.decode().strip()

            conn.sendall(b"REQ_PASSWORD")
            data = conn.recv(BUFFER_SIZE)
            if not data:
                return
            password = data.decode().strip()

            success, result_data = login_user(nickname, password)
            if not success:
                conn.sendall(f"LOGIN FAILED: {result_data}".encode())
                continue
            break

        current_user = nickname

        print(f"User '{current_user}' successfully authenticated from {addr}")

        conn.sendall(
            f"Welcome to the chat, {current_user}! Type your message:".encode()
        )

        while True:
            data = conn.recv(BUFFER_SIZE)
            if not data:
                break

            try:
                message = data.decode().strip()
            except UnicodeDecodeError:
                print(f"Received non-text data from {addr}")
                continue

            if message.lower() == "exit":
                conn.sendall(b"Goodbye!")
                break

            if message.lower() == "file":
                conn.sendall("Waiting for file...".encode())
                recv_file(conn, addr)

            else:
                print(f"MESSAGE from {addr}: {message}")
                conn.sendall(f"SERVER received '{message}'".encode())
    except Exception as e:
        print(f"ERROR in tcp_handler for {addr}: {e}")
