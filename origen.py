import socket
import json
import base64
import struct

PUERTO = 5000

NODOS = [
    "192.168.20.10",
    "192.168.20.12"
]


def enviar(conexion, objeto):
    datos = json.dumps(objeto).encode()

    conexion.sendall(
        struct.pack("!I", len(datos)) + datos
    )



def recibir_exacto(conexion, cantidad):
    datos = b""

    while len(datos) < cantidad:
        bloque = conexion.recv(cantidad - len(datos))

        if not bloque:
            raise ConnectionError("Conexion cerrada")

        datos += bloque

    return datos


def recibir(conexion):
    longitud = struct.unpack(
        "!I",
        recibir_exacto(conexion, 4)
    )[0]

    return json.loads(
        recibir_exacto(conexion, longitud).decode()
    )


with open("tarea_agente.py", "rb") as archivo:
    codigo = archivo.read()


codigo_base64 = base64.b64encode(codigo).decode()

estado = {
    "contador": 0,
    "visitas": []
}


for nodo in NODOS:
    print("\nEnviando agente a:", nodo)

    with socket.create_connection(
        (nodo, PUERTO),
        timeout=10
    ) as conexion:

        paquete = {
            "codigo": codigo_base64,
            "estado": estado
        }

        enviar(conexion, paquete)

        respuesta = recibir(conexion)

        if not respuesta["ok"]:
            raise RuntimeError(respuesta["error"])

        estado = respuesta["estado"]

        print("Estado recibido:", estado)


print("\nRECORRIDO COMPLETADO")
print("Contador final:", estado["contador"])
print("Visitas:", estado["visitas"])
