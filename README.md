# InfraWatch

InfraWatch es una aplicación backend de inventario y monitoreo de infraestructura orientada a la administración de servidores Linux.

Su objetivo es centralizar la información de los servidores, recolectar métricas de forma remota mediante SSH y almacenar su historial en PostgreSQL para facilitar futuras consultas y tareas de diagnóstico.

El proyecto se desarrolla también como un laboratorio práctico de ingeniería de software, arquitectura backend, administración de sistemas y automatización de infraestructura.

> **Estado del proyecto:** v0.2.0 — backend funcional bajo demanda. El inventario, la recolección remota, la persistencia y las consultas de últimas mediciones e historial están implementados; la recolección y las consultas de métricas fueron verificadas manualmente en el laboratorio. La recolección automática, la interfaz web y las pruebas de integración completas quedan pendientes. No está preparado para producción.

## Funcionalidades

### Inventario

- Registro de servidores mediante UUID.
- Administración de hostname, dirección IP, rol y estado.
- Configuración de acceso SSH por servidor.
- Operaciones de creación, consulta, actualización y eliminación.
- Filtrado por rol y estado, y ordenamiento de resultados.
- Operaciones masivas mediante transacciones de PostgreSQL.

### Monitoreo

- Conexión remota a servidores Linux mediante SSH, sin instalar un agente propio.
- Recolección e interpretación de métricas del kernel.
- Cálculo de utilización de CPU a partir de dos muestras de contadores acumulativos.
- Asociación de cada medición con el servidor correspondiente y un timestamp en UTC.
- Recolección bajo demanda de una métrica específica o de todas las métricas de un servidor.
- Persistencia y consulta de la última medición de cada tipo.
- Consulta de mediciones históricas por intervalo temporal.
- Manejo de SSH deshabilitado, timeout, fallo de autenticación y resultados parciales de recolección.

| Métrica | Fuente | Datos |
| --- | --- | --- |
| Memoria | `/proc/meminfo` | Memoria total y disponible, swap total y libre |
| Carga del sistema | `/proc/loadavg` | Promedios de carga de 1, 5 y 15 minutos |
| CPU | `/proc/stat` | Utilización, user, system, idle, iowait, IRQ, softIRQ y steal |

## Tecnologías

| Tecnología | Uso |
| --- | --- |
| Python | Lenguaje principal |
| FastAPI | API REST |
| Pydantic | Validación y serialización de datos de la API |
| PostgreSQL | Persistencia del inventario y las métricas |
| Psycopg 3 | Acceso a PostgreSQL |
| Paramiko | Comunicación SSH |
| Uvicorn | Servidor ASGI |
| pytest | Pruebas automatizadas |

## Arquitectura

InfraWatch utiliza una arquitectura por capas organizada como un monolito modular. Los módulos de inventario y monitoreo mantienen responsabilidades diferenciadas y comparten la infraestructura de acceso a la base de datos.

```mermaid
flowchart TD
    API["FastAPI"] --> INV["ServerService"]
    API --> MON["MonitoringService"]
    MON --> INV
    INV --> SR["ServerRepository"]
    MON --> MR["MetricsRepository"]
    MON --> SSH["SSHTransport"]
    SSH <--> LINUX["Servidores Linux"]
    MON --> COL["Collectors"]
    COL --> MET["Métricas del dominio"]
    SR --> PGSR["ServerPostgresRepository"]
    MR --> PGMR["MetricsPostgresRepository"]
    PGSR --> DB["Database"]
    PGMR --> DB
    DB --> PG[("PostgreSQL")]
```

- **API:** expone los casos de uso y adapta los datos HTTP al dominio.
- **Servicios:** coordinan las operaciones de inventario, recolección y consulta.
- **Dominio:** define las entidades, métricas, contratos de persistencia y reglas de negocio.
- **Infraestructura:** implementa el acceso a PostgreSQL y la comunicación por SSH.
- **Collectors:** interpretan la información de Linux y la convierten en datos del dominio.

### Persistencia

Las tablas `memory_metrics`, `load_metrics` y `cpu_metrics` se relacionan con `servers` mediante claves foráneas. Cada medición contiene el identificador del servidor y su instante de recolección. Los índices compuestos por servidor y timestamp están orientados a optimizar las consultas temporales.

## Estructura del proyecto

```text
InfraWatch/
├── app/
│   ├── common/                 # Utilidades compartidas
│   ├── core/                   # Configuración y acceso a PostgreSQL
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
│   │   └── service.py
│   └── main.py
├── scripts/
│   └── init_db.py
├── tests/
│   └── inventory/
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

Ejecutar desde la raíz sobre una base de datos vacía:

```bash
python -m scripts.init_db
```

El script está destinado a crear las tablas e índices sobre una base de datos vacía. No constituye un sistema de migraciones y no debe ejecutarse repetidamente sobre un esquema existente.

### 4. Iniciar la aplicación

```bash
python -m uvicorn app.main:app --reload
```

- API: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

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
| 404 | Servidor no encontrado durante la recolección o ausencia de última medición |
| 409 | SSH deshabilitado en el inventario |
| 422 | UUID, tipo de métrica o intervalo temporal inválido |
| 502 | Fallo de autenticación SSH |
| 504 | Timeout SSH |

## Pruebas

El proyecto incluye pruebas unitarias del dominio y servicio de inventario.

```bash
python -m pytest tests/
```

La cobertura de monitoreo, persistencia y pruebas de integración está pendiente.

## Roadmap

- [x] Implementar el inventario y sus operaciones CRUD.
- [x] Implementar la API REST de monitoreo bajo demanda y persistencia de métricas.
- [x] Implementar consultas de última medición e historial.
- [ ] Implementar recolección periódica y concurrente.
- [ ] Ampliar las pruebas unitarias y de integración.
- [ ] Incorporar límites o paginación para consultas históricas.
- [ ] Incorporar políticas de retención de métricas.
- [ ] Incorporar autenticación, autorización y logging.
- [ ] Gestionar migraciones de base de datos.
- [ ] Desarrollar una interfaz web para visualizar el inventario y las métricas.

## Objetivo del proyecto

Construir progresivamente una plataforma de gestión y monitoreo de infraestructura, priorizando la comprensión y aplicación de fundamentos de ingeniería de software: diseño de dominio, separación de responsabilidades, APIs, persistencia, transacciones, comunicaciones remotas y confiabilidad.
