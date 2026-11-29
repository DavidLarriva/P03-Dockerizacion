# Evidencia 3 — Servicios internos inaccesibles desde el exterior

## Objetivo

Verificar el aislamiento de los servicios internos de CampusBite y comprobar que el proxy Nginx sea el único punto de entrada publicado hacia el exterior.

## Prueba 21: acceso del proxy a los servicios internos

Desde el contenedor del proxy se probaron las conexiones hacia la API, PostgreSQL y Kafka.

**Resultados observados:**

![Prueba 1](/docs/imagenes/03-servicios-internos-aislados.png)

- `wget http://api:8000/menu`: responde correctamente.
- `wget http://postgres:5432`: `bad address`.
- `wget http://kafka:9092`: `bad address`.

El proxy puede comunicarse con la API, pero no puede resolver los nombres de PostgreSQL ni Kafka porque no comparte la red interna con esos servicios.

## Prueba 2: salida a Internet desde la red interna

Desde el contenedor de Cocina se intentó acceder a un sitio externo.

**Resultado obtenido:**

![Prueba 2](/docs/imagenes/03-red-interna-sin-internet.png)

La conexión no pudo resolverse, debido a que la red interna está configurada con `internal: true` y no permite salida a Internet.

## Explicación

Las pruebas demuestran que la arquitectura separa los servicios según su función y nivel de exposición. Nginx actúa como única entrada publicada y permite acceder a los servicios que necesita atender. PostgreSQL y Kafka permanecen aislados en la red interna, sin acceso directo desde el exterior ni desde el proxy. Además, la configuración `internal: true` impide que los servicios conectados a esa red tengan salida a Internet.