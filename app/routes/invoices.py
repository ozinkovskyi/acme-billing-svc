"""Invoice listing — read-only API. Invoices are created via Stripe webhooks."""

from datetime import date, datetime
from typing import Literal

from fastapi import APIRouter, Query
from pydantic import BaseModel

router = APIRouter()

InvoiceStatus = Literal["draft", "open", "paid", "void", "uncollectible"]


class Invoice(BaseModel):
    id: str
    userId: str
    subscriptionId: str | None = None
    amountDue: int
    currency: str
    status: InvoiceStatus
    dueDate: date
    paidAt: datetime | None = None
    stripeInvoiceId: str


_invoices: list[Invoice] = [
    Invoice(
        id="inv_demo_1",
        userId="user_stub",
        subscriptionId="sub_demo_1",
        amountDue=4900,
        currency="usd",
        status="paid",
        dueDate=date(2026, 5, 1),
        paidAt=datetime(2026, 5, 1, 12, 0, 0),
        stripeInvoiceId="in_1Demo",
    ),
]


@router.get("")
async def list_invoices_for_user(userId: str = Query(...)) -> list[Invoice]:
    """List invoices for a user, newest first.

    Called by acme-api-gateway when serving GET /v1/billing/invoices.
    """
    return sorted(
        [inv for inv in _invoices if inv.userId == userId],
        key=lambda i: i.dueDate,
        reverse=True,
    )
