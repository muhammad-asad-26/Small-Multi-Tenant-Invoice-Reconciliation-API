from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.models import Invoice, BankTransaction, Match
from datetime import timedelta
import uuid

class ReconciliationService:
    @staticmethod
    def reconcile_tenant(db: Session, tenant_id: str):
        # Fetch open invoices
        stmt_inv = select(Invoice).where(
            Invoice.tenant_id == tenant_id, 
            Invoice.status == "open"
        )
        invoices = db.execute(stmt_inv).scalars().all()

        # Fetch unmatched transactions (conceptually, or just all for now to find matches)
        # Ideally we filter out transactions that are already fully matched/reconciled
        # For simplicity, let's just fetch all and we will check existence of match later
        # Optimization: Add a status to BankTransaction or check non-existence of Match
        stmt_tx = select(BankTransaction).where(BankTransaction.tenant_id == tenant_id)
        transactions = db.execute(stmt_tx).scalars().all()

        matches_found = []

        for inv in invoices:
            for tx in transactions:
                score = 0.0
                reasons = []

                # Rule 1: Exact Amount Match (Strongest)
                if abs(inv.amount - tx.amount) < 0.01:
                    score += 50
                    reasons.append("Exact amount match")
                
                # Rule 2: Date Proximity (+/- 3 days)
                # Ensure timezone awareness compatibility
                if inv.invoice_date and tx.posted_at:
                    d1 = inv.invoice_date
                    d2 = tx.posted_at
                    # Make both naive for comparison
                    if d1.tzinfo:
                        d1 = d1.replace(tzinfo=None)
                    if d2.tzinfo:
                        d2 = d2.replace(tzinfo=None)
                        
                    delta = abs((d1 - d2).days)
                    if delta <= 3:
                        score += 30
                        reasons.append(f"Date match within {delta} days")
                
                # Rule 3: Description Similarity (Token set intersection)
                if inv.description and tx.description:
                    tokens_inv = set(inv.description.lower().split())
                    tokens_tx = set(tx.description.lower().split())
                    if tokens_inv.intersection(tokens_tx):
                        score += 20
                        reasons.append("Description similarity (shared words)")

                # If score is decent, propose a match
                if score >= 50:
                    # Check if match already exists
                    existing_match = db.execute(
                        select(Match).where(
                            Match.invoice_id == inv.id,
                            Match.bank_transaction_id == tx.id
                        )
                    ).scalar_one_or_none()

                    if not existing_match:
                        match_id = str(uuid.uuid4())
                        match_obj = Match(
                            id=match_id,
                            tenant_id=tenant_id,
                            invoice_id=inv.id,
                            bank_transaction_id=tx.id,
                            score=score,
                            status="proposed"
                        )
                        db.add(match_obj)
                        matches_found.append(match_obj)
        
        db.commit()
        return matches_found

    @staticmethod
    def confirm_match(db: Session, tenant_id: str, match_id: str):
        match_obj = db.execute(
            select(Match).where(Match.id == match_id, Match.tenant_id == tenant_id)
        ).scalar_one_or_none()

        if match_obj:
            match_obj.status = "confirmed"
            
            # Update Invoice Status
            invoice = db.execute(select(Invoice).where(Invoice.id == match_obj.invoice_id)).scalar_one_or_none()
            if invoice:
                invoice.status = "matched"
            
            db.commit()
            return match_obj
        return None
