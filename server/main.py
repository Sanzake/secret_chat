import socket
import threading
import ssl
from config import HOST, PORT, BUFFER_SIZE
import auth
from http_handler import http_handler
from tcp_handler import tcp_handler


def handle_client(conn, addr):
    print(f"CONNECTED by {addr}")

    try:
        data = conn.recv(BUFFER_SIZE)
        if not data:
            return

        try:
            request = data.decode().strip()
        except UnicodeDecodeError:
            print(f"Received non-text data from {addr}")
            return

        # HTTP
        if "HTTP/1.1" in request:
            http_handler(request, conn)
            return

        # TCP
        tcp_handler(request, conn, addr)
    except Exception as e:
        print(f"Error with {addr}: {e}")
    finally:
        conn.close()
        print(f"CONNECTION with {addr} closed.")


def main():
    auth.initialize_db()

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile="server/cert.pem", keyfile="server/key.pem")

    # ipv4 TCP
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # даже если TIME_WAIT разрешит открыть занятый сокет
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # биндит данный сокет с железом
    server_socket.bind((HOST, PORT))
    server_socket.listen()

    secure_socket = context.wrap_socket(server_socket, server_side=True)
    print(f"Secure TLS server listening on {HOST}:{PORT}")

    try:
        while True:
            try:
                # тут сервер ждет пока к нему не постучат, аксепт возвращает новый сокет для разговора и имя стучавщего
                conn, addr = secure_socket.accept()
            except ssl.SSLError as e:
                print(f"TLS HANDSHAKE failed: {e}")
                continue
            # как только клиент постучался создается новый тред
            client_thread = threading.Thread(target=handle_client, args=(conn, addr))
            client_thread.start()

            # считаем сколько присоединилось -1 главный поток
            active_connections = threading.active_count() - 1
            print(f"[ACTIVE CONNECTIONS] {active_connections}")
    finally:
        secure_socket.close()


if __name__ == "__main__":
    main()
