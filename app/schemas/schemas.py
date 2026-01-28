from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Tenant
class TenantCreate(BaseModel):
    name: str

class TenantResponse(BaseModel):
    id: str
    name: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Invoice
class InvoiceCreate(BaseModel):
    amount: float
    currency: str = "USD"
    invoice_date: Optional[datetime] = None
    description: Optional[str] = None
    vendor_id: Optional[str] = None
    invoice_number: Optional[str] = None

class InvoiceResponse(InvoiceCreate):
    id: str
    tenant_id: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Bank Transaction
class BankTransactionCreate(BaseModel):
    amount: float
    currency: str = "USD"
    posted_at: datetime
    description: Optional[str] = None
    external_id: Optional[str] = None

class BankTransactionResponse(BankTransactionCreate):
    id: str
    tenant_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Match
class MatchResponse(BaseModel):
    id: str
    invoice_id: str
    bank_transaction_id: str
    score: float
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class MatchConfirmRequest(BaseModel):
    pass # No body needed strictly, but good practice

# Import
class ImportTransactionsRequest(BaseModel):
    transactions: List[BankTransactionCreate]
