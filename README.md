# Finance Tracker API

API REST de finanzas personales construida con **FastAPI**, **SQLAlchemy 2.0** y **PostgreSQL 17**, diseñada con arquitectura estricta en capas, aislamiento multi-usuario y manejo exacto de valores monetarios.

---

## Stack Tecnológico

* **Lenguaje:** Python 3.14+
* **Framework Web:** FastAPI + Uvicorn
* **Base de Datos:** PostgreSQL 17 (ejecutada en Docker)
* **ORM y Migraciones:** SQLAlchemy 2.0 (`psycopg` v3) + Alembic
* **Validación y Configuración:** Pydantic v2 + `pydantic-settings`
* **Seguridad y Autenticación:** JWT (`pyjwt`) + hashing de contraseñas con Argon2 (`pwdlib[argon2]`)
* **Documentación Interactiva:** Scalar (`/scalar`) y OpenAPI
* **Gestor de Dependencias:** `uv`
* **Calidad y Testing:** Ruff + Pytest

---

## Arquitectura del Proyecto

El proyecto sigue una **arquitectura estricta en capas** para separar el transporte HTTP, la lógica de negocio y la persistencia:

```text
backend/
├── alembic/                  # Configuración y scripts de migraciones de base de datos
│   └── versions/             # Historial de migraciones
├── app/
│   ├── api/
│   │   ├── deps.py           # Dependencias compartidas (ej. get_current_user)
│   │   └── v1/               # Endpoints HTTP (serialización/deserialización, sin lógica de negocio)
│   │       ├── router.py     # Enrutador central /api/v1
│   │       ├── auth.py       # Registro, login y perfil autenticado
│   │       └── accounts.py   # CRUD de cuentas financieras
│   ├── core/
│   │   ├── config.py         # Variables de entorno validadas con pydantic-settings
│   │   ├── database.py       # Motor SQLAlchemy, SessionLocal, Base y dependencia get_db
│   │   └── security.py       # Hashing Argon2 y generación/validación de JWT
│   ├── models/               # Entidades ORM declarativas (tablas de PostgreSQL)
│   │   ├── base.py           # Mixin UUIDv4 + timestamps UTC (created_at, updated_at)
│   │   ├── user.py           # Tabla users
│   │   ├── account.py        # Tabla accounts
│   │   ├── category.py       # Tabla categories
│   │   └── transaction.py    # Tabla transactions
│   ├── schemas/              # Esquemas Pydantic v2 (Base, Create, Update, Response)
│   ├── services/             # Lógica de negocio y consultas SQLAlchemy
│   └── main.py               # Instancia de FastAPI, /scalar y /health
├── docker-compose.yml        # Servicio PostgreSQL 17 con volumen persistente
├── pyproject.toml            # Dependencias y metadatos del proyecto (uv)
├── uv.lock                   # Lockfile de dependencias
├── .env.example              # Plantilla de variables de entorno
└── ROADMAP.md                # Estado de avance y plan de desarrollo por fases
```

---

## Decisiones de Diseño Clave

* **Precisión monetaria:** Nunca se usa `float` para dinero. Todos los montos y saldos utilizan `Numeric(12, 2)` en PostgreSQL y `Decimal` en Python/Pydantic.
* **Identificadores seguros:** Todas las llaves primarias son `UUIDv4` para prevenir ataques de enumeración (IDOR).
* **Fechas en UTC:** Todos los timestamps (`created_at`, `updated_at`, `transaction_date`) usan `DateTime(timezone=True)` en UTC.
* **Aislamiento multi-inquilino:** Todas las consultas sobre recursos de usuario filtran explícitamente por `user_id == current_user.id` y devuelven `404 Not Found` ante recursos ajenos o inexistentes.
* **Integridad de saldos:** El saldo de una cuenta (`balance`) solo puede definirse como saldo inicial al crearla; los cambios posteriores se realizan únicamente a través de transacciones atómicas.

---

## Requisitos Previos

* [Python 3.14+](https://www.python.org/)
* [uv](https://docs.astral.sh/uv/) (gestor de paquetes y entornos virtuales)
* [Docker](https://www.docker.com/) y Docker Compose

---

## Instalación y Puesta en Marcha

### 1. Configurar variables de entorno

Copia el archivo de ejemplo `.env.example` a `.env` y ajusta los valores si es necesario:

```powershell
Copy-Item .env.example .env
```

| Variable | Descripción | Valor por defecto (`.env.example`) |
| :--- | :--- | :--- |
| `ENVIRONMENT` | Entorno (`development` activa `echo=True` en SQLAlchemy) | `development` |
| `POSTGRES_USER` | Usuario de PostgreSQL | `postgres` |
| `POSTGRES_PASSWORD` | Contraseña de PostgreSQL | `postgres` |
| `POSTGRES_DB` | Nombre de la base de datos | `tracker_finance` |
| `POSTGRES_HOST` | Host de PostgreSQL | `localhost` |
| `POSTGRES_PORT` | Puerto de PostgreSQL | `5432` |
| `SECRET_KEY` | Clave secreta para firmar tokens JWT (cambiar en producción) | `change-this-secret-key...` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Duración del Access Token JWT en minutos | `60` |

### 2. Instalar dependencias

```powershell
uv sync
```

### 3. Levantar PostgreSQL con Docker

```powershell
docker compose up -d
```

PostgreSQL quedará corriendo en el contenedor `tracker_finance_db` con persistencia en el volumen `postgres_data`.

### 4. Ejecutar migraciones de base de datos

```powershell
uv run alembic upgrade head
```

### 5. Iniciar el servidor de desarrollo

```powershell
uv run uvicorn app.main:app --reload
```

El servidor quedará disponible en `http://127.0.0.1:8000`.

---

## Documentación Interactiva y Verificación

Con el servidor encendido puedes acceder a:

* **Scalar (Documentación interactiva principal):** `http://127.0.0.1:8000/scalar`
* **Swagger UI:** `http://127.0.0.1:8000/docs`
* **Healthcheck (servidor + conexión a PostgreSQL):** `GET http://127.0.0.1:8000/health`

---

## Endpoints Disponibles

### Sistema
| Método | Ruta | Auth | Descripción |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | No | Verifica estado del servidor y conexión a PostgreSQL |

### Autenticación (`/api/v1/auth`)
| Método | Ruta | Auth | Descripción |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/v1/auth/register` | No | Registra un nuevo usuario |
| `POST` | `/api/v1/auth/login` | No | Valida credenciales JSON y devuelve un Bearer JWT |
| `GET` | `/api/v1/auth/me` | Sí | Devuelve el perfil del usuario autenticado |

### Cuentas Financieras (`/api/v1/accounts`)
| Método | Ruta | Auth | Descripción |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/v1/accounts` | Sí | Crea una cuenta financiera para el usuario autenticado |
| `GET` | `/api/v1/accounts` | Sí | Lista todas las cuentas del usuario autenticado |
| `GET` | `/api/v1/accounts/{account_id}` | Sí | Obtiene el detalle de una cuenta propia |
| `PATCH` | `/api/v1/accounts/{account_id}` | Sí | Actualiza parcialmente `name` y/o `currency` |
| `DELETE` | `/api/v1/accounts/{account_id}` | Sí | Elimina una cuenta propia (`204 No Content`) |

> **Próximos módulos planificados:** Categorías (`/api/v1/categories`), Transacciones ACID (`/api/v1/transactions`), Reportes (`/api/v1/reports`), configuración de CORS y suite de pruebas automatizadas. Consulta [ROADMAP.md](./ROADMAP.md) para ver el detalle completo.

---

## Comandos Útiles

### Base de datos y Docker
```powershell
# Levantar PostgreSQL en segundo plano
docker compose up -d

# Ver logs de PostgreSQL
docker compose logs -f db

# Detener contenedores (mantiene los datos en postgres_data)
docker compose down
```

### Migraciones con Alembic
```powershell
# Crear una nueva migración tras modificar archivos en app/models/
uv run alembic revision --autogenerate -m "descripcion_del_cambio"

# Aplicar migraciones pendientes
uv run alembic upgrade head

# Revertir la última migración
uv run alembic downgrade -1
```

### Gestión de dependencias y Linting
```powershell
# Añadir o quitar paquetes (siempre usar uv)
uv add <paquete>
uv remove <paquete>

# Revisar y formatear código con Ruff
uv run ruff check .
uv run ruff format .
```
