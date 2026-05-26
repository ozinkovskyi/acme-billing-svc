"""Stripe webhook receiver — see docs/stripe-webhooks.md for the event types we handle."""

import os
from typing import Any

import stripe
from fastapi import APIRouter, Header, HTTPException, Request

router = APIRouter()

STRIPE_WEBHOOK_SECRET = os.environ.get("STRIPE_WEBHOOK_SECRET", "whsec_dev_stub")


@router.post("/stripe")
async def handle_stripe_webhook(
    request: Request,
    stripe_signature: str | None = Header(default=None, alias="Stripe-Signature"),
) -> dict[str, str]:
    """Receive + verify a Stripe webhook event.

    Signature verification is mandatory — without it, anyone could POST
    forged events and manipulate subscription state.
    """
    if stripe_signature is None:
        raise HTTPException(status_code=400, detail="missing Stripe-Signature header")

    payload = await request.body()

    try:
        event = stripe.Webhook.construct_event(
            payload, stripe_signature, STRIPE_WEBHOOK_SECRET
        )
    except stripe.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="invalid signature")

    await _dispatch(event)
    return {"received": "ok"}


async def _dispatch(event: dict[str, Any]) -> None:
    """Route an event to the right handler. Unknown events are logged + acked."""
    event_type = event.get("type", "")
    match event_type:
        case "invoice.payment_succeeded":
            await _on_invoice_paid(event)
        case "invoice.payment_failed":
            await _on_payment_failed(event)
        case "customer.subscription.deleted":
            await _on_subscription_canceled(event)
        case _:
            # Unknown event — log + ack. Stripe retries on non-2xx.
            pass


async def _on_invoice_paid(event: dict[str, Any]) -> None:
    # In production: update local invoice row, decrement dunning counter.
    pass


async def _on_payment_failed(event: dict[str, Any]) -> None:
    # In production: start dunning sequence (see docs/runbook.md).
    pass


async def _on_subscription_canceled(event: dict[str, Any]) -> None:
    # In production: flip local subscription status to "canceled".
    pass
