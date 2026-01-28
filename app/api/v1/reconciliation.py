from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models.models import Match, Invoice, BankTransaction
from app.schemas.schemas import MatchResponse, MatchConfirmRequest
from app.services.reconciliation import ReconciliationService


router = APIRouter()

@router.post("/tenants/{tenant_id}/reconcile", response_model=List[MatchResponse])
def run_reconciliation(tenant_id: str, db: Session = Depends(get_db)):
    matches = ReconciliationService.reconcile_tenant(db, tenant_id)
    return matches

@router.post("/tenants/{tenant_id}/matches/{match_id}/confirm", response_model=MatchResponse)
def confirm_match(tenant_id: str, match_id: str, db: Session = Depends(get_db)):
    match = ReconciliationService.confirm_match(db, tenant_id, match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


