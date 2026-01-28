import strawberry
from typing import List, Optional
from datetime import datetime
from sqlalchemy import select
import uuid

from app.core.database import SessionLocal
from app.models.models import Tenant as DbTenant, Invoice as DbInvoice, BankTransaction as DbTransaction, Match as DbMatch, Vendor as DbVendor
from app.services.reconciliation import ReconciliationService


# --- Types ---

@strawberry.type
class Tenant:
    id: str
    name: str
    created_at: datetime

@strawberry.type
class Invoice:
    id: str
    tenant_id: str
    amount: float
    currency: str
    status: str
    description: Optional[str]
    invoice_date: Optional[datetime]
    created_at: datetime

@strawberry.type
class BankTransaction:
    id: str
    tenant_id: str
    amount: float
    description: Optional[str]
    posted_at: datetime
    created_at: datetime

@strawberry.type
class Match:
    id: str
    invoice_id: str
    bank_transaction_id: str
    score: float
    status: str
    created_at: datetime



# --- Inputs ---

@strawberry.input
class CreateTenantInput:
    name: str

@strawberry.input
class CreateInvoiceInput:
    amount: float
    currency: Optional[str] = "USD"
    invoice_date: Optional[datetime] = None
    description: Optional[str] = None
    vendor_id: Optional[str] = None

# --- Query ---

@strawberry.type
class Query:
    @strawberry.field
    def tenants(self) -> List[Tenant]:
        db = SessionLocal()
        try:
            tenants = db.query(DbTenant).all()
            return [Tenant(id=t.id, name=t.name, created_at=t.created_at) for t in tenants]
        finally:
            db.close()

    @strawberry.field
    def invoices(self, tenant_id: str, status: Optional[str] = None) -> List[Invoice]:
        db = SessionLocal()
        try:
            stmt = select(DbInvoice).where(DbInvoice.tenant_id == tenant_id)
            if status:
                stmt = stmt.where(DbInvoice.status == status)
            invoices = db.execute(stmt).scalars().all()
            return [
                Invoice(
                    id=i.id, 
                    tenant_id=i.tenant_id, 
                    amount=i.amount, 
                    currency=i.currency, 
                    status=i.status, 
                    description=i.description,
                    invoice_date=i.invoice_date,
                    created_at=i.created_at
                ) for i in invoices
            ]
        finally:
            db.close()



# --- Mutation ---

@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_tenant(self, input: CreateTenantInput) -> Tenant:
        db = SessionLocal()
        try:
            db_tenant = DbTenant(id=str(uuid.uuid4()), name=input.name)
            db.add(db_tenant)
            db.commit()
            db.refresh(db_tenant)
            return Tenant(id=db_tenant.id, name=db_tenant.name, created_at=db_tenant.created_at)
        finally:
            db.close()

    @strawberry.mutation
    def create_invoice(self, tenant_id: str, input: CreateInvoiceInput) -> Invoice:
        db = SessionLocal()
        try:
            db_invoice = DbInvoice(
                id=str(uuid.uuid4()),
                tenant_id=tenant_id,
                amount=input.amount,
                currency=input.currency or "USD",
                invoice_date=input.invoice_date,
                description=input.description,
                vendor_id=input.vendor_id
            )
            db.add(db_invoice)
            db.commit()
            db.refresh(db_invoice)
            return Invoice(
                id=db_invoice.id, 
                tenant_id=db_invoice.tenant_id, 
                amount=db_invoice.amount, 
                currency=db_invoice.currency, 
                status=db_invoice.status, 
                description=db_invoice.description,
                invoice_date=db_invoice.invoice_date,
                created_at=db_invoice.created_at
            )
        finally:
            db.close()

    @strawberry.mutation
    def reconcile(self, tenant_id: str) -> List[Match]:
        db = SessionLocal()
        try:
            matches = ReconciliationService.reconcile_tenant(db, tenant_id)
            return [
                Match(
                    id=m.id,
                    invoice_id=m.invoice_id,
                    bank_transaction_id=m.bank_transaction_id,
                    score=m.score,
                    status=m.status,
                    created_at=m.created_at
                ) for m in matches
            ]
        finally:
            db.close()

schema = strawberry.Schema(query=Query, mutation=Mutation)
