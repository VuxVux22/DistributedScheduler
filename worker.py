import socket
import threading
import time
import sys

from common import send_json, recv_json
from tasks import count_primes, monte_carlo_pi

HOST = "127.0.0.1"
PORT = 5000

worker_id = int(sys.argv[1])

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST, PORT))

send_json(sock, {
    "type": "REGISTER",
    "worker_id": worker_id
})


def heartbeat():

    while True:

        try:
            send_json(sock, {
                "type": "HEARTBEAT",
                "worker_id": worker_id
            })

            time.sleep(2)

        except:
            break


threading.Thread(
    target=heartbeat,
    daemon=True
).start()

print(f"Worker {worker_id} started")

while True:

    msg = recv_json(sock)

    if msg is None:
        break

    if msg["type"] == "TASK":

        task_id = msg["task_id"]
        operation = msg["operation"]
        value = msg["input"]

        print(
            f"Worker {worker_id} running task {task_id}"
        )

        if operation == "prime":
            result = count_primes(value)

        elif operation == "pi":
            result = monte_carlo_pi(value)

        else:
            result = "Unknown operation"

        send_json(sock, {
            "type": "RESULT",
            "task_id": task_id,
            "worker_id": worker_id,
            "output": str(result)
        })
