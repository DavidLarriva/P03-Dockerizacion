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

El sistema cuenta con dos réplicas de la API detrás del proxy Nginx. Cuando una réplica deja de estar disponible, Nginx puede reenviar las solicitudes a la otra instancia. Esto permite mantener la atención de las solicitudes durante la caída de una réplica.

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
docker compose up -d cocina

docker exec campusbite-cocina-1 python -c "import os,signal; os.kill(1, signal.SIGINT)"

sleep 5

docker inspect -f '{{.State.Status}} reinicios={{.RestartCount}}' campusbite-cocina-1
```

**Resultado obtenido:**

![Prueba 4](/docs/imagenes/04-reinicio-automatico-cocina.png)

**Explicación:**

La configuración `restart: unless-stopped` permite que Docker vuelva a iniciar el contenedor cuando su proceso termina inesperadamente. La prueba permite verificar el estado del contenedor y el número de reinicios registrados por Docker.

## Conclusión

Las pruebas permiten observar el comportamiento de los diferentes componentes ante fallos. La API puede continuar atendiendo solicitudes mediante su réplica disponible, mientras que las caídas de PostgreSQL y Kafka afectan temporalmente la creación de pedidos. Finalmente, la política de reinicio automático permite recuperar servicios como Cocina cuando su proceso termina inesperadamente.