import urllib.parse
import auth


def http_handler(request, conn):
    lines = request.split("\r\n")
    if not lines:
        return

    first_line = lines[0]
    parts = first_line.split(" ")
    if len(parts) < 2:
        return
    method = parts[0]
    path = parts[1]

    # open html
    if method == "GET" and path == "/":
        try:
            with open("client/register.html", "r", encoding="utf-8") as f:
                content = f.read()
            response = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/html; charset=utf-8\r\n"
                f"Content-Length: {len(content.encode('utf-8'))}\r\n"
                "Connection: close\r\n"
                "\r\n"
                f"{content}"
            )
        except FileNotFoundError:
            response = "HTTP/1.1 404 NOT FOUND\r\n\r\nPage not found"
        conn.sendall(response.encode("utf-8"))

    elif method == "POST" and path == "/register":
        sections = request.split("\r\n\r\n")
        if len(sections) > 1:
            body = sections[1]
            params = urllib.parse.parse_qs(body)

            nick = params.get("nickname", [""])[0]
            password = params.get("password", [""])[0]

            if not auth.is_valid_nickname(nick):
                msg = "INVALID nickname format!"
            elif not auth.is_valid_password(password):
                msg = "Password is too weak or invalid characters!"
            elif auth.is_nickname_taken(nick):
                msg = "Nickname already taken!"
            else:
                if auth.register_user(nick, password):
                    msg = "SUCCESS! You are registered."
                else:
                    msg = "Registration failed (Database error)."

            response = f"HTTP/1.1 200 OK\r\nContent-Type: text/plain; charset=utf-8\r\n\r\n{msg}"
            conn.sendall(response.encode("utf-8"))
