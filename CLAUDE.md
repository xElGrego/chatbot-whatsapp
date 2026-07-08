# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

WhatsApp chatbot for user registration via a conversational state machine. Users interact through WhatsApp; the bot walks them through a multi-step registration flow (ID → name → email → phone → confirm) and persists the result. The conversation can span hours or days — state is durable.

## Tech Stack

- **Python 3.12+** with **FastAPI**
- **PostgreSQL** — primary persistence (SQLAlchemy async + Alembic)
- **Redis** — conversation session cache
- **WhatsApp Business API** — messaging channel (webhook-driven)
- **Docker / docker-compose** for local dev

## Architecture: Strict Hexagonal

```
app/
├── domain/          # Pure business logic — no framework deps
│   ├── entities/    # Conversation, UserRegistration, Message
│   ├── value_objects/  # PhoneNumber, NationalId, Email, ConversationState
│   └── ports/       # Abstract interfaces (repositories, messaging service)
├── application/     # Orchestration — no infrastructure deps
│   ├── use_cases/   # ProcessMessage, RegisterUser, HandleConversation
│   └── state_machine/  # ConversationFSM, States enum, Transitions
├── infrastructure/  # Concrete adapters (driven)
│   ├── persistence/ # SQLAlchemy models, Alembic, repo implementations
│   ├── messaging/   # WhatsApp Business API adapter
│   └── cache/       # Redis adapter for conversation sessions
├── interfaces/      # Entry points (driving adapters)
│   └── api/         # FastAPI routes, webhook handler, request/response schemas
└── core/            # Cross-cutting: settings, DI container, logging
```

**Dependency rule**: domain → nothing. application → domain ports only. infrastructure → domain ports (implements them). interfaces → application use cases only.

## Conversation State Machine

States (in `app/application/state_machine/states.py`):
- `INIT` → greet, ask for national ID
- `WAITING_ID` → validate ID, ask for full name
- `WAITING_NAME` → store name, ask for email
- `WAITING_EMAIL` → validate email, ask for phone
- `WAITING_PHONE` → validate phone, show confirmation
- `WAITING_CONFIRMATION` → on "1"/"confirmar" → create user (`COMPLETED`); on "2"/"corregir" → restart (`WAITING_ID`)
- `COMPLETED` — terminal state; new "Hola" opens a fresh conversation

State is persisted in PostgreSQL and cached in Redis. On every inbound webhook, the FSM loads state, processes the message, transitions, persists, and replies.

## Commands

```bash
# Install dependencies
pip install -e ".[dev]"
# or
uv sync

# Run dev server
uvicorn app.main:app --reload

# Alembic migrations
alembic upgrade head
alembic revision --autogenerate -m "description"

# Tests
pytest
pytest tests/unit/domain/          # single layer
pytest tests/integration/          # requires DB + Redis

# Lint / format
ruff check .
ruff format .
mypy app/

# Docker dev stack (PostgreSQL + Redis)
docker compose up -d db redis

# Full stack
docker compose up --build
```

## Key Design Decisions

- **Ports live in `domain/ports/`** — `IConversationRepository`, `IUserRepository`, `IMessagingService` are abstract base classes; infrastructure provides concrete implementations injected at startup via the DI container (`core/container.py`).
- **Value Objects validate on construction** — `PhoneNumber`, `NationalId`, `Email` raise `DomainValidationError` if invalid; the application layer never calls `re.match` directly.
- **ConversationFSM is stateless** — it receives a `Conversation` entity + incoming text, returns the updated entity + reply text. No side effects; side effects happen in the use case.
- **WhatsApp webhook** at `POST /webhook` verifies the hub challenge on `GET /webhook`, then dispatches to `ProcessMessageUseCase`.
- **Alembic migrations** live at `app/infrastructure/persistence/alembic/`.
- **Settings** use Pydantic `BaseSettings` with environment-specific subclasses (`AppSettings`, `DevelopmentSettings`, `ProductionSettings`) loaded via `APP_ENV` env var.

## Environment Variables

```
APP_ENV=development
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/chatbot
REDIS_URL=redis://localhost:6379/0
WHATSAPP_TOKEN=<meta_api_token>
WHATSAPP_PHONE_NUMBER_ID=<phone_number_id>
WHATSAPP_VERIFY_TOKEN=<webhook_verify_token>
```
