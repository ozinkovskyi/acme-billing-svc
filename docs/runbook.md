# Billing runbook

## Common incidents

### Webhook deliveries failing

**Symptom**: subscription state drifts from Stripe (e.g. user paid but invoice still shows `open` in our DB).

**Response**:
1. Check Stripe dashboard → Developers → Webhooks → recent deliveries. Look for 4xx/5xx from our endpoint.
2. If 4xx: signature verification failed. Check `STRIPE_WEBHOOK_SECRET` env var matches Stripe dashboard endpoint config.
3. If 5xx: app crash. Check logs.
4. Replay the failed events from the Stripe dashboard (see `docs/stripe-webhooks.md` §Replay).

### Subscription stuck in `past_due`

**Symptom**: user reports they paid but they still see "Update payment method" in the UI.

**Response**:
1. Check `invoices` table: any `open` invoices for this user?
2. If yes, check Stripe dashboard for the invoice's actual state.
3. If Stripe says `paid` but our DB says `open`, the `invoice.payment_succeeded` webhook didn't land OR didn't process. Resend from Stripe.
4. If both agree on `open` but the user insists they paid, check Stripe's payment attempts — common case is the user's bank declined and they're confused.

### Plan change didn't propagate

**Symptom**: user upgraded to `pro` but the api-gateway still says they're on `starter`.

**Response**:
1. Check `subscriptions` table for the user. If `plan` is `pro` here, the gateway has stale cache — clear it (Redis key `subscription:<user_id>`).
2. If `plan` is still `starter` here, the Stripe API call (in `update_subscription_plan`) failed silently. Check logs for errors. Re-run the update.

## Schema

See `app/db/migrations/`:
- `001_invoices_table.sql`
- `002_subscriptions_table.sql`

## SLO

- 99.9% of GET requests under 100ms (p99).
- 99% of webhooks processed within 5s of receipt.
- 100% of webhook signature verification failures alerted within 1min (security signal).

## Disaster recovery

The canonical state lives in Stripe, not in our DB. If our `invoices`/`subscriptions` tables are lost, we can re-derive them by:

1. Stop accepting writes.
2. `stripe.Invoice.list(...)` paginated dump → bulk insert.
3. `stripe.Subscription.list(...)` paginated dump → bulk insert.
4. Resume writes.

Total RTO: ~1 hour for our customer base size.

## Trial extension

For enterprise prospects, the trial period can be extended via:

```python
stripe.Subscription.modify("sub_xxx", trial_end="now+30d")
```

Requires support-tier permissions; logged to audit trail.
