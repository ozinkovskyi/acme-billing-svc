"""Subscription endpoints — plan management + cancellation flow."""

from datetime import datetime, timedelta
from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.integrations.stripe_client import stripe_client

router = APIRouter()

Plan = Literal["free", "starter", "pro", "enterprise"]
Status = Literal["active", "past_due", "canceled", "trialing"]


class Subscription(BaseModel):
    id: str
    userId: str
    plan: Plan
    status: Status
    currentPeriodEnd: datetime
    cancelAtPeriodEnd: bool


class SubscriptionUpdate(BaseModel):
    plan: Plan | None = None
    cancelAtPeriodEnd: bool | None = None


# Stub store. Real impl reads from Postgres via SQLAlchemy.
_subs: dict[str, Subscription] = {
    "sub_demo_1": Subscription(
        id="sub_demo_1",
        userId="user_stub",
        plan="pro",
        status="active",
        currentPeriodEnd=datetime.utcnow() + timedelta(days=14),
        cancelAtPeriodEnd=False,
    ),
}


@router.get("")
async def get_subscription_for_user(userId: str = Query(...)) -> Subscription:
    """Return the active subscription for a given user.

    Called by acme-api-gateway when serving GET /v1/billing/subscriptions/me.
    """
    for sub in _subs.values():
        if sub.userId == userId and sub.status in ("active", "trialing", "past_due"):
            return sub
    raise HTTPException(status_code=404, detail="no active subscription")


@router.patch("/{sub_id}")
async def update_subscription(sub_id: str, body: SubscriptionUpdate) -> Subscription:
    if sub_id not in _subs:
        raise HTTPException(status_code=404, detail="subscription not found")

    sub = _subs[sub_id]

    if body.plan is not None and body.plan != sub.plan:
        await stripe_client.update_subscription_plan(sub.id, body.plan)
        sub.plan = body.plan

    if body.cancelAtPeriodEnd is not None:
        sub.cancelAtPeriodEnd = body.cancelAtPeriodEnd
        if body.cancelAtPeriodEnd:
            await stripe_client.cancel_at_period_end(sub.id)

    return sub
