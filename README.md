# acme-billing-svc

Stripe integration, subscriptions, invoices, and plan management for the Acme Workflow platform.

## Architecture

```
acme-api-gateway ──HTTP──► acme-billing-svc ──HTTP──► Stripe
                                            ──HTTP──► acme-auth-svc (verify ownership)
```

## Quickstart

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 4002
```

Required env:
- `DATABASE_URL` — Postgres
- `STRIPE_SECRET_KEY` — sk_live_... or sk_test_...
- `STRIPE_WEBHOOK_SECRET` — whsec_... for webhook signature verification
- `AUTH_SVC_URL` — usually `http://localhost:4001`

## Docs

- [Stripe webhooks](./docs/stripe-webhooks.md) — incoming event types we handle
- [Invoice lifecycle](./docs/invoice-lifecycle.md) — draft → open → paid/void
- [Runbook](./docs/runbook.md) — schema, common incidents, dunning

Full platform docs: [acme-docs](https://github.com/ozinkovskyi/acme-docs)
