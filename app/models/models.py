from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy import String, ForeignKey, Float, DateTime, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[str] = mapped_column(String, primary_key=True, index=True) # UUID usually
    name: Mapped[str] = mapped_column(String, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    invoices: Mapped[List["Invoice"]] = relationship(back_populates="tenant")
    transactions: Mapped[List["BankTransaction"]] = relationship(back_populates="tenant")
    vendors: Mapped[List["Vendor"]] = relationship(back_populates="tenant")
    matches: Mapped[List["Match"]] = relationship(back_populates="tenant")


class Vendor(Base):
    __tablename__ = "vendors"

    id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), index=True)
    name: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    tenant: Mapped["Tenant"] = relationship(back_populates="vendors")
    invoices: Mapped[List["Invoice"]] = relationship(back_populates="vendor")


class Invoice(Base):
    __tablename__ = "invoices"

    id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), index=True)
    vendor_id: Mapped[Optional[str]] = mapped_column(ForeignKey("vendors.id"), nullable=True)
    invoice_number: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String, default="USD")
    invoice_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default="open") # open, matched, paid
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    tenant: Mapped["Tenant"] = relationship(back_populates="invoices")
    vendor: Mapped["Vendor"] = relationship(back_populates="invoices")
    matches: Mapped[List["Match"]] = relationship(back_populates="invoice")


class BankTransaction(Base):
    __tablename__ = "bank_transactions"

    id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), index=True)
    external_id: Mapped[Optional[str]] = mapped_column(String, index=True, nullable=True)
    amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String, default="USD")
    description: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    posted_at: Mapped[datetime] = mapped_column(DateTime) # Date/Time of transaction
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    tenant: Mapped["Tenant"] = relationship(back_populates="transactions")
    matches: Mapped[List["Match"]] = relationship(back_populates="transaction")


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), index=True)
    invoice_id: Mapped[str] = mapped_column(ForeignKey("invoices.id"), index=True)
    bank_transaction_id: Mapped[str] = mapped_column(ForeignKey("bank_transactions.id"), index=True)
    score: Mapped[float] = mapped_column(Float) # 0.0 to 100.0 or similar
    status: Mapped[str] = mapped_column(String, default="proposed") # proposed, confirmed, rejected
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    tenant: Mapped["Tenant"] = relationship(back_populates="matches")
    invoice: Mapped["Invoice"] = relationship(back_populates="matches")
    transaction: Mapped["BankTransaction"] = relationship(back_populates="matches")

class IdempotencyRecord(Base):
    __tablename__ = "idempotency_records"
    
    key: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    # We might store a hash of the payload to ensure it matches if the key is reused
    payload_hash: Mapped[str] = mapped_column(String)
    # Store result to return safely
    response_code: Mapped[int] = mapped_column(Integer)
    response_body: Mapped[str] = mapped_column(String, nullable=True) # JSON string
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
