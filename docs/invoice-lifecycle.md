# Invoice lifecycle

Invoices are created by Stripe (not by us) when a subscription renewal date hits. We receive them via webhooks and track their state in our `invoices` table.

## States

```
        ┌──────────┐
        │  draft   │  — Stripe is preparing the invoice but it isn't finalized
        └────┬─────┘     yet. We rarely see this state; Stripe finalizes within
             │           ~1 hour of the renewal moment.
             ▼
        ┌──────────┐
        │   open   │  — finalized, customer has been emailed, payment attempt
        └────┬─────┘     is pending or has failed.
             │
        ┌────┴─────┐
        ▼          ▼
  ┌─────────┐ ┌──────────┐
  │  paid   │ │   void   │  — manually voided by support OR by Stripe (e.g. customer
  └─────────┘ └──────────┘     refund/credit). Terminal state.
        ▲
        │  (after successful charge attempt)
        │
  ┌─────────────────┐
  │ uncollectible   │  — gave up after dunning. Terminal. Customer subscription
  └─────────────────┘     should already be `past_due` at this point.
```

## Dunning

When `invoice.payment_failed` arrives, we increment a dunning counter on the invoice row. Retry schedule:

| Failure # | Retry delay |
|---|---|
| 1 | 1 day |
| 2 | 3 days |
| 3 | 7 days |
| 4 | mark uncollectible, flip subscription → past_due |

Stripe handles the actual retry scheduling (`smart retries`). We just observe the outcomes via webhook and notify the customer via acme-notifications-svc.

## Manual operations

### Voiding an invoice

```python
import stripe
stripe.Invoice.void_invoice("in_1234")
```

This triggers a `invoice.voided` webhook which we handle to flip our local row.

### Marking uncollectible

```python
stripe.Invoice.mark_uncollectible("in_1234")
```

Use this when the customer is unreachable (bounced emails, no card on file) after the full dunning sequence has run. Auto-applied after dunning attempt #4 fails.
