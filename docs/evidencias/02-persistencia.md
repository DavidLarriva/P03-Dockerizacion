# Evidencia 2 — Persistencia de los pedidos

## Objetivo

Comprobar que los pedidos almacenados en PostgreSQL se conservan después de detener y eliminar los contenedores del sistema, y volver a levantarlos.

## Procedimiento

1. Se creó un pedido mediante la API REST.
2. Se consultó el pedido para verificar que estuviera almacenado.
3. Se ejecutó `docker compose down` para detener y eliminar los contenedores.
4. Se comprobó que los contenedores de CampusBite ya no estuvieran presentes.
5. Se verificó que los volúmenes de Docker continuaran existiendo.
6. Se levantó nuevamente el sistema y se consultó el pedido utilizando su identificador original.

## Comandos ejecutados

```bash
docker compose down

docker ps -a | grep campusbite

docker volume ls | grep campusbite

docker compose up -d
```

## Resultados obtenidos

**Pedido antes de detener el sistema:**


![Pedido](/docs/imagenes/02-pedido-persistente.png)

**Sistema levantado de nuevo y el mismo pedido consultado:**

![Contenedores](/docs/imagenes/02-volumenes-conservados.png)


## Explicación

La prueba permitió verificar que los datos no dependen del ciclo de vida de los contenedores. PostgreSQL almacena los pedidos en el volumen persistente `datos_pg`, que no se elimina al ejecutar `docker compose down`. Por esta razón, después de levantar nuevamente los servicios, el pedido continúa disponible con su identificador original.