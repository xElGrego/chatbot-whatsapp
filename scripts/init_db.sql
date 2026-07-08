-- =============================================================================
-- WhatsApp Chatbot — Inicialización de base de datos
-- Se ejecuta automáticamente cuando el contenedor PostgreSQL inicia por primera vez.
-- =============================================================================

-- Extensión para UUIDs
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =============================================================================
-- ENUMS
-- =============================================================================

CREATE TYPE conversation_state AS ENUM (
    'INIT',
    'WAITING_ID',
    'WAITING_NAME',
    'WAITING_EMAIL',
    'WAITING_PHONE',
    'WAITING_CONFIRMATION',
    'COMPLETED'
);

CREATE TYPE message_direction AS ENUM (
    'inbound',
    'outbound'
);

-- =============================================================================
-- TABLA: conversations
-- Una fila por número de WhatsApp. Guarda el estado actual de la máquina de estados.
-- =============================================================================

CREATE TABLE conversations (
    id               UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    whatsapp_phone   VARCHAR(20) NOT NULL,
    state            conversation_state NOT NULL DEFAULT 'INIT',
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at     TIMESTAMPTZ
);

-- Índice para buscar la conversación activa de un número (operación más frecuente)
CREATE INDEX idx_conversations_phone_state
    ON conversations (whatsapp_phone, state);

COMMENT ON TABLE  conversations                IS 'Sesiones conversacionales por número de WhatsApp';
COMMENT ON COLUMN conversations.whatsapp_phone IS 'Número en formato E.164, ej: +593999999999';
COMMENT ON COLUMN conversations.state          IS 'Estado actual en la máquina de estados del flujo';
COMMENT ON COLUMN conversations.completed_at   IS 'Timestamp en que el usuario confirmó el registro';

-- =============================================================================
-- TABLA: registration_drafts
-- Datos recopilados paso a paso. Puede haber varios intentos por conversación
-- si el usuario elige "Corregir".
-- =============================================================================

CREATE TABLE registration_drafts (
    id               UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id  UUID        NOT NULL REFERENCES conversations(id),
    attempt          SMALLINT    NOT NULL DEFAULT 1,
    national_id      VARCHAR(10),
    full_name        VARCHAR(100),
    email            VARCHAR(150),
    phone            VARCHAR(20),
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    discarded_at     TIMESTAMPTZ  -- se marca cuando el usuario elige "Corregir"
);

CREATE INDEX idx_drafts_conversation
    ON registration_drafts (conversation_id);

COMMENT ON TABLE  registration_drafts              IS 'Datos capturados durante el flujo de registro, por intento';
COMMENT ON COLUMN registration_drafts.attempt      IS 'Número de intento: 1 = primer intento, 2 = después de Corregir, etc.';
COMMENT ON COLUMN registration_drafts.discarded_at IS 'Si el usuario eligió Corregir, se marca aquí (nunca DELETE)';

-- =============================================================================
-- TABLA: registered_users
-- Solo se crea al confirmar. Nunca se borra (soft delete con is_active).
-- =============================================================================

CREATE TABLE registered_users (
    id               UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    national_id      VARCHAR(10)  NOT NULL,
    full_name        VARCHAR(100) NOT NULL,
    email            VARCHAR(150) NOT NULL,
    phone            VARCHAR(20)  NOT NULL,
    whatsapp_phone   VARCHAR(20)  NOT NULL,
    conversation_id  UUID         NOT NULL REFERENCES conversations(id),
    is_active        BOOLEAN      NOT NULL DEFAULT TRUE,
    registered_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    deactivated_at   TIMESTAMPTZ  -- nunca DELETE, solo marcar aquí
);

-- Unicidad de cédula y correo solo entre usuarios activos
CREATE UNIQUE INDEX idx_users_national_id_active
    ON registered_users (national_id)
    WHERE is_active = TRUE;

CREATE UNIQUE INDEX idx_users_email_active
    ON registered_users (email)
    WHERE is_active = TRUE;

CREATE INDEX idx_users_whatsapp_phone
    ON registered_users (whatsapp_phone);

COMMENT ON TABLE  registered_users                 IS 'Usuarios que completaron y confirmaron el registro';
COMMENT ON COLUMN registered_users.is_active       IS 'FALSE = baja lógica. Nunca usar DELETE';
COMMENT ON COLUMN registered_users.conversation_id IS 'Trazabilidad: qué conversación originó este registro';
COMMENT ON COLUMN registered_users.deactivated_at  IS 'Fecha de baja lógica del usuario';

-- =============================================================================
-- TABLA: messages
-- Registro inmutable de cada mensaje enviado y recibido. Solo INSERT, nunca UPDATE.
-- =============================================================================

CREATE TABLE messages (
    id                   UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id      UUID         NOT NULL REFERENCES conversations(id),
    whatsapp_message_id  VARCHAR(100),            -- ID que retorna Meta (para idempotencia)
    direction            message_direction NOT NULL,
    content              TEXT         NOT NULL,
    sent_at              TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    delivered_at         TIMESTAMPTZ,             -- confirmado por webhook de Meta
    read_at              TIMESTAMPTZ              -- confirmado por webhook de Meta
);

-- Evita procesar el mismo webhook de Meta dos veces
CREATE UNIQUE INDEX idx_messages_whatsapp_id
    ON messages (whatsapp_message_id)
    WHERE whatsapp_message_id IS NOT NULL;

CREATE INDEX idx_messages_conversation
    ON messages (conversation_id, sent_at DESC);

COMMENT ON TABLE  messages                      IS 'Historial completo e inmutable de mensajes. Solo INSERT.';
COMMENT ON COLUMN messages.whatsapp_message_id  IS 'ID de Meta para idempotencia. NULL en mensajes outbound antes de confirmar envío.';
COMMENT ON COLUMN messages.direction            IS 'inbound = del usuario al bot. outbound = del bot al usuario.';

-- =============================================================================
-- TABLA: conversation_state_transitions
-- Auditoría de cada cambio de estado del FSM. Permite reconstruir el flujo completo.
-- =============================================================================

CREATE TABLE conversation_state_transitions (
    id               UUID       PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id  UUID       NOT NULL REFERENCES conversations(id),
    from_state       conversation_state NOT NULL,
    to_state         conversation_state NOT NULL,
    triggered_by     TEXT,                         -- texto exacto del mensaje del usuario
    transitioned_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_transitions_conversation
    ON conversation_state_transitions (conversation_id, transitioned_at DESC);

COMMENT ON TABLE  conversation_state_transitions             IS 'Auditoría de cada transición de estado del FSM';
COMMENT ON COLUMN conversation_state_transitions.triggered_by IS 'Mensaje exacto del usuario que disparó la transición';

-- =============================================================================
-- TABLA: outbound_webhooks
-- Registra cada llamada HTTP que el bot hace a la API de Meta.
-- Permite detectar fallas y reintentos.
-- =============================================================================

CREATE TABLE outbound_webhooks (
    id               UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id  UUID        NOT NULL REFERENCES conversations(id),
    payload          JSONB       NOT NULL,     -- cuerpo exacto enviado a Meta
    http_status      SMALLINT,                 -- código de respuesta HTTP
    response_body    JSONB,                    -- respuesta completa de Meta
    error            TEXT,                     -- mensaje de error si falló
    sent_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_outbound_conversation
    ON outbound_webhooks (conversation_id, sent_at DESC);

-- Índice para encontrar rápido los envíos fallidos
CREATE INDEX idx_outbound_failed
    ON outbound_webhooks (http_status)
    WHERE http_status IS NULL OR http_status >= 400;

COMMENT ON TABLE  outbound_webhooks             IS 'Log de cada llamada HTTP saliente hacia la API de WhatsApp (Meta)';
COMMENT ON COLUMN outbound_webhooks.payload     IS 'Body JSON exacto enviado a Meta';
COMMENT ON COLUMN outbound_webhooks.error       IS 'Descripción del error si la llamada falló';
