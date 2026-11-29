# Bitácora de uso de IA — Práctica 03

La IA se usó como asistente, no como autora. Las decisiones de despliegue y los ADR son del equipo. Cada integrante registra sus propias consultas: qué preguntó, qué respondió la herramienta, qué hizo con la respuesta y en qué casos la IA se equivocó o no aplicaba a nuestro sistema.

---

## Integrante: David Larriva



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

