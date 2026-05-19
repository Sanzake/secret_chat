import os
import socket
import ssl
from utils import send_file, authenticate
from config import HOST, PORT, BUFFER_SIZE


def main():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # ipv4 TCP
    secure_client = context.wrap_socket(client_socket, server_hostname="localhost")

    try:
        secure_client.connect((HOST, PORT))
        print("Connected secure TCP connection!")

        if not authenticate(secure_client):
            print("Authentication failed. Closing client.")
            return

        while True:
            message = input("Enter message: ")

            if message.lower() == "exit":
                secure_client.sendall(message.encode())
                print("Closing connection...")
                break

            if message.lower() == "file":
                path = input("Enter file path: ")
                if path.lower() == "exit":
                    print("Canceling sending file!")
                    continue

                if not os.path.exists(path):
                    print("File not found!")
                    continue

                secure_client.sendall(message.encode())
                data = secure_client.recv(BUFFER_SIZE)
                print(f"Server response: {data.decode()}")

                send_file(secure_client, path)

                data = secure_client.recv(BUFFER_SIZE)
                print(f"Server confirmation: {data.decode()}")
                continue

            else:
                secure_client.sendall(message.encode())

            data = secure_client.recv(BUFFER_SIZE)
            if not data:
                print("Server closed connection.")
                break
            print(f"Server response: {data.decode()}")
    except Exception as e:
        print(f"Connection error! {e}")
    finally:
        secure_client.close()
        print("Socket is closed!")


if __name__ == "__main__":
    main()
