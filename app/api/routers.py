from fastapi import APIRouter
from app.api.v1 import tenants, invoices, transactions, reconciliation

api_router = APIRouter()

api_router.include_router(tenants.router, tags=["Tenants"])
api_router.include_router(invoices.router, tags=["Invoices"])
api_router.include_router(transactions.router, tags=["Bank Transactions"])
api_router.include_router(reconciliation.router, tags=["Reconciliation"])
