import socket
from common import send_json

HOST = "127.0.0.1"
PORT = 5000

sock = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

sock.connect((HOST, PORT))

for i in range(1, 21):

    send_json(sock, {
        "type": "NEW_TASK",
        "task_id": i,
        "operation": "prime",
        "input": 100000
    })

print("20 tasks submitted")
