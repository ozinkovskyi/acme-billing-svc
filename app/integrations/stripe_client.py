"""Thin wrapper around the Stripe SDK. Keeps Stripe calls in one place so we
can mock/replace it during tests and during local dev (where we don't want
to hit real Stripe at all)."""

import os
from typing import Literal

# In tests we don't actually import stripe — the import is gated so the
# package compiles without a real STRIPE_SECRET_KEY env var.
_STRIPE_KEY = os.environ.get("STRIPE_SECRET_KEY", "")


class StripeClient:
    """Façade for outbound Stripe calls.

    Real implementation passes the secret key to `stripe.api_key` and calls
    `stripe.Subscription.modify(...)` etc. This stub no-ops so the rest of
    the service stays runnable without Stripe credentials.
    """

    async def update_subscription_plan(
        self, subscription_id: str, plan: Literal["free", "starter", "pro", "enterprise"]
    ) -> None:
        if not _STRIPE_KEY:
            return  # local-dev / test no-op
        # import stripe; stripe.api_key = _STRIPE_KEY
        # stripe.Subscription.modify(subscription_id, items=[{...}])

    async def cancel_at_period_end(self, subscription_id: str) -> None:
        if not _STRIPE_KEY:
            return
        # stripe.Subscription.modify(subscription_id, cancel_at_period_end=True)


stripe_client = StripeClient()
