# ADR-001: Dónde vive el estado del sistema y qué base de datos usamos

- **Estado:** Aceptado
- **Fecha:** 2026-11-29
- **Responsable:** Carolina Fortmann
- **Escenarios de calidad relacionados:** 2 (Confiabilidad / idempotencia) y 1 (Disponibilidad) — [escenarios de calidad de la P02](https://github.com/DavidLarriva/Mecanismo-comunicacion-P02/blob/main/docs/arquitectura/escenarios-calidad.md)
- **Evidencias:** [01-api-escalada-en-memoria](../evidencias/01-api-escalada-en-memoria.md), [02-persistencia](../evidencias/02-persistencia.md), [04-contenedor-detenido](../evidencias/04-contenedor-detenido.md)

## Contexto

En la Práctica anterior realizamos la configuración para que la API de Pedidos guardase los pedidos y las claves de idempotencia en diccionarios en memoria. Eso tiene dos problemas al llevar el sistema a contenedores:

1. **Se pierde al reiniciar.** Si el contenedor se cae o se recrea, los pedidos desaparecen.
2. **No se comparte entre réplicas.** La consigna exige al menos dos réplicas de la API. Cada réplica es un proceso con su propia memoria, así que cada una ve solo sus propios pedidos.

Lo comprobamos en la evidencia 1 (versión con datos en memoria, etiqueta `memoria`): el mismo `GET /pedidos/{id}` respondía `200` o `404` según la réplica que lo atendía, la misma `Idempotency-Key` creaba dos pedidos distintos, y los eventos de estado llegaban a una réplica que no conocía el pedido (`DESCONOCIDO`), por lo que el pedido nunca cambiaba de estado.

Además, la consigna pide que los pedidos estén en una base de datos en su propio contenedor y que sobrevivan a detener, eliminar y volver a levantar el sistema.

## Decisión

- El estado de los pedidos vive en **PostgreSQL 17** (`postgres:17.7-alpine`), en un contenedor propio, con el volumen con nombre **`datos_pg`**.
- Tres tablas, creadas por `bd/init.sql` la primera vez (con el volumen vacío):
  - **pedidos**: id del pedido y el pedido completo como **JSONB**.
  - **claves_idempotencia**: las claves del encabezado `Idempotency-Key`.
  - **eventos_procesados**: para detectar eventos repetidos.
- Los **threading.Lock** de la P02 se reemplazan por mecanismos de la base de datos, porque un candado en memoria solo protege dentro de un proceso:
  - **pg_advisory_xact_lock** por clave de idempotencia.
  - **SELECT ... FOR UPDATE** sobre la fila del pedido al actualizarlo.
  - **INSERT ... ON CONFLICT DO NOTHING** para eventos repetidos.
- La contraseña de la BD no se encuentra en el repositorio: un contenedor de un solo uso la genera al azar la primera vez y la guarda en el volumen **`secreto`**. Postgres la lee con `POSTGRES_PASSWORD_FILE` y la API con `DB_CLAVE_ARCHIVO`.
- Si la BD no está disponible, la API responde **503 `SERVICIO_NO_DISPONIBLE`**, igual que cuando Kafka no responde.

## Alternativas consideradas

| Alternativa | Por qué se descartó |
|---|---|
| Dejar todo en memoria | Falla con réplicas y no sobrevive a reinicios (evidencia 1) |
| SQLite | Es un archivo local de un solo proceso, no un servicio que compartan varios contenedores |
| Redis | Guarda principalmente en memoria; la persistencia requiere configuración adicional y no ofrece las transacciones y candados que necesitamos |
| MongoDB | Serviría para documentos, pero PostgreSQL da transacciones y candados que ya entendemos, y JSONB aporta la flexibilidad de un documento |
| Pedido repartido en columnas | Más cambios de código sin beneficio para esta práctica; el contrato del pedido no cambia |
| Contraseña en un `.env` copiado a mano | Es un paso manual, y la consigna exige arrancar con un solo comando desde un clon limpio |
| Contraseña escrita en el compose | Violaría la regla de no subir credenciales al repositorio |

## Justificación

- Es el **cambio de código mínimo**: la API seguía trabajando con diccionarios, y solo cambia dónde se guardan. La consigna permite programar solo este cambio.
- Al estar el estado fuera de las réplicas, todas ven los mismos pedidos y las mismas claves, así que la idempotencia funciona aunque las dos peticiones lleguen a réplicas distintas (Escenario 2).
- La generación automática de la contraseña resuelve el choque entre dos requisitos: "sin pasos manuales" y "credenciales fuera del repositorio".
- Convertir "BD caída" en 503 mantiene el mismo comportamiento que con Kafka caído (Escenario 1): el cliente sabe que puede reintentar.

## Consecuencias

**Positivas**
- Los pedidos sobreviven a `docker compose down` y `up` (evidencia 2).
- La API puede escalar a varias réplicas con el mismo resultado (evidencia 1 comparada con la versión final).
- La misma `Idempotency-Key` en réplicas distintas produce un solo pedido.

**Negativas / riesgos**
- PostgreSQL es un **punto único de falla**: si cae, la API responde 503 hasta que vuelva (evidencia 4b). Se recupera sola porque cada operación abre una conexión nueva.
- Una conexión nueva por operación es más simple pero algo más lenta que usar un pool.
- `docker compose down -v` borra los datos **y** la contraseña (los dos volúmenes); en el siguiente arranque se crea una contraseña nueva con la BD vacía.
- Solo los pedidos y las claves están en la BD. Caja, Estadísticas, Notificaciones, Facturación y Cocina siguen guardando su estado en memoria; la consigna solo exige persistir los pedidos (ver ADR-003).
- Kafka no tiene volumen: tras `down` se pierden los eventos y los topics, y `kafka-init` los vuelve a crear. Los pedidos no se pierden porque están en PostgreSQL.
- La entrega de un pedido (`PATCH /entregar`) usa un candado en memoria que solo protege dentro de una réplica. Si dos réplicas entregan el mismo pedido a la vez, podrían publicarse dos eventos `ENTREGADO`.
