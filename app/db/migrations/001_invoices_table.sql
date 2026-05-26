-- 001_invoices_table.sql
-- Initial invoices table — populated by Stripe webhooks, never by the API.

CREATE TABLE invoices (
    id                 TEXT PRIMARY KEY,
    user_id            TEXT NOT NULL,
    subscription_id    TEXT,
    amount_due         INTEGER NOT NULL,           -- cents
    currency           TEXT NOT NULL DEFAULT 'usd',
    status             TEXT NOT NULL CHECK (status IN ('draft', 'open', 'paid', 'void', 'uncollectible')),
    due_date           DATE NOT NULL,
    paid_at            TIMESTAMPTZ,
    stripe_invoice_id  TEXT NOT NULL UNIQUE,       -- idempotency key for webhooks
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX invoices_user_id_due_date_idx ON invoices(user_id, due_date DESC);
CREATE INDEX invoices_status_idx ON invoices(status) WHERE status IN ('draft', 'open');
