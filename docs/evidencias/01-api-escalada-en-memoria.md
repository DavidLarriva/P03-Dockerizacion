# Evidencia 1 — API escalada con pedidos en memoria

## Objetivo

Comprobar qué sucede cuando se ejecuta la API con dos réplicas y los pedidos se almacenan únicamente en memoria, sin una base de datos compartida.

## Prueba 1: consultar el mismo pedido varias veces

Se creó un pedido y se consultó seis veces a través del proxy.

**Resultado obtenido:**

![Prueba 1](/docs/imagenes/01-api-memoria-resultados.png)


El mismo pedido no estaba disponible en todas las consultas, porque cada réplica mantenía sus propios datos en memoria.

## Prueba 2: repetir una misma clave de idempotencia

Se enviaron seis solicitudes POST utilizando la misma `Idempotency-Key`.

**Resultado obtenido:**

![Prueba 2](/docs/imagenes/01-idempotencia-duplicada.png)

- Primera creación: `201`, ID `dd6b0d48-df96-4986-a36a-4f5cf82d2940`.
- Segunda creación: `201`, ID `e5b10a60-9bf3-428e-abd8-dd5c16412197`.
- Las demás solicitudes devolvieron `200`.

Esto demuestra que dos réplicas podían registrar la misma clave de idempotencia de manera independiente y crear pedidos diferentes.

## Prueba 3: actualización de estados

Después de esperar el procesamiento de Cocina, se consultó el estado del pedido y se revisaron los registros de la API.

**Resultado observado:** 


![Prueba 3](/docs/imagenes/01-eventos-desconocidos.png)

Aparecieron eventos `DESCONOCIDO` en los logs.

## Explicación

Cada réplica de la API mantiene su propia memoria, por lo que no comparte automáticamente los pedidos ni las claves de idempotencia. El proxy distribuye las solicitudes entre ambas instancias y una réplica puede recibir una consulta sobre un pedido que no tiene registrado. Además, los eventos de Kafka pueden llegar a una réplica que no contiene el pedido correspondiente. Estos resultados justifican el uso de PostgreSQL como almacenamiento compartido.
