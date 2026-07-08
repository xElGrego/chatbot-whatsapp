# WhatsApp Chatbot — Registro de Usuarios

Chatbot conversacional para WhatsApp que guía al usuario a través de un flujo de registro paso a paso. La conversación puede pausarse y retomarse horas o días después — el estado se persiste en base de datos.

## ¿Para qué sirve?

El bot recibe mensajes de WhatsApp y conduce al usuario por un proceso de registro:

```
Usuario: Hola
Bot:     Bienvenido al proceso de registro. ¿Cuál es su número de identificación?

Usuario: 0912345678
Bot:     ¿Cuál es su nombre completo?

Usuario: Juan Pérez
Bot:     ¿Cuál es su correo electrónico?

Usuario: juan@gmail.com
Bot:     ¿Cuál es su número de celular?

Usuario: 0999999999
Bot:     Por favor confirme la información:
         Identificación: 0912345678
         Nombre: Juan Pérez
         Correo: juan@gmail.com
         Celular: 0999999999
         
         1. Confirmar
         2. Corregir

Usuario: 1
Bot:     ✅ Registro completado. ¡Bienvenido, Juan Pérez!
```

Al confirmar, el usuario queda registrado en la base de datos. Si responde "Corregir", el flujo reinicia la captura de datos.

---

## Arquitectura

El proyecto aplica **Arquitectura Hexagonal** estricta:

```
app/
├── domain/          # Lógica de negocio pura (entidades, value objects, puertos)
├── application/     # Casos de uso y máquina de estados del flujo
├── infrastructure/  # Adaptadores: PostgreSQL, Redis, WhatsApp Business API
├── api/             # Entrada HTTP: rutas FastAPI, schemas Pydantic
└── core/            # Configuración y settings
```

**Regla de dependencias:** `domain` no depende de nada externo. `application` solo habla con `domain`. `infrastructure` implementa los puertos de `domain`. `api` solo invoca casos de uso de `application`.

**Máquina de estados de la conversación:**

```
INIT → WAITING_ID → WAITING_NAME → WAITING_EMAIL → WAITING_PHONE → WAITING_CONFIRMATION
                                                                      ↓           ↓
                                                                  COMPLETED   WAITING_ID (corregir)
```

---

## Stack tecnológico

| Componente | Tecnología |
|---|---|
| Framework web | FastAPI |
| Base de datos | PostgreSQL (SQLAlchemy async + Alembic) |
| Caché de sesión | Redis |
| Canal de mensajería | WhatsApp Business API (Meta) |
| Lenguaje | Python 3.12+ |
| Contenedores | Docker / docker-compose |

---

## Requisitos previos

- Python 3.12+
- PostgreSQL 15+
- Redis 7+
- Cuenta de WhatsApp Business API (Meta) *(solo para producción)*

---

## Instalación y configuración

### 1. Clonar el repositorio

```bash
git clone <url-del-repo>
cd chatbot-whatsapp
```

### 2. Crear el entorno virtual

```powershell
# Windows
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
python -m venv .venv
source .venv/bin/activate
```

> **Error de permisos en Windows PowerShell:**
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

### 3. Instalar dependencias

```bash
pip install -e ".[dev]"
```

### 4. Configurar variables de entorno

```bash
cp .env.example .env
```

Editar `.env` con los valores correspondientes:

```env
APP_ENV=development

DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/chatbot_whatsapp
REDIS_URL=redis://localhost:6379/0

WHATSAPP_TOKEN=tu_token_de_meta
WHATSAPP_PHONE_NUMBER_ID=tu_phone_number_id
WHATSAPP_VERIFY_TOKEN=tu_token_de_verificacion
```

---

## Levantar el proyecto

### Desarrollo (sin Docker)

Primero levanta PostgreSQL y Redis (o usa Docker solo para las dependencias):

```bash
docker compose up -d db redis
```

Luego ejecuta las migraciones y el servidor:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

### Desarrollo completo con Docker

```bash
docker compose up --build
```

---

## URLs disponibles

Con el servidor corriendo en `http://localhost:8000`:

| URL | Descripción |
|---|---|
| `/docs` | Swagger UI — documentación interactiva |
| `/redoc` | ReDoc — documentación alternativa |
| `/health` | Health check del servicio |
| `POST /api/v1/users` | Crear usuario (demo sin WhatsApp) |

---

## Ejemplo de uso de la API (demo)

El endpoint `POST /api/v1/users` permite probar la validación del dominio directamente, sin necesidad de WhatsApp:

```bash
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "national_id": "0912345678",
    "full_name": "Juan Pérez",
    "email": "juan@gmail.com",
    "phone": "0999999999"
  }'
```

**Respuesta exitosa (201):**
```json
{
  "id": "2ed0f5a6-7b33-4a8f-9381-f226b6187e79",
  "national_id": "0912345678",
  "full_name": "Juan Pérez",
  "email": "juan@gmail.com",
  "phone": "0999999999",
  "registered_at": "2026-07-07T17:24:52Z"
}
```

**Respuesta con datos inválidos (422):**
```json
{
  "detail": "Número de identificación inválido: '091234'. Debe tener exactamente 10 dígitos."
}
```

---

## Comandos de desarrollo

```bash
# Ejecutar todos los tests
pytest

# Tests de una capa específica
pytest tests/unit/domain/

# Linting y formato
ruff check .
ruff format .

# Verificación de tipos
mypy app/

# Crear una nueva migración
alembic revision --autogenerate -m "descripcion"

# Aplicar migraciones
alembic upgrade head
```

---

## Fases de desarrollo

| Fase | Descripción | Estado |
|---|---|---|
| 1 | Estructura de carpetas + Domain layer (entidades, VOs, puertos) | ✅ Completada |
| 2 | Diseño de BD + migraciones Alembic | 🔜 Pendiente |
| 3 | Application layer (casos de uso, máquina de estados) | 🔜 Pendiente |
| 4 | Infrastructure (WhatsApp adapter, repositorios, Redis) | 🔜 Pendiente |
| 5 | Interfaces (FastAPI completo, webhooks, seguridad) | 🔜 Pendiente |
| 6 | Testing + Docker + observabilidad | 🔜 Pendiente |
