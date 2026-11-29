# CampusBite — Práctica 03: Dockerización

CampusBite es un sistema de pedidos de comida para un campus universitario. Esta práctica lo lleva a contenedores: cada servicio corre en su propia imagen y todo el sistema se describe en un solo `docker-compose.yml`.

Usa cuatro mecanismos de comunicación:

| Mecanismo | Dónde se usa |
|---|---|
| **REST** | API de Pedidos, Caja (pagos) y Estadísticas |
| **Kafka** | Eventos entre la API, Cocina, Facturación, Caja, Estadísticas y Notificaciones |
| **gRPC** | Facturación consulta a Caja |
| **WebSocket** | Notificaciones de estado del pedido al cliente |

## Requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado y abierto (incluye Docker Compose).
- Git.
- Si usas Windows, ejecuta los comandos en **Git Bash**.
- Clona el repositorio en una ruta **sin tildes ni eñes** en el nombre de las carpetas, porque pueden hacer fallar `docker compose up --build`.

## Arranque

Un solo comando, desde un clon limpio y sin crear ningún archivo:

```bash
git clone https://github.com/DavidLarriva/P03-Dockerizacion.git
cd P03-Dockerizacion
docker compose up -d --build
```

La primera vez tarda más porque descarga las imágenes base. Cuando termine, comprueba el estado:

```bash
docker compose ps
```

Todos los servicios deben estar `healthy` o `Up`. Los contenedores `clave-bd` y `kafka-init` son de un solo uso y deben aparecer como `Exited (0)`; es lo correcto.

Después abre `http://localhost:8080/menu`: debe mostrar el menú en JSON.

## Uso

| Qué | URL |
|---|---|
| Menú | `http://localhost:8080/menu` |
| Página del cliente | `http://localhost:8080/?api=http://localhost:8080&ws=ws://localhost:8080/ws` |
| Estadísticas | `http://localhost:8080/estadisticas` |

Ejemplo: crear un pedido y consultarlo.

```bash
curl -s -X POST localhost:8080/pedidos \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: ejemplo-1' \
  -d '{"idEstudiante":"E1","items":[{"idProducto":"SAN-01","cantidad":1}]}'
```

Repetir el mismo comando con la misma `Idempotency-Key` no crea un segundo pedido: devuelve el mismo.

### Rutas del proxy

El proxy (Nginx) es la **única entrada** al sistema. Reparte las peticiones por ruta:

| Ruta | Va a |
|---|---|
| `/menu`, `/pedidos` | API de Pedidos (varias réplicas) |
| `/caja/` | Caja (registro del pago) |
| `/estadisticas` | Estadísticas |
| `/ws` | Notificaciones (WebSocket) |
| `/` | Página del cliente |

## Configuración

Todo se configura con variables de entorno. **No hace falta ningún archivo para arrancar:** si no existe `.env`, se usan los valores por defecto.

| Variable | Por defecto | Qué controla |
|---|---|---|
| `PROXY_PUERTO` | `8080` | Puerto del host donde se publica el proxy |
| `API_REPLICAS` | `2` | Número de réplicas de la API REST |

Para cambiar algo, copia `.env.example` a `.env` (Git lo ignora) y edítalo:

```bash
cp .env.example .env
docker compose up -d
```

Ejemplos:

```bash
# Cambiar el puerto a 9000
echo "PROXY_PUERTO=9000" > .env
docker compose up -d

# Subir la API a 3 réplicas (el proxy no se reinicia)
echo "API_REPLICAS=3" >> .env
docker compose up -d
docker compose ps api
```

### Credenciales

La contraseña de la base de datos **no está en el repositorio**. Un contenedor de un solo uso (`clave-bd`) la genera al azar la primera vez y la guarda en el volumen `secreto`; PostgreSQL y la API la leen desde ahí. No hay que crear ni copiar nada.

## Operación

```bash
docker compose ps                 # estado de todos los servicios
docker compose logs -f api        # ver los logs de la API (Ctrl+C para salir)
docker compose down               # apagar; CONSERVA los datos
docker compose up -d              # volver a levantar; los pedidos siguen ahí
docker compose down -v            # apagar y BORRAR datos y contraseña
docker compose up -d --scale api=3   # escalar la API a 3 réplicas
```

> **Atención:** `down -v` elimina los volúmenes `datos_pg` y `secreto`. Los pedidos se pierden y, en el siguiente arranque, se crea una contraseña nueva con la base de datos vacía. Úsalo solo para empezar de cero.

## Arquitectura resumida

- **Un solo puerto publicado:** el proxy. La base de datos, Kafka y los servicios internos no son accesibles desde fuera.
- **Dos redes:** `frontal` (proxy y servicios con ruta pública) e `interna` (`internal: true`, sin salida a internet).
- **Estado:** los pedidos viven en PostgreSQL, en un contenedor propio con el volumen `datos_pg`, y sobreviven a `down` y `up`.
- **Arranque ordenado:** `depends_on` con condiciones de salud; ningún servicio atiende hasta que sus dependencias están listas.
- **Recuperación:** `restart: unless-stopped` en los servicios que corren siempre.
- **Dockerfiles:** imagen base con versión fija (`python:3.14.5-slim`), proceso sin usuario root, dependencias antes que el código para aprovechar la caché de capas, y `.dockerignore`.

### Escalado

Solo la **API de Pedidos** se escala. Caja, Estadísticas y Notificaciones guardan estado en memoria y no funcionarían correctamente con varias réplicas. El detalle está en el [ADR-003](docs/adr/ADR-003-escalabilidad-por-mecanismo.md).

## Problemas frecuentes

| Problema | Solución |
|---|---|
| El puerto 8080 está ocupado | Crea un `.env` con `PROXY_PUERTO=8090` y ejecuta `docker compose up -d` |
| `docker compose up --build` falla con "non-printable ASCII characters" | Hay una tilde o una eñe en la ruta de la carpeta; muévela a una ruta sin ellas |
| `curl` no funciona en Windows | Usa Git Bash en lugar de PowerShell |
| Un contenedor aparece `Exited` | Revisa `docker compose logs <servicio>`. Solo `clave-bd` y `kafka-init` deben terminar con `Exited (0)` |

## Documentación

Todo el respaldo del trabajo está en la carpeta [`docs/`](docs/):

- **Diagrama de despliegue:** [`docs/diagrama-despliegue.png`](docs/diagrama-despliegue.png)
- **Decisiones de arquitectura (ADR):**
  - [ADR-001: Dónde vive el estado y qué base de datos usamos](docs/adr/ADR-001-estado-y-base-de-datos.md)
  - [ADR-002: Qué servicios se exponen y cómo organizamos las redes](docs/adr/ADR-002-exposicion-y-redes.md)
  - [ADR-003: Qué servicios se pueden escalar y cuáles no](docs/adr/ADR-003-escalabilidad-por-mecanismo.md)
- **Evidencias del comportamiento:**
  - [01 — API escalada con pedidos en memoria](docs/evidencias/01-api-escalada-en-memoria.md)
  - [02 — Persistencia tras bajar y levantar](docs/evidencias/02-persistencia.md)
  - [03 — Un servicio interno no responde desde fuera](docs/evidencias/03-servicio-interno-inaccesible.md)
  - [04 — Qué pasa al detener un contenedor](docs/evidencias/04-contenedor-detenido.md)
- **Bitácora de uso de IA:** [`docs/bitacora-ia.md`](docs/bitacora-ia.md)

## Estructura del repositorio

```
P03-Dockerizacion/
├── docker-compose.yml      sistema completo
├── .env.example            variables configurables
├── requirements.txt
├── proxy/nginx.conf        reglas del proxy
├── bd/init.sql             tablas de PostgreSQL (primera vez)
├── contracts/              contrato gRPC y esquema del pedido
├── backend/                api_rest, caja, cocina, facturacion,
│                           estadisticas, websockets, kafka, grpc
└── docs/                   diagrama, ADR, evidencias, imágenes y bitácora de IA
```

## Equipo

Práctica 03 realizada en pareja por David Larriva y Carolina Fortmann.
