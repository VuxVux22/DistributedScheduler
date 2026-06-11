import json

def send_json(conn, data):
    message = json.dumps(data) + "\n"
    conn.sendall(message.encode())

def recv_json(conn):
    buffer = ""

    while True:
        data = conn.recv(1024)

        if not data:
            return None

        buffer += data.decode()

        if "\n" in buffer:
            msg, _ = buffer.split("\n", 1)
            return json.loads(msg)
