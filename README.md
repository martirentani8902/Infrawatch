# InfraWatch

InfraWatch es una aplicación backend de inventario y monitoreo de infraestructura orientada a la administración de servidores Linux.

Su objetivo es centralizar la información de los servidores, recolectar métricas de forma remota mediante SSH, tanto bajo demanda como periódicamente, y almacenar su historial en PostgreSQL para facilitar futuras consultas y tareas de diagnóstico.

El proyecto se desarrolla también como un laboratorio práctico de ingeniería de software, arquitectura backend, administración de sistemas y automatización de infraestructura.

> **Estado del proyecto:** backend en desarrollo con inventario, monitoreo bajo demanda y recolección automática concurrente. La persistencia y las consultas de últimas mediciones e historial están implementadas. El scheduler está integrado con el ciclo de vida de FastAPI y utiliza un pool de conexiones PostgreSQL compartido. Quedan pendientes el endurecimiento del manejo de fallos, las pruebas de integración completas y la interfaz web. No está preparado para producción.

## Funcionalidades

### Inventario

- Registro de servidores mediante UUID.
- Administración de hostname, dirección IP, rol y estado.
- Configuración de acceso SSH por servidor.
- Operaciones de creación, consulta, actualización y eliminación.
- Filtrado por rol y estado, y ordenamiento de resultados.
- Operaciones masivas: creación y actualización con una transacción por servidor; eliminación de UUIDs dentro de una transacción compartida. No todas las operaciones masivas son atómicas.

### Monitoreo

- Conexión remota a servidores Linux mediante SSH, sin instalar un agente propio.
- Recolección e interpretación de métricas del kernel.
- Cálculo de utilización de CPU a partir de dos muestras de contadores acumulativos.
- Asociación de cada medición con el servidor correspondiente y un timestamp en UTC.
- Recolección bajo demanda de una métrica específica o de todas las métricas de un servidor.
- Recolección automática de los servidores con SSH habilitado, con hasta cinco tareas concurrentes.
- Actualización del conjunto de servidores monitoreados en cada ciclo, a partir del inventario.
- Persistencia y consulta de la última medición de cada tipo.
- Consulta de mediciones históricas por intervalo temporal.
- Manejo de SSH deshabilitado, timeout, fallo de autenticación y resultados parciales de recolección.

| Métrica | Fuente | Datos |
| --- | --- | --- |
| Memoria | `/proc/meminfo` | Memoria total y disponible, swap total y libre |
| Carga del sistema | `/proc/loadavg` | Promedios de carga de 1, 5 y 15 minutos |
| CPU | `/proc/stat` | Utilización, user, system, idle, iowait, IRQ, softIRQ y steal |

### Ejecución y recursos compartidos

- Scheduler en un hilo independiente, integrado con el `lifespan` de FastAPI.
- Ejecución concurrente mediante `ThreadPoolExecutor`, con tareas y resultados representados por dataclasses.
- Pool de conexiones PostgreSQL compartido por los servicios de inventario, monitoreo y la API.
- Inyección de servicios mediante dependencias de FastAPI y `app.state`.
- Señal de detención mediante `threading.Event` y espera del hilo del scheduler mediante `join()`.
- Logging centralizado con el módulo estándar `logging`.

## Tecnologías

| Tecnología | Uso |
| --- | --- |
| Python | Lenguaje principal |
| FastAPI | API REST |
| Pydantic | Validación y serialización de datos de la API |
| PostgreSQL | Persistencia del inventario y las métricas |
| Psycopg 3 | Acceso a PostgreSQL |
| psycopg_pool | Pool de conexiones PostgreSQL |
| threading y concurrent.futures | Planificación y ejecución concurrente de tareas |
| logging | Registro de eventos y diagnóstico |
| python-dotenv | Carga de variables de entorno |
| Paramiko | Comunicación SSH |
| Uvicorn | Servidor ASGI |
| pytest | Pruebas automatizadas |

## Arquitectura

InfraWatch utiliza una arquitectura por capas organizada como un monolito modular. Los módulos de inventario y monitoreo mantienen responsabilidades diferenciadas y comparten la infraestructura de acceso a la base de datos.

```mermaid
flowchart TD
    LIFE["FastAPI lifespan"] --> API["FastAPI / routers"]
    LIFE --> SCH["Scheduler (hilo independiente)"]
    LIFE --> DB["Database / ConnectionPool"]
    SCH --> INV["ServerService"]
    SCH --> EX["Executor (5 workers)"]
    EX --> MON["MonitoringService"]
    API --> INV
    API --> MON
    MON --> INV
    INV --> SR["ServerRepository"]
    MON --> MR["MetricsRepository"]
    MON --> SSH["SSHTransport"]
    SSH <--> LINUX["Servidores Linux"]
    MON --> COL["Collectors"]
    COL --> MET["Métricas del dominio"]
    SR --> PGSR["ServerPostgresRepository"]
    MR --> PGMR["MetricsPostgresRepository"]
    PGSR --> DB
    PGMR --> DB
    DB --> PG[("PostgreSQL")]
```

- **API:** expone los casos de uso y adapta los datos HTTP al dominio.
- **Servicios:** coordinan las operaciones de inventario, recolección y consulta.
- **Dominio:** define las entidades, métricas, contratos de persistencia y reglas de negocio.
- **Infraestructura:** implementa el acceso a PostgreSQL y la comunicación por SSH.
- **Collectors:** interpretan la información de Linux y la convierten en datos del dominio.
- **Scheduler:** consulta el inventario y coordina los ciclos de recolección periódica.
- **Executor:** distribuye las tareas entre hilos de trabajo y entrega sus resultados a medida que finalizan.
- **Database:** administra el pool y encapsula las operaciones comunes de acceso a PostgreSQL.

### Recolección automática y concurrencia

Al iniciar la aplicación, el `lifespan` abre el pool de conexiones, construye los repositorios y servicios, guarda los servicios en `app.state` e inicia el hilo del scheduler. Los routers recuperan estas mismas instancias mediante `Depends` y `Request`.

En cada ciclo, el scheduler:

1. Consulta el inventario de servidores.
2. Selecciona los servidores que tienen SSH habilitado.
3. Crea una tarea por servidor, que llama a `MonitoringService.collect_all`.
4. Ejecuta las tareas con un máximo de cinco workers y consume sus resultados a medida que terminan.
5. Espera 60 segundos mediante `Event.wait(60)` antes de comenzar otro ciclo.

La primera recolección se inicia sin esperar esos 60 segundos. El intervalo es una espera **después de terminar cada ciclo**, no una frecuencia fija independiente de su duración. Los cinco workers ejecutan tareas de distintos servidores; las métricas de cada servidor se recolectan secuencialmente mediante una conexión SSH.

```mermaid
flowchart TD
    OPEN["Lifespan: abrir pool e iniciar scheduler"] --> CYCLE["Consultar inventario"]
    CYCLE --> TASKS["Crear una tarea por servidor con SSH habilitado"]
    TASKS --> EXEC["Ejecutar tareas (hasta 5 workers)"]
    EXEC --> WAIT["Esperar 60 segundos o señal de detención"]
    WAIT --> CHECK{"¿Evento activado?"}
    CHECK -->|No| CYCLE
    CHECK -->|Sí| END["Finalizar hilo del scheduler"]
    STOP["Lifespan: Event.set() y join()"] -.-> WAIT
    END --> POOL["Cerrar executor y pool PostgreSQL"]
```

Durante el apagado normal, la señal permite interrumpir la espera y dejar terminar el ciclo en curso antes de cerrar el executor y el pool de PostgreSQL. La señal no cancela las tareas ya enviadas. El scheduler comprueba `Thread.is_alive()` antes de invocar `join()`, evitando esperar un hilo que nunca fue iniciado o que ya finalizó.

Si ocurre una excepción durante la inicialización o dentro del contexto del `lifespan`, se registra y se propaga. El bloque `finally` intenta detener el scheduler si fue creado y cerrar el pool si existe.

> El scheduler y el pool se crean por proceso de Uvicorn. Ejecutar la aplicación con un solo worker evita que varios procesos realicen la misma recolección automática. La coordinación entre procesos y entre una recolección manual y una automática del mismo servidor aún no está implementada.

### Logging

La configuración se encuentra en `app/core/logging_config.py`. El nivel global es `INFO`; Paramiko y Psycopg se limitan a `WARNING`. Se registran eventos del ciclo de vida, del pool y de los ciclos de recolección. El executor y las consultas SQL tienen mensajes adicionales en nivel `DEBUG`.

El executor entrega un `TaskResult` con el resultado o la excepción de cada tarea. Actualmente el scheduler los consume sin evaluarlos: aún falta registrar o gestionar los fallos por servidor y los resultados parciales de cada ciclo.

### Persistencia

Las tablas `memory_metrics`, `load_metrics` y `cpu_metrics` se relacionan con `servers` mediante claves foráneas. Cada medición contiene el identificador del servidor y su instante de recolección. Los índices compuestos por servidor y timestamp están orientados a optimizar las consultas temporales.

`Database` utiliza `psycopg_pool.ConnectionPool` con un mínimo de 2 y un máximo de 5 conexiones. Los repositorios obtienen conexiones del pool mediante gestores de contexto; las operaciones concurrentes no necesitan compartir una única conexión. Las conexiones se devuelven al pool al finalizar su contexto, con commit en caso de éxito o rollback ante una excepción.

## Estructura del proyecto

```text
InfraWatch/
├── app/
│   ├── common/                 # Utilidades compartidas
│   ├── core/
│   │   ├── config.py           # Configuración desde variables de entorno
│   │   ├── database.py         # Pool y operaciones PostgreSQL
│   │   └── logging_config.py   # Configuración de logging
│   ├── inventory/
│   │   ├── api/                # Routers, esquemas y dependencias
│   │   ├── domain/             # Server, SSHConfig y contrato del repositorio
│   │   ├── infrastructure/    # Repositorio PostgreSQL
│   │   ├── exceptions.py
│   │   └── service.py
│   ├── monitoring/
│   │   ├── api/                # Routers, esquemas y dependencias
│   │   ├── domain/
│   │   │   ├── collectors/     # CPU, memoria y carga
│   │   │   ├── metrics.py
│   │   │   └── repository.py
│   │   ├── infrastructure/    # Transporte SSH y repositorio PostgreSQL
│   │   ├── exceptions.py
│   │   ├── executor.py         # Task, TaskResult y pool de hilos
│   │   ├── scheduler.py        # Ciclos periódicos y detención
│   │   └── service.py
│   └── main.py                 # Lifespan y registro de routers
├── scripts/
│   └── init_db.py
├── tests/
│   ├── core/
│   ├── inventory/
│   └── monitoring/
├── .gitignore
└── requirements.txt
```

## Instalación y configuración

### Requisitos

- Python 3.12 o superior (por la sintaxis de genéricos utilizada en el dominio).
- Una instancia de PostgreSQL accesible, con una base de datos y un usuario preparados para la aplicación.
- Servidores Linux con acceso SSH mediante clave pública para el monitoreo.

Las instrucciones siguientes están orientadas a un entorno de desarrollo y laboratorio.

### 1. Preparar el entorno virtual

Desde la raíz del proyecto, en Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

En Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Las dependencias, incluido `psycopg-pool`, se instalan desde `requirements.txt`.

### 2. Configurar las variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=infrawatch
DB_USER=infrawatch
DB_PASSWORD=replace_me

SSH_PRIVATE_KEY_PATH=C:/Users/usuario/.ssh/id_ed25519
SSH_KNOWN_HOSTS_PATH=C:/Users/usuario/.ssh/known_hosts
```

Adaptar los valores a la instalación local. Las rutas de ejemplo corresponden a Windows; en Linux deben reemplazarse por rutas válidas del usuario que ejecuta InfraWatch.

El archivo de hosts conocidos debe contener las claves públicas verificadas de los servidores monitoreados. No se deben incluir credenciales ni claves privadas en el repositorio de Git.

### 3. Inicializar la base de datos

Ejecutar desde la raíz del proyecto sobre una base de datos vacía:

```bash
python -m scripts.init_db
```

El script abre el pool de conexiones, crea las tablas e índices dentro de una transacción y cierra el pool al completar la inicialización. Queda pendiente garantizar el cierre del pool también cuando falle la inicialización.

El script está destinado a crear las tablas e índices sobre una base de datos vacía. No constituye un sistema de migraciones y no debe ejecutarse repetidamente sobre un esquema existente.

### 4. Iniciar la aplicación

```bash
python -m uvicorn app.main:app --workers 1
```

- API: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

La recolección automática se inicia al arrancar la API; solo se incluyen los servidores registrados con SSH habilitado. Para desarrollo, `--reload` puede utilizarse en lugar de `--workers 1`, teniendo en cuenta que los cambios de código reinician la aplicación y el scheduler.

El servidor de desarrollo no debe exponerse a redes no confiables mientras no se implemente autenticación y autorización.

## API REST

### Inventario

| Método | Endpoint | Descripción |
| --- | --- | --- |
| GET | `/api/v1/inventory/servers` | Listar servidores |
| GET | `/api/v1/inventory/servers/{server_id}` | Obtener un servidor por UUID |
| POST | `/api/v1/inventory/servers` | Registrar servidores |
| PUT | `/api/v1/inventory/servers` | Actualizar servidores completamente |
| PATCH | `/api/v1/inventory/servers` | Actualizar atributos específicos |
| DELETE | `/api/v1/inventory/servers` | Eliminar servidores |

Las operaciones de escritura admiten solicitudes masivas. La consulta de inventario admite los parámetros opcionales `role`, `status` y `order_by`.

### Monitoreo

| Método | Endpoint | Descripción |
| --- | --- | --- |
| POST | `/api/v1/monitoring/servers/{server_id}/collect/all` | Recolectar y almacenar todas las métricas |
| POST | `/api/v1/monitoring/servers/{server_id}/collect/{metric_type}` | Recolectar y almacenar una métrica específica |
| GET | `/api/v1/monitoring/servers/{server_id}/metrics/{metric_type}` | Consultar la última medición almacenada |
| GET | `/api/v1/monitoring/servers/{server_id}/metrics/{metric_type}/history` | Consultar el historial de mediciones |

`server_id` debe ser el UUID de un servidor registrado. Los valores admitidos para `metric_type` son `memory`, `load` y `cpu`. El servidor debe tener SSH habilitado en el inventario para que la recolección pueda ejecutarse.

Las consultas GET recuperan información de PostgreSQL sin realizar una nueva conexión SSH.

#### Consulta histórica

Los parámetros de consulta `start` y `end` son obligatorios. Se expresan como fechas ISO 8601 con zona horaria. Ambos extremos del intervalo están incluidos y las mediciones se devuelven ordenadas cronológicamente.

Ejemplo de consulta de CPU (reemplazar `SERVER_UUID` por el UUID correspondiente):

```http
GET /api/v1/monitoring/servers/SERVER_UUID/metrics/cpu/history?start=2026-12-27T12:00:00Z&end=2026-12-27T13:00:00Z
```

Un intervalo válido sin mediciones devuelve una lista vacía. Un rango con `start > end` o una fecha sin zona horaria devuelve HTTP 422.

#### Manejo de errores de monitoreo

| Código HTTP | Caso |
| --- | --- |
| 200 | Recolección bajo demanda o consulta completada; la recolección de todas las métricas informa sus fallos individuales en el cuerpo de la respuesta |
| 404 | Ausencia de última medición; servidor no encontrado durante la recolección (comportamiento previsto, pendiente de unificar excepciones) |
| 409 | SSH deshabilitado en el inventario |
| 422 | UUID, tipo de métrica o intervalo temporal inválido |
| 502 | Fallo de autenticación SSH |
| 504 | Timeout SSH |

## Pruebas

El proyecto incluye pruebas unitarias del dominio y servicio de inventario.

```bash
python -m pytest tests/inventory/
```

Existe también un script de prueba manual en `tests/monitoring/test_scheduler.py`. Requiere configuración real de PostgreSQL y SSH, y aún debe adaptarse a la nueva interfaz `start()` / `shutdown()` del scheduler. No constituye una suite automatizada de monitoreo. La cobertura de persistencia, concurrencia, ciclo de vida y pruebas de integración está pendiente.

## Limitaciones conocidas (revisión estática)

- **Concurrencia de inventario:** PUT y PATCH leen el servidor en una transacción y escriben todas sus columnas en otra. Dos solicitudes concurrentes sobre el mismo servidor pueden perder cambios incluso cuando modifican campos diferentes. Se recomienda persistir únicamente los campos solicitados o implementar control transaccional de concurrencia.
- **Resultados masivos:** el repositorio de actualización puede incluir un registro desaparecido tanto en `updated` como en `not_found`; además, almacena objetos Server en una lista declarada como UUIDs y clases de excepciones de unicidad en lugar de instancias. El router PUT/PATCH puede informar éxito parcial aun cuando todas las actualizaciones tuvieron éxito, debido a dos condiciones independientes.
- **Eliminación:** el router consulta `result.failed`, atributo inexistente en BulkDeletionResult, cuando no se eliminan todos los UUIDs solicitados. Las claves foráneas de métricas impiden eliminar servidores con historial asociado; falta definir una política de conservación o eliminación.
- **Excepciones:** existen definiciones de ServerNotFound en módulos distintos; el repositorio lanza la de infraestructura y los routers capturan la de inventario. Debe unificarse el contrato para garantizar las respuestas 404 previstas.
- **Scheduler:** descarta TaskResult y una excepción al consultar el inventario puede terminar su hilo. No hay coordinación de recolecciones manuales y automáticas.
- **Tipado:** Database.connect() devuelve un gestor de contexto de conexión, no una Connection directamente.
- **Validación:** estos hallazgos provienen de inspección del código, no de pruebas de ejecución ni de carga.

## Roadmap

- [x] Implementar el inventario y sus operaciones CRUD.
- [x] Implementar la API REST de monitoreo bajo demanda y persistencia de métricas.
- [x] Implementar consultas de última medición e historial.
- [x] Implementar recolección periódica y concurrente.
- [x] Incorporar un pool de conexiones PostgreSQL.
- [x] Integrar el scheduler y los recursos compartidos con el ciclo de vida de FastAPI.
- [x] Incorporar logging básico.
- [x] Actualizar las dependencias y la inicialización de la base de datos para el nuevo pool.
- [x] Propagar las excepciones del lifespan y proteger el `join()` del scheduler.
- [ ] Corregir actualizaciones perdidas y definir límites transaccionales para PUT/PATCH.
- [ ] Corregir resultados masivos, unificar excepciones y definir eliminación de servidores con métricas.
- [ ] Corregir la anotación de Database.connect().
- [ ] Registrar los resultados y fallos individuales del scheduler, y gestionar fallos del ciclo de recolección.
- [ ] Garantizar el cierre del pool ante fallos en el script de inicialización.
- [ ] Adaptar el script de prueba manual del scheduler a `start()` y `shutdown()`.
- [ ] Ampliar las pruebas unitarias y de integración.
- [ ] Incorporar límites o paginación para consultas históricas.
- [ ] Incorporar políticas de retención de métricas.
- [ ] Incorporar autenticación y autorización.
- [ ] Gestionar migraciones de base de datos.
- [ ] Desarrollar una interfaz web para visualizar el inventario y las métricas.

## Objetivo del proyecto

Construir progresivamente una plataforma de gestión y monitoreo de infraestructura, priorizando la comprensión y aplicación de fundamentos de ingeniería de software: diseño de dominio, separación de responsabilidades, APIs, persistencia, transacciones, comunicaciones remotas y confiabilidad.
