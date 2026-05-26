"""FastAPI bootstrap for acme-billing-svc."""

from fastapi import FastAPI

from app.routes import invoices, subscriptions, webhooks

app = FastAPI(
    title="Acme Billing Service",
    version="0.8.2",
    description="Subscriptions + invoices + Stripe integration",
)

app.include_router(subscriptions.router, prefix="/subscriptions", tags=["subscriptions"])
app.include_router(invoices.router, prefix="/invoices", tags=["invoices"])
app.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
