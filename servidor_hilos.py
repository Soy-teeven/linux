import socket
import threading
import time

HOST = "0.0.0.0"
PORT = 65432


def atender_cliente(conn, addr):
    with conn:
        print("Cliente conectado:", addr)

        data = conn.recv(1024)

        if data:
            mensaje = data.decode("utf-8", errors="replace")
            print("Mensaje recibido:", mensaje)

            time.sleep(3)

            conn.sendall(f"Recibido: {mensaje}".encode("utf-8"))

            print("Cliente atendido:", addr)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print("Servidor concurrente escuchando en puerto", PORT)

    while True:
        conn, addr = server.accept()

        hilo = threading.Thread(
            target=atender_cliente,
            args=(conn, addr)
        )

        hilo.start()
