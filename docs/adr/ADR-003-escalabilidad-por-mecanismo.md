# ADR-003: Qué servicios se pueden escalar tal como están y cuáles no

- **Estado:** Aceptado
- **Fecha:** 2026-11-29
- **Responsable:** Carolina Fortmann
- **Escenarios de calidad relacionados:** 4 (Rendimiento) y 2 (Confiabilidad / idempotencia) — [escenarios de calidad de la P02](https://github.com/DavidLarriva/Mecanismo-comunicacion-P02/blob/main/docs/arquitectura/escenarios-calidad.md)
- **Evidencias:** [01-api-escalada-en-memoria](../evidencias/01-api-escalada-en-memoria.md), [04-contenedor-detenido](../evidencias/04-contenedor-detenido.md)

## Contexto

La consigna pide decidir qué servicios se pueden escalar "considerando el mecanismo de comunicación de cada uno". Escalar un servicio es levantar varias copias iguales. Para que funcione bien va a depender de dos cosas:

1. **Dónde guarda su estado el servicio.** Si lo guarda en memoria, cada copia tiene su propia versión y dejan de coincidir.
2. **Cómo reparte el trabajo su mecanismo de comunicación.** No es lo mismo una petición REST independiente que una conexión gRPC larga, una conexión WebSocket abierta o un consumidor de Kafka que recibe particiones.

Dato de base para el análisis: los mensajes de Kafka usan `idPedido` como clave, así que todos los eventos de un mismo pedido van a la misma partición y, dentro de un grupo de consumidores, a la misma réplica. Los topics tienen 3 particiones.

## Decisión

Solo escalamos la **API de Pedidos** (2 réplicas por defecto, configurables con `API_REPLICAS`). El resto se queda con una réplica, aunque algunos consumidores de Kafka podrían escalar hasta 3.

| Servicio | Mecanismo | ¿Escala tal como está? | Razón |
|---|---|---|---|
| **API de Pedidos** | REST + consumidor Kafka | **Sí** (2 por defecto; probado también con 3) | Ya no guarda estado propio: todo está en PostgreSQL (ADR-001). Cada petición REST es independiente y el proxy la manda a cualquier réplica. Las réplicas comparten el grupo `api` de Kafka y escriben en la misma BD |
| **Cocina** | Consumidor Kafka (`pedido.creado`, grupo `cocina`) | **Sí, hasta 3** | Kafka reparte las 3 particiones entre las réplicas del grupo, y la clave `idPedido` asegura que los eventos de un pedido lleguen a la misma réplica. Con más de 3, las sobrantes quedan ociosas |
| **Facturación** | Consumidor Kafka (`pedido.estado`) + cliente gRPC | **Sí, hasta 3, con cuidado** | Mismo razonamiento de particiones. Sus facturas emitidas están en memoria; funciona porque cada pedido lo atiende una sola réplica, pero en un rebalanceo de Kafka un evento podría repetirse |
| **Caja** | REST + servidor gRPC + consumidor Kafka | **No** | Los pagos están en memoria. `pedido.creado` puede llegar a una réplica y el pago por REST a otra; además, la llamada gRPC de Facturación puede ir a cualquiera. gRPC usa HTTP/2 con una conexión larga: el cliente se queda pegado a una réplica y no reparte por petición. Haría falta guardar los pagos en una BD |
| **Estadísticas** | Consumidor Kafka + REST | **No** | Los totales están en memoria. Con 2 réplicas, Kafka reparte las particiones y cada una cuenta solo una parte; el GET a través del proxy devolvería números distintos según la réplica |
| **Notificaciones** | WebSocket + consumidor Kafka | **No** | Las suscripciones viven en la conexión abierta de una réplica. Con 2, Kafka reparte los eventos y la réplica que tiene la conexión del estudiante puede no recibir los de su pedido. Habría que hacer que cada réplica reciba todos los eventos (un grupo por réplica) |
| **Kafka** | Broker | No (1 broker) | KRaft con un solo nodo y replicación 1. Escalar exige un clúster de 3 o más nodos |
| **PostgreSQL** | Base de datos | No | Una sola instancia. Escalar exige replicación, fuera del alcance de la práctica |
| **Proxy** | Entrada | No | Es el único punto de entrada; escalarlo requiere otro balanceador delante |

**Regla general que aplicamos:**
- Un **REST sin estado propio** escala detrás de un balanceador.
- Un **consumidor Kafka** escala hasta el número de particiones, gracias a los grupos de consumidores, siempre que su estado no dependa de ver todos los eventos.
- **gRPC** (conexión larga) y **WebSocket** (conexión abierta por cliente) no reparten bien la carga, y como aquí el servidor además guarda estado en memoria, no escalan sin cambios.

## Alternativas consideradas

| Alternativa | Por qué se descartó |
|---|---|
| Escalar todos los servicios con `--scale` sin analizar | Daría datos incorrectos en Caja, Estadísticas y Notificaciones, sin un error visible |
| Mover el estado de Caja, Estadísticas y Notificaciones a la BD para poder escalarlos | Es programar funcionalidad nueva; la consigna dice que fuera de los pedidos no hace falta |
| Escalar también Cocina y Facturación a 3 réplicas por defecto | Funcionaría con matices, pero no aporta nada que la consigna pida y añade riesgo de eventos repetidos en Facturación |
| Un balanceador gRPC (por petición, no por conexión) delante de Caja | Complejidad adicional (HTTP/2) sin necesidad, dado que Caja guarda su estado en memoria de todos modos |

## Justificación

- Escalamos la pieza más cargada en hora pico, que es la **API** (Escenario 4). Ya no guarda estado propio, y la BD y los candados de PostgreSQL mantienen la idempotencia entre réplicas (Escenario 2).
- Los servicios que dejamos en una réplica no se escalan porque hacerlo los rompería en silencio. Documentar esa decisión es más importante que escalar sin criterio.

## Consecuencias

**Positivas**
- La API aguanta más carga y tolera la caída de una réplica sin errores (evidencia 4a).
- Cambiar el número de réplicas es un cambio de una variable (`API_REPLICAS`) y no exige reiniciar el proxy.

**Negativas / riesgos**
- Caja, Estadísticas y Notificaciones son **puntos únicos de falla**. `restart: unless-stopped` los recupera si el proceso termina, pero mientras se reinician no hay servicio y su estado en memoria se pierde.
- Si se quisiera más de 3 réplicas de un consumidor Kafka, habría que crear más particiones en los topics.
- Para escalar Caja, Estadísticas o Notificaciones haría falta un cambio de arquitectura: guardar su estado fuera del proceso o cambiar la forma en que consumen eventos. Queda como trabajo futuro.
