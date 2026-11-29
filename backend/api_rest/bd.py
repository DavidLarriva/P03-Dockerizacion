# Realizado con IA y revisado por David Larriva
import psycopg

from . import config


def conectar():
    with open(config.DB_CLAVE_ARCHIVO) as archivo:
        clave = archivo.read().strip()
    return psycopg.connect(
        host=config.DB_HOST,
        dbname=config.DB_NOMBRE,
        user=config.DB_USUARIO,
        password=clave,
    )
