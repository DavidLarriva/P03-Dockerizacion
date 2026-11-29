# Realizado con IA y revisado por David Larriva
from psycopg.types.json import Jsonb

from .bd import conectar

COMBINACIONES_VALIDAS = {
    ("PREPARACION", "EN_PREPARACION", "cocina"),
    ("PREPARACION", "LISTO", "cocina"),
    ("PAGO", "PENDIENTE", "caja"),
    ("PAGO", "PAGADO", "caja"),
    ("FACTURACION", "FACTURADO", "facturacion"),
    ("FACTURACION", "FACTURACION_PENDIENTE", "facturacion"),
    ("ENTREGA", "ENTREGADO", "api"),
}

ORDEN = {
    "PREPARACION": ("estadoPreparacion", {"RECIBIDO": 0, "EN_PREPARACION": 1, "LISTO": 2}),
    "PAGO": ("estadoPago", {"PENDIENTE": 0, "PAGADO": 1}),
    "FACTURACION": ("estadoFacturacion", {None: 0, "FACTURACION_PENDIENTE": 1, "FACTURADO": 2}),
}

APLICADO = "APLICADO"
DUPLICADO = "DUPLICADO"
INVALIDO = "INVALIDO"
DESCONOCIDO = "DESCONOCIDO"
SIN_CAMBIO = "SIN_CAMBIO"


def leer_para_actualizar(con, id_pedido):
    fila = con.execute(
        "SELECT datos FROM pedidos WHERE id_pedido = %s FOR UPDATE", (id_pedido,)
    ).fetchone()
    return fila[0] if fila else None


def actualizar(con, pedido):
    con.execute(
        "UPDATE pedidos SET datos = %s WHERE id_pedido = %s", (Jsonb(pedido), pedido["idPedido"])
    )


class RepositorioPedidos:
    def guardar(self, pedido):
        with conectar() as con:
            con.execute(
                "INSERT INTO pedidos (id_pedido, datos) VALUES (%s, %s)",
                (pedido["idPedido"], Jsonb(pedido)),
            )

    def eliminar(self, id_pedido):
        with conectar() as con:
            con.execute("DELETE FROM pedidos WHERE id_pedido = %s", (id_pedido,))

    def obtener(self, id_pedido):
        with conectar() as con:
            fila = con.execute(
                "SELECT datos FROM pedidos WHERE id_pedido = %s", (id_pedido,)
            ).fetchone()
            return fila[0] if fila else None

    def marcar_entregado(self, id_pedido):
        with conectar() as con:
            pedido = leer_para_actualizar(con, id_pedido)
            if pedido:
                pedido["entregado"] = True
                actualizar(con, pedido)
            return pedido

    def aplicar_evento(self, evento):
        if not isinstance(evento, dict):
            return INVALIDO
        id_evento = evento.get("idEvento")
        id_pedido = evento.get("idPedido")
        combinacion = (evento.get("tipo"), evento.get("estado"), evento.get("origen"))
        if not id_evento or not id_pedido or combinacion not in COMBINACIONES_VALIDAS:
            return INVALIDO
        with conectar() as con:
            nuevo = con.execute(
                "INSERT INTO eventos_procesados (id_evento) VALUES (%s) "
                "ON CONFLICT DO NOTHING RETURNING id_evento",
                (id_evento,),
            ).fetchone()
            if nuevo is None:
                return DUPLICADO
            pedido = leer_para_actualizar(con, id_pedido)
            if pedido is None:
                return DESCONOCIDO
            tipo, estado, _ = combinacion
            if tipo == "ENTREGA":
                if pedido["entregado"]:
                    return SIN_CAMBIO
                pedido["entregado"] = True
                actualizar(con, pedido)
                return APLICADO
            campo, orden = ORDEN[tipo]
            if orden[estado] <= orden[pedido[campo]]:
                return SIN_CAMBIO
            pedido[campo] = estado
            actualizar(con, pedido)
            return APLICADO
