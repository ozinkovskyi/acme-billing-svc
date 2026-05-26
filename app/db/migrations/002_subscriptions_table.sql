-- 002_subscriptions_table.sql

CREATE TABLE subscriptions (
    id                       TEXT PRIMARY KEY,
    user_id                  TEXT NOT NULL,
    plan                     TEXT NOT NULL CHECK (plan IN ('free', 'starter', 'pro', 'enterprise')),
    status                   TEXT NOT NULL CHECK (status IN ('active', 'past_due', 'canceled', 'trialing')),
    current_period_end       TIMESTAMPTZ NOT NULL,
    cancel_at_period_end     BOOLEAN NOT NULL DEFAULT FALSE,
    stripe_subscription_id   TEXT NOT NULL UNIQUE,
    created_at               TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at               TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX subscriptions_user_active_idx ON subscriptions(user_id) WHERE status = 'active';
CREATE INDEX subscriptions_status_idx ON subscriptions(status);
