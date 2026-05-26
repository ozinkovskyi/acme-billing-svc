# Stripe webhooks

Incoming Stripe events land at `POST /webhooks/stripe`. Signature verification is **mandatory** — see `app/routes/webhooks.py`.

## Events we handle

| Stripe event | Our action |
|---|---|
| `invoice.payment_succeeded` | Flip local invoice → `paid`. Reset dunning counter if applicable. |
| `invoice.payment_failed` | Start dunning sequence. Email user. After 3 failures + 14d grace period, flip subscription → `past_due`. |
| `customer.subscription.deleted` | Flip local subscription → `canceled`. Notify acme-notifications-svc to send cancellation email. |
| `customer.subscription.updated` | Sync plan + currentPeriodEnd. |
| Everything else | Log + 200 ack. (Stripe retries on non-2xx so we never want to 4xx an event we don't yet handle.) |

## Idempotency

Every event has a `stripe_event_id`. We dedupe via the `stripe_invoice_id` column on `invoices` (UNIQUE constraint). Replays of the same event are no-ops.

## Signature verification

The `Stripe-Signature` header carries a HMAC-SHA256 signature of the raw body. We verify it against `STRIPE_WEBHOOK_SECRET` via `stripe.Webhook.construct_event(...)`. Unsigned or invalid-signature requests return 400.

**Why this matters**: without verification, anyone could POST a forged `invoice.payment_succeeded` event and trick us into marking an unpaid invoice as paid.

## Common operational tasks

### Replaying a failed webhook

Stripe stores events for 30 days. To replay:

1. Open the event in the Stripe dashboard.
2. Click "Resend" — sends a fresh delivery attempt at our endpoint.
3. Verify in our logs the event hit `/webhooks/stripe` and `_dispatch` routed it correctly.

### Inspecting a webhook delivery

Stripe dashboard → Developers → Webhooks → click the endpoint → see all recent deliveries with response status + body. Useful when an event was acked but the state didn't update — usually a logic bug in `_on_*` handlers.
