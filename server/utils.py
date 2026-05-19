import os
from config import CHUNK_SIZE


def recv_line(conn):
    result = b""
    while True:
        char = conn.recv(1)
        if char == b"\n" or char == b"":
            break
        result += char
    return result.decode()


def recv_file(conn, addr):
    raw_name = recv_line(conn)

    try:
        size_str = recv_line(conn)

        if not raw_name or not size_str:
            print(f"CONNECTION lost with {addr} during metadata transfer.")
            return
        size = int(size_str)
    except ValueError:
        print(f"INVALID file size received from {addr}")
        return

    name_only = os.path.basename(raw_name)
    path = os.path.join("chat", "server", "downloads", name_only)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    received = 0
    with open(path, "wb") as f:
        while received < size:
            to_read = min(CHUNK_SIZE, size - received)
            chunk = conn.recv(to_read)
            if not chunk:
                break
            f.write(chunk)
            received += len(chunk)

    print(f"File from {addr} saved: {name_only}")
    conn.sendall(f"SERVER received file '{name_only}'".encode())
