-- Realizado con IA y revisado por David Larriva
CREATE TABLE pedidos (
    id_pedido TEXT PRIMARY KEY,
    datos JSONB NOT NULL
);

CREATE TABLE eventos_procesados (
    id_evento TEXT PRIMARY KEY
);

CREATE TABLE claves_idempotencia (
    clave TEXT PRIMARY KEY,
    estado TEXT NOT NULL,
    huella TEXT NOT NULL,
    token TEXT NOT NULL,
    creada DOUBLE PRECISION NOT NULL,
    id_pedido TEXT NOT NULL,
    respuesta JSONB
);
