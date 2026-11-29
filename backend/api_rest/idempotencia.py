# Realizado con IA y revisado por David Larriva
import time
import uuid
from dataclasses import dataclass

from psycopg.types.json import Jsonb

from .bd import conectar

EN_PROCESO = "EN_PROCESO"
COMPLETADA = "COMPLETADA"
LIBERADA = "LIBERADA"

NUEVA = "NUEVA"
EN_CURSO = "EN_CURSO"
REUTILIZADA = "REUTILIZADA"
REPETIDA = "REPETIDA"


@dataclass
class Entrada:
    estado: str
    huella: str
    token: str
    creada: float
    id_pedido: str
    respuesta: dict | None = None


@dataclass
class Reserva:
    resultado: str
    token: str | None = None
    id_pedido: str | None = None
    respuesta: dict | None = None


class RegistroIdempotencia:
    def __init__(self, vencimiento_s):
        self._vencimiento_s = vencimiento_s

    def reservar(self, clave, huella):
        with conectar() as con:
            con.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (clave,))
            fila = con.execute(
                "SELECT estado, huella, token, creada, id_pedido, respuesta "
                "FROM claves_idempotencia WHERE clave = %s",
                (clave,),
            ).fetchone()
            entrada = Entrada(*fila) if fila else None
            if entrada and entrada.estado == EN_PROCESO and self._vencida(entrada):
                entrada.estado = LIBERADA
            if entrada is None or entrada.estado == LIBERADA:
                id_pedido = entrada.id_pedido if entrada and entrada.huella == huella else str(uuid.uuid4())
                token = str(uuid.uuid4())
                con.execute(
                    "INSERT INTO claves_idempotencia (clave, estado, huella, token, creada, id_pedido) "
                    "VALUES (%s, %s, %s, %s, %s, %s) "
                    "ON CONFLICT (clave) DO UPDATE SET estado = EXCLUDED.estado, huella = EXCLUDED.huella, "
                    "token = EXCLUDED.token, creada = EXCLUDED.creada, id_pedido = EXCLUDED.id_pedido, respuesta = NULL",
                    (clave, EN_PROCESO, huella, token, time.time(), id_pedido),
                )
                return Reserva(NUEVA, token=token, id_pedido=id_pedido)
            if entrada.huella != huella:
                return Reserva(REUTILIZADA)
            if entrada.estado == EN_PROCESO:
                return Reserva(EN_CURSO)
            return Reserva(REPETIDA, respuesta=entrada.respuesta)

    def completar(self, clave, token, respuesta):
        with conectar() as con:
            con.execute(
                "UPDATE claves_idempotencia SET estado = %s, respuesta = %s WHERE clave = %s AND token = %s",
                (COMPLETADA, Jsonb(respuesta), clave, token),
            )

    def liberar(self, clave, token):
        with conectar() as con:
            con.execute(
                "UPDATE claves_idempotencia SET estado = %s "
                "WHERE clave = %s AND token = %s AND estado = %s",
                (LIBERADA, clave, token, EN_PROCESO),
            )

    def _vencida(self, entrada):
        return time.time() - entrada.creada > self._vencimiento_s
