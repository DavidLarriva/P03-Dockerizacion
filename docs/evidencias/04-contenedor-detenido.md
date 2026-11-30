# Evidencia 4 — Comportamiento ante la caída de contenedores

## Objetivo

Comprobar cómo responde CampusBite cuando uno de sus contenedores deja de funcionar durante la creación de pedidos y verificar los mecanismos de recuperación del sistema.

## Procedimiento general

Se utilizó una función que genera 50 solicitudes POST, con un intervalo de 0,2 segundos entre cada una, mientras se detenían diferentes contenedores desde otra terminal.

## Prueba 1: detener una réplica de la API

Se ejecutó la carga de pedidos y, mientras se procesaban las solicitudes, se detuvo temporalmente el contenedor `campusbite-api-1`.

**Comandos ejecutados:**

```bash
carga a1

docker stop campusbite-api-1

docker start campusbite-api-1
```

**Resultado obtenido:**


![Prueba 1](/docs/imagenes/04-caida-replica-api.png)

**Explicación:**

Las 50 solicitudes respondieron `201`, sin ningún error. No lo esperábamos: pensábamos ver algunos fallos mientras la réplica estaba detenida. La razón es que, cuando Nginx no logra conectarse con una réplica, reintenta la misma solicitud en la otra IP de `api` (`proxy_next_upstream`, activo por defecto). Por eso el cliente no nota la caída de una réplica.

## Prueba 2: detener PostgreSQL

Se generaron solicitudes mientras se detenía temporalmente el contenedor `campusbite-postgres-1`.

**Comandos ejecutados:**

```bash
carga b1

docker stop campusbite-postgres-1

docker start campusbite-postgres-1
```

**Resultado obtenido:**

![Prueba 2](/docs/imagenes/04-caida-postgres.png)

**Explicación:**

Cuando PostgreSQL no está disponible, la API no puede guardar nuevos pedidos y responde con un error de servicio no disponible (`503`). Cuando la base de datos vuelve a estar disponible, las solicitudes posteriores pueden procesarse nuevamente sin necesidad de reiniciar manualmente la API.

## Prueba 3: detener Kafka

Se enviaron solicitudes mientras se detenía temporalmente el contenedor `campusbite-kafka-1`.

**Comandos ejecutados:**

```bash
carga c1

docker stop campusbite-kafka-1

docker start campusbite-kafka-1
```

**Resultado obtenido:**

![Prueba 3](/docs/imagenes/04-caida-kafka.png)

**Explicación:**

Kafka participa en la comunicación entre los servicios. Cuando no está disponible y no confirma el envío del evento dentro del tiempo establecido, la API responde con `503`. Una vez que Kafka vuelve a funcionar, el sistema puede procesar nuevas solicitudes.

## Prueba 4: recuperación automática de Cocina

Se simuló la terminación del proceso principal del contenedor de Cocina para comprobar la política de reinicio automático.

**Comandos ejecutados:**

```bash
docker kill campusbite-cocina-1

docker compose ps cocina

docker compose up -d cocina

docker exec campusbite-cocina-1 python -c "import os,signal; os.kill(1, signal.SIGINT)"

sleep 5

docker inspect -f '{{.State.Status}} reinicios={{.RestartCount}}' campusbite-cocina-1
```

**Resultado obtenido:**

![Prueba 4](/docs/imagenes/04-reinicio-automatico-cocina.png)

**Explicación:**

Primero probamos con `docker kill` y Cocina **no** volvió: `docker compose ps cocina` sale vacío. Fue un resultado inesperado. Docker cuenta `docker kill` como una parada manual, y `restart: unless-stopped` no reinicia lo que se detuvo a mano.

Para simular una caída real hicimos que el proceso principal terminara solo (SIGINT). Así Docker sí lo levantó de nuevo: `running reinicios=1`.

## Conclusión

Las pruebas permiten observar el comportamiento de los diferentes componentes ante fallos. La API puede continuar atendiendo solicitudes mediante su réplica disponible, mientras que las caídas de PostgreSQL y Kafka afectan temporalmente la creación de pedidos. Finalmente, la política de reinicio automático permite recuperar servicios como Cocina cuando su proceso termina inesperadamente.