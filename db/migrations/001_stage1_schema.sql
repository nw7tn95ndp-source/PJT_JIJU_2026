BEGIN;

-- Stage 1 baseline schema
-- Target: PostgreSQL 13+

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS roles (
    id              BIGSERIAL PRIMARY KEY,
    code            VARCHAR(50) NOT NULL UNIQUE,
    name            VARCHAR(100) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           VARCHAR(255) NOT NULL UNIQUE,
    full_name       VARCHAR(150) NOT NULL,
    role_id         BIGINT NOT NULL REFERENCES roles(id),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    last_login_at   TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS parties (
    id              BIGSERIAL PRIMARY KEY,
    party_type      VARCHAR(30) NOT NULL CHECK (party_type IN ('individual', 'organization')),
    name            VARCHAR(255) NOT NULL,
    external_ref    VARCHAR(100),
    metadata        JSONB NOT NULL DEFAULT '{}'::JSONB,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS cases (
    id              BIGSERIAL PRIMARY KEY,
    case_number     VARCHAR(100) NOT NULL UNIQUE,
    title           VARCHAR(255) NOT NULL,
    status          VARCHAR(30) NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'paused', 'closed', 'archived')),
    description     TEXT,
    lead_partner_id UUID REFERENCES users(id),
    opened_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    closed_at       TIMESTAMPTZ,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS case_acl (
    id              BIGSERIAL PRIMARY KEY,
    case_id          BIGINT NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    user_id          UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    permission       VARCHAR(30) NOT NULL CHECK (permission IN ('owner', 'write', 'read')),
    granted_by       UUID REFERENCES users(id),
    granted_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at       TIMESTAMPTZ,
    UNIQUE (case_id, user_id, permission)
);

CREATE TABLE IF NOT EXISTS conflict_logs (
    id                  BIGSERIAL PRIMARY KEY,
    case_id             BIGINT REFERENCES cases(id) ON DELETE SET NULL,
    checked_party_id    BIGINT REFERENCES parties(id) ON DELETE SET NULL,
    match_score         NUMERIC(5,2) CHECK (match_score BETWEEN 0 AND 100),
    severity            VARCHAR(20) NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    result              VARCHAR(30) NOT NULL CHECK (result IN ('clear', 'possible_conflict', 'conflict_confirmed')),
    details             JSONB NOT NULL DEFAULT '{}'::JSONB,
    checked_by          UUID REFERENCES users(id),
    checked_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id                  BIGSERIAL PRIMARY KEY,
    actor_user_id       UUID REFERENCES users(id) ON DELETE SET NULL,
    entity_type         VARCHAR(50) NOT NULL,
    entity_id           VARCHAR(100) NOT NULL,
    action              VARCHAR(50) NOT NULL,
    before_data         JSONB,
    after_data          JSONB,
    ip_address          INET,
    user_agent          TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS access_requests (
    id                  BIGSERIAL PRIMARY KEY,
    case_id             BIGINT NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    requester_user_id   UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    requested_permission VARCHAR(30) NOT NULL CHECK (requested_permission IN ('read', 'write', 'owner')),
    reason              TEXT,
    status              VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
    reviewed_by         UUID REFERENCES users(id) ON DELETE SET NULL,
    reviewed_at         TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_users_role_id ON users(role_id);
CREATE INDEX IF NOT EXISTS idx_parties_name ON parties(name);
CREATE INDEX IF NOT EXISTS idx_cases_status ON cases(status);
CREATE INDEX IF NOT EXISTS idx_case_acl_case_id ON case_acl(case_id);
CREATE INDEX IF NOT EXISTS idx_case_acl_user_id ON case_acl(user_id);
CREATE INDEX IF NOT EXISTS idx_conflict_logs_case_id ON conflict_logs(case_id);
CREATE INDEX IF NOT EXISTS idx_conflict_logs_checked_party_id ON conflict_logs(checked_party_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_actor_user_id ON audit_logs(actor_user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_access_requests_case_id ON access_requests(case_id);
CREATE INDEX IF NOT EXISTS idx_access_requests_requester_user_id ON access_requests(requester_user_id);
CREATE INDEX IF NOT EXISTS idx_access_requests_status ON access_requests(status);

COMMIT;
