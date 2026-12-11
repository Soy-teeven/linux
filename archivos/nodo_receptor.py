import base64
import hashlib
import json
import os
import socket
import struct
import subprocess
import sys
import tempfile

PUERTO = 5000
MAX_BYTES = 65536


def recibir_exacto(conexion, cantidad):
    datos = b''

    while len(datos) < cantidad:
        bloque = conexion.recv(cantidad - len(datos))

        if not bloque:
            raise ConnectionError("Conexion cerrada")

        datos += bloque

    return datos


def recibir(conexion):
    longitud = struct.unpack(
        '!I',
        recibir_exacto(conexion, 4)
    )[0]

    if longitud > MAX_BYTES:
        raise ValueError("Paquete demasiado grande")

    datos = recibir_exacto(conexion, longitud)

    return json.loads(datos.decode())


def enviar(conexion, objeto):
    datos = json.dumps(objeto).encode()

    conexion.sendall(
        struct.pack('!I', len(datos)) + datos
    )


def ejecutar(paquete):
    codigo = base64.b64decode(paquete['codigo'])

    huella = hashlib.sha256(codigo).hexdigest()

    with open('hash_autorizado.txt', 'r') as archivo:
        hash_autorizado = archivo.read().split()[0]

    if huella != hash_autorizado:
        raise ValueError("La huella SHA-256 no coincide")

    with tempfile.TemporaryDirectory() as directorio:
        ruta = os.path.join(directorio, 'agente.py')

        with open(ruta, 'wb') as archivo:
            archivo.write(codigo)

        resultado = subprocess.run(
            [sys.executable, '-I', '-S', ruta],
            input=json.dumps(paquete['estado']),
            capture_output=True,
            text=True,
            timeout=5,
            cwd=directorio
        )

        if resultado.returncode != 0:
            raise RuntimeError(resultado.stderr)

        return json.loads(resultado.stdout)


def atender(conexion):
    try:
        paquete = recibir(conexion)

        estado = ejecutar(paquete)

        enviar(conexion, {
            'ok': True,
            'estado': estado
        })

        print("Agente ejecutado correctamente")
        print("Estado:", estado)

    except Exception as error:
        enviar(conexion, {
            'ok': False,
            'error': str(error)
        })

        print("Error:", error)


def servidor():
    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    ) as servidor:

        servidor.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

        servidor.bind(('0.0.0.0', PUERTO))
        servidor.listen()

        print("Receptor escuchando en puerto", PUERTO)

        while True:
            conexion, direccion = servidor.accept()

            with conexion:
                print("Conexion recibida desde:", direccion)
                atender(conexion)


if __name__ == '__main__':
    servidor()
