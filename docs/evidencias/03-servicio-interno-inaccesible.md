# Evidencia 3 — Servicios internos inaccesibles desde el exterior

## Objetivo

Verificar el aislamiento de los servicios internos de CampusBite y comprobar que el proxy Nginx sea el único punto de entrada publicado hacia el exterior.

## Prueba 1: acceso desde fuera

Desde la máquina anfitriona se intentó entrar directo a la API y a PostgreSQL, y luego por el proxy. Se ejecutó en la máquina de David, donde el proxy usa el puerto 8090 porque el 8080 estaba ocupado.

```
$ curl -m 2 localhost:8000/menu
curl: (7) Failed to connect to localhost port 8000 after 1 ms: Couldn't connect to server

$ curl -m 2 localhost:5432
curl: (7) Failed to connect to localhost port 5432 after 0 ms: Couldn't connect to server

$ curl -s -o /dev/null -w "%{http_code}\n" localhost:8090/menu
200

$ docker compose ps --format '{{.Service}}: {{.Ports}}'
api: 8000/tcp
api: 8000/tcp
caja: 8001/tcp, 50051/tcp
cocina:
estadisticas: 8002/tcp
facturacion:
kafka: 9092/tcp
notificaciones: 8765/tcp
postgres: 5432/tcp
proxy: 0.0.0.0:8090->80/tcp, [::]:8090->80/tcp
```

Solo el proxy tiene un puerto publicado (`0.0.0.0:...`). Los demás muestran únicamente su puerto interno, que no existe para el host. Por eso la API y PostgreSQL no responden desde fuera, pero el menú sí llega a través del proxy.

## Prueba 2: acceso del proxy a los servicios internos

Desde el contenedor del proxy se probaron las conexiones hacia la API, PostgreSQL y Kafka.

**Resultados observados:**

![Prueba 1](/docs/imagenes/03-servicios-internos-aislados.png)

- `wget http://api:8000/menu`: responde correctamente.
- `wget http://postgres:5432`: `bad address`.
- `wget http://kafka:9092`: `bad address`.

El proxy puede comunicarse con la API, pero no puede resolver los nombres de PostgreSQL ni Kafka porque no comparte la red interna con esos servicios.

## Prueba 3: salida a Internet desde la red interna

Desde el contenedor de Cocina se intentó acceder a un sitio externo.

**Resultado obtenido:**

![Prueba 2](/docs/imagenes/03-red-interna-sin-internet.png)

La conexión no pudo resolverse, debido a que la red interna está configurada con `internal: true` y no permite salida a Internet.

## Explicación

Las pruebas demuestran que la arquitectura separa los servicios según su función y nivel de exposición. Nginx actúa como única entrada publicada y permite acceder a los servicios que necesita atender. PostgreSQL y Kafka permanecen aislados en la red interna, sin acceso directo desde el exterior ni desde el proxy. Además, la configuración `internal: true` impide que los servicios conectados a esa red tengan salida a Internet.