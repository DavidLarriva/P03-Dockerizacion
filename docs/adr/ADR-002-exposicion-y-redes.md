# ADR-002: Qué servicios se exponen y cómo organizamos las redes

- **Estado:** Aceptado
- **Fecha:** 2026-11-29
- **Responsable:** Carolina Fortmann
- **Escenarios de calidad relacionados:** 5 (Recuperación del cliente por WebSocket) y 3 (Resiliencia de Caja / gRPC) — [escenarios de calidad de la P02](https://github.com/DavidLarriva/Mecanismo-comunicacion-P02/blob/main/docs/arquitectura/escenarios-calidad.md)
- **Evidencias:** [03-servicio-interno-inaccesible](../evidencias/03-servicio-interno-inaccesible.md), [04-contenedor-detenido](../evidencias/04-contenedor-detenido.md)

## Contexto

En la Práctica anterior cada servicio abría su propio puerto en la máquina (8000, 8001, 8002, 8765, 9092, 50051). Era cómodo para desarrollar, pero para operarlo implica recordar muchos puertos y deja expuestos servicios que nadie de afuera debería tocar, como Kafka o la base de datos.

La consigna pide un proxy como único punto de entrada al sistema, y que la base de datos y los servicios internos no sean accesibles desde fuera. También pide que la API REST corra con al menos dos réplicas detrás de ese proxy.

## Decisión

**Un solo puerto publicado.** Nginx (`nginx:1.29.3-alpine`) es el único servicio con `ports:` (`${PROXY_PUERTO:-8080}:80`). Ningún otro contenedor publica puertos.

**El proxy reparte por ruta:**

| Ruta | Destino |
|---|---|
| `/menu`, `/pedidos` | API de Pedidos (varias réplicas) |
| `/caja/` | Caja (REST, para registrar el pago) |
| `/estadisticas` | Estadísticas |
| `/ws` | Notificaciones (WebSocket, con cabeceras `Upgrade` y `proxy_read_timeout` largo) |
| `/` | Página del cliente (`index.html`) |

**Dos redes:**

- **frontal:** proxy, api, caja, estadisticas y notificaciones. Son los servicios a los que el proxy necesita llegar.
- **interna** (con `internal: true`): api, caja, estadisticas, notificaciones, cocina, facturacion, kafka, kafka-init y postgres. El proxy no pertenece a esta red.

Los servicios con ruta pública (api, caja, estadisticas, notificaciones) están en las dos redes: reciben tráfico del proxy por *frontal* y hablan con Kafka y Postgres por *interna*. Cocina, Facturación, Kafka y PostgreSQL están solo en interna.

**gRPC es solo interno:** Caja escucha en el 50051 únicamente dentro de la red `interna`, y Facturación la llama por el nombre `caja:50051`.

**Reparto entre réplicas por DNS:** el proxy usa el resolver de Docker (`resolver 127.0.0.11 valid=5s`) para obtener todas las IP de API y repartir entre ellas. Así se pueden cambiar las réplicas sin reiniciar el proxy.

## Alternativas consideradas

| Alternativa | Por qué se descartó |
|---|---|
| Publicar el puerto de cada servicio, como en la Práctica anterior | Rompe el requisito de "único punto de entrada" y deja Kafka y gRPC a la vista |
| Una sola red para todo | Más simple, pero el proxy podría llegar a PostgreSQL y a Kafka |
| Un API Gateway | Más funciones de las que necesitamos; Nginx cubre el reparto por ruta y el WebSocket |
| `upstream` fijo con las IP de las réplicas en Nginx | Obliga a reiniciar el proxy cada vez que cambia el número de réplicas |
| Exponer Caja gRPC al exterior | gRPC solo lo usa Facturación, que está dentro; no hay razón para exponerlo |

## Justificación

- Con dos redes, el proxy ni siquiera resuelve los nombres `postgres` ni `kafka`: no comparten red, y Docker solo resuelve nombres dentro de una misma red. Es una barrera más fuerte que simplemente no publicar el puerto (evidencia 3: bad address).
- `internal: true` hace que la red interna no tenga salida a internet ni al host, lo que reduce la superficie de ataque.
- Un puerto sin `ports:` en el compose no existe para el host, así que desde afuera solo se puede llegar por el proxy.
- Se expone únicamente lo que un cliente necesita: menú, pedidos, pago, estadísticas y notificaciones.

## Consecuencias

**Positivas**
- Un solo puerto que operar, documentar y cambiar (`PROXY_PUERTO`).
- PostgreSQL, Kafka, Cocina, Facturación y gRPC son inalcanzables desde fuera (evidencia 3).
- La red interna no sale a internet.
- Se puede escalar la API en vivo sin tocar el proxy.
- Si una réplica de la API se detiene, Nginx reintenta la petición en la otra IP de `api` y el cliente no nota el fallo (evidencia 4a).

**Negativas / riesgos**
- El proxy es un **punto único de entrada y de falla**: si cae, nada es accesible. `restart: unless-stopped` lo recupera ante un fallo del proceso.
- El WebSocket pasa por el proxy y requiere cabeceras `Upgrade` y un `proxy_read_timeout` largo para no cortar conexiones inactivas (Escenario 5). Si el proxy cae, el cliente debe reconectar.
- La página del cliente debe apuntar al proxy (`?api=http://localhost:8080&ws=ws://localhost:8080/ws`) en lugar de a los puertos individuales de la P02.
- Caja queda parcialmente expuesta en `/caja/` porque el pago se registra por REST; solo su parte gRPC es interna.
- Las dos redes añaden complejidad al compose: hay que cuidar a qué red pertenece cada servicio.
