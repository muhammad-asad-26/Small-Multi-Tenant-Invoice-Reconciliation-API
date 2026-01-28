from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models.models import Invoice
from app.schemas.schemas import InvoiceCreate, InvoiceResponse

router = APIRouter()

@router.post("/tenants/{tenant_id}/invoices", response_model=InvoiceResponse)
def create_invoice(tenant_id: str, invoice: InvoiceCreate, db: Session = Depends(get_db)):
    db_invoice = Invoice(
        id=str(uuid.uuid4()),
        tenant_id=tenant_id,
        **invoice.model_dump()
    )
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)
    return db_invoice

@router.get("/tenants/{tenant_id}/invoices", response_model=List[InvoiceResponse])
def list_invoices(
    tenant_id: str, 
    status: Optional[str] = None,
    vendor_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    stmt = select(Invoice).where(Invoice.tenant_id == tenant_id)
    if status:
        stmt = stmt.where(Invoice.status == status)
    if vendor_id:
        stmt = stmt.where(Invoice.vendor_id == vendor_id)
    
    return db.execute(stmt).scalars().all()

@router.delete("/tenants/{tenant_id}/invoices/{invoice_id}")
def delete_invoice(tenant_id: str, invoice_id: str, db: Session = Depends(get_db)):
    invoice = db.execute(
        select(Invoice).where(Invoice.id == invoice_id, Invoice.tenant_id == tenant_id)
    ).scalar_one_or_none()
    
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
        
    db.delete(invoice)
    db.commit()
    return {"status": "deleted"}
