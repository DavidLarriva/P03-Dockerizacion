# Bitácora de uso de IA — Práctica 03

---

## Integrante: David Larriva

Herramienta: **Claude Code** (Anthropic). Fechas: 26 al 28/11/2026.

Claude me ayudó a construir la parte técnica: los Dockerfiles, el `docker-compose.yml`, el proxy y la base de datos. Partimos de los ejemplos de las diapositivas de clase (Dockerfile de Python, PostgreSQL con volúmenes y Docker Compose). Las decisiones las tomé yo, y revisé el código antes de cada commit.

### Consulta 1 — Plan de trabajo

- **Qué pregunté:** le pasé la consigna y las diapositivas y le pedí un plan por partes según la rúbrica.
- **Qué respondió:** un plan por fases (repo base, Dockerfiles, Compose con proxy y réplicas, PostgreSQL) y un reparto con Caro.
- **Qué hice con la respuesta:** aprobé el plan, pero pedí que fuera lo más simple posible. Decidí copiar solo el código de la P02, sin la documentación vieja, y enlazar los escenarios de calidad en vez de copiarlos.
- **¿Error o no aplicaba?:** ninguno.

### Consulta 2 — Dockerfiles

- **Qué pregunté:** un Dockerfile por servicio, siguiendo el ejemplo de Python de las diapositivas.
- **Qué respondió:** seis Dockerfiles con versión fija (`python:3.14.5-slim`), usuario sin root, primero las dependencias y después el código, y un `.dockerignore`. También propuso pasar a variables de entorno la dirección y el puerto de gRPC, que estaban escritos como `localhost`.
- **Qué hice con la respuesta:** revisé cada línea y construí las imágenes. Quité del `requirements.txt` lo que solo servía para pruebas.
- **¿Error o no aplicaba?:** ninguno.

### Consulta 3 — Compose, proxy, réplicas y redes

- **Qué pregunté:** levantar todo con un solo comando, con la API en 2 réplicas detrás de un proxy como única entrada.
- **Qué respondió:** el Compose con Nginx como único puerto publicado, 2 réplicas de la API, dos redes (una interna sin salida), healthchecks y `depends_on` con condición.
- **Qué hice con la respuesta:** probé el flujo completo por el proxy, el escalado en vivo y que los puertos internos no respondan desde fuera.
- **¿Error o no aplicaba?:**
  - Para simular la caída de un contenedor, la IA usó `docker kill`, pero Docker lo toma como parada manual y no lo reinicia. Lo probamos de nuevo haciendo que el proceso termine solo, y ahí sí se recuperó.
  - La diapositiva de Compose da a entender que `depends_on` espera a que la base de datos esté lista. No es así: sin `condition: service_healthy` solo espera a que el contenedor arranque.
  - La tilde del nombre de la carpeta (`Dockerización-P03`) rompía la construcción de las imágenes. Renombré la carpeta.

### Consulta 4 — Base de datos y contraseña

- **Qué pregunté:** guardar los pedidos en PostgreSQL. También le planteé que la consigna pide "sin pasos manuales" y "sin credenciales en el repo" a la vez.
- **Qué respondió:** dos opciones para la contraseña: copiar un `.env` a mano, o generarla sola la primera vez en un volumen. Además, pasó los pedidos y las claves de idempotencia de la memoria a tablas, con la misma lógica que ya tenía la API.
- **Qué hice con la respuesta:** elegí que la contraseña se genere sola. Probé la persistencia tras bajar y levantar el sistema, y que la misma clave no cree dos pedidos aunque caiga en réplicas distintas.
- **¿Error o no aplicaba?:** la primera versión respondía 500 cuando la base de datos estaba caída. Decidí que responda 503, igual que cuando cae Kafka.

### Consulta 5 — Clon limpio y guía para Caro

- **Qué pregunté:** probar el repo como lo haría el profesor y preparar una guía con lo que le tocaba a Caro.
- **Qué respondió:** clonó desde GitHub sin caché ni `.env`, levantó todo y repitió las pruebas. Después armó la guía con los comandos de las evidencias.
- **Qué hice con la respuesta:** le pasé la guía a Caro y acordamos repetir el clon limpio en su computadora antes de la defensa.
- **¿Error o no aplicaba?:** ninguno.

---

## Integrante: Carolina Fortmann

Herramienta: **Claude** (Anthropic), en la interfaz web claude.ai. Fecha de todas las consultas: 29/11/2026.

### Consulta 1 — Plan de trabajo a partir de la consigna y los realizado por mi compañero Larriva

- **Qué pregunté:** le subí la consigna del profesor, una guía que me pasó Larriva y su bitácora, y le pedí que analizara todo y me diera, paso a paso, qué debía hacer, cuándo hacer commit y cómo preparar Docker.
- **Qué respondió:** explicación de que trata esta nueva fase de CampusBite y lo que debía hacer a partir de lo ya realizado en el grupo anterior, más lo nuevo que realizó mi compañero. Mi parte trata de realizar las 4 evidencias, diagrama, 3 ADR, README y bitácora. La IA propuso también un orden de trabajo con un commit por entregable y el ensayo de la defensa.
- **Qué hice con la respuesta:** seguí el orden propuesto, ejecuté yo misma los comandos de las evidencias y pegué la salida de mi máquina. Documenté las evidencias con mis palabras, a la par con los ADRs y realicé el diagrama.
- **¿Error o no aplicaba?:** la IA no fue concisa con algunos comandos para las evidencias, lo cual me tocó realizar mini consultas sobre aquellos comandos.

### Consulta 2 — Diagrama de despliegue

- **Qué pregunté:** que información es la necesaria para el diagrama de despliegue en draw.io.
- **Qué respondió:** generó un archivo de ejemplo .drawio editable.
- **Qué hice con la respuesta:**  abrí el archivo en la página web de draw.io, revisé que coincidiera con el `docker-compose.yml` real, ajusté lo que hacía falta y exporté el PNG.
- **¿Error o no aplicaba?:**
  - La primera versión del PNG tenía el título del contenedor mayor partido en dos líneas y una etiqueta sobre el borde; la propia herramienta lo detectó al revisar la imagen y lo corrigió en una segunda versión.
  - El PNG que entregó la IA **no se exportó desde draw.io**, sino que se generó con un script a partir del mismo modelo de datos. Por eso reexporté el PNG desde draw.io.

### Consulta 3 — Redacción de los tres ADR

- **Qué pregunté:** que me ayude con la redacción los tres ADR con el formato de la práctica anterior.
- **Qué respondió:** tres borradores completos, con contexto, decisión, alternativas, justificación y consecuencias, relacionados con los escenarios de calidad de la P02. Se basó en el contenido de la guía de mi compañero y en su bitácora.
- **Qué hice con la respuesta:** leí cada ADR contra el `docker-compose.yml`, reescribí con mis palabras lo que quería explicar distinto y comprobé los datos dudosos.
- **¿Error o no aplicaba?:**
Ninguno

### Consulta 4 — README 

- **Qué pregunté:** que ayudase con una recolección de todos los comandos necesarios para escribirlos en el README.
- **Qué respondió:** un ejemplo de README con el comando de arranque, la tabla de rutas del proxy, las variables de configuración, la operación y los enlaces a `docs/`.
- **Qué hice con la respuesta:**  comprobé que el comando de arranque y los comandos del README sirvan en mi computadora , corregí lo que no coincidía.
- **¿Error o no aplicaba?:** Ninguno.

