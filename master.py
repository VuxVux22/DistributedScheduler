import socket
import threading
import time
from queue import Queue

from common import send_json, recv_json

HOST = "0.0.0.0"
PORT = 5000

workers = {}
tasks = {}

task_queue = Queue()

lock = threading.Lock()


class WorkerInfo:

    def __init__(self, worker_id, conn):

        self.worker_id = worker_id
        self.conn = conn

        self.alive = True
        self.current_load = 0
        self.last_heartbeat = time.time()


def get_least_loaded_worker():

    alive_workers = [
        w for w in workers.values()
        if w.alive
    ]

    if len(alive_workers) == 0:
        return None

    return min(
        alive_workers,
        key=lambda w: w.current_load
    )


def scheduler():

    while True:

        if not task_queue.empty():

            worker = get_least_loaded_worker()

            if worker is None:
                time.sleep(1)
                continue

            task = task_queue.get()

            send_json(
                worker.conn,
                {
                    "type": "TASK",
                    "task_id": task["task_id"],
                    "operation": task["operation"],
                    "input": task["input"]
                }
            )

            worker.current_load += 1

            task["status"] = "RUNNING"
            task["assigned_worker"] = worker.worker_id

            print(
                f"Task {task['task_id']} -> Worker {worker.worker_id}"
            )

        time.sleep(0.1)


def heartbeat_monitor():

    while True:

        now = time.time()

        with lock:

            for wid, worker in workers.items():

                if (
                    worker.alive and
                    now - worker.last_heartbeat > 6
                ):

                    worker.alive = False

                    print(
                        f"Worker {wid} FAILED"
                    )

                    for task in tasks.values():

                        if (
                            task["status"] == "RUNNING"
                            and
                            task["assigned_worker"] == wid
                        ):

                            task["status"] = "READY"
                            task["assigned_worker"] = None

                            task_queue.put(task)

                            print(
                                f"Task {task['task_id']} reassigned"
                            )

        time.sleep(1)


def handle_client(conn):

    while True:

        msg = recv_json(conn)

        if msg is None:
            break

        if msg["type"] == "REGISTER":

            wid = msg["worker_id"]

            with lock:

                workers[wid] = WorkerInfo(
                    wid,
                    conn
                )

            print(
                f"Worker {wid} registered"
            )

        elif msg["type"] == "HEARTBEAT":

            wid = msg["worker_id"]

            if wid in workers:

                workers[wid].last_heartbeat = time.time()

        elif msg["type"] == "RESULT":

            tid = msg["task_id"]

            print(
                f"Task {tid} completed by Worker {msg['worker_id']}"
            )

            print(
                f"Result: {msg['output']}"
            )

            tasks[tid]["status"] = "COMPLETED"

            workers[
                msg["worker_id"]
            ].current_load -= 1

        elif msg["type"] == "NEW_TASK":

            task = {
                "task_id": msg["task_id"],
                "operation": msg["operation"],
                "input": msg["input"],
                "status": "READY",
                "assigned_worker": None
            }

            tasks[msg["task_id"]] = task

            task_queue.put(task)

            print(
                f"Task {msg['task_id']} queued"
            )


server = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

server.bind((HOST, PORT))
server.listen()

print("Master started")

threading.Thread(
    target=scheduler,
    daemon=True
).start()

threading.Thread(
    target=heartbeat_monitor,
    daemon=True
).start()

while True:

    conn, addr = server.accept()

    threading.Thread(
        target=handle_client,
        args=(conn,),
        daemon=True
    ).start()
