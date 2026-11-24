"""Port/adapter boundaries. Implementations here are MOCKS, not Salesforce/Cbill APIs."""
import os
import uuid
from typing import Protocol
from fastapi import HTTPException
from sqlalchemy.orm import Session
from .models import CRMRecord, BillingRecord


class CRMPort(Protocol):
    def provision(self, session: Session, account_id: str, fault: str | None) -> str: ...


class BillingPort(Protocol):
    def subscribe(self, session: Session, account_id: str, amount_cents: int, fault: str | None) -> str: ...


class SalesforceMockAdapter:
    def provision(self, session: Session, account_id: str, fault: str | None) -> str:
        if os.getenv("TEST_MODE") == "1" and fault == "crm_unavailable":
            raise HTTPException(503, detail="CRM simulated unavailable")
        provider_id = str(uuid.uuid4())
        session.add(CRMRecord(id=provider_id, account_id=account_id))
        return provider_id


class CbillMockAdapter:
    def subscribe(self, session: Session, account_id: str, amount_cents: int, fault: str | None) -> str:
        if os.getenv("TEST_MODE") == "1" and fault == "billing_unavailable":
            raise HTTPException(503, detail="Billing simulated unavailable")
        provider_id = str(uuid.uuid4())
        session.add(BillingRecord(id=provider_id, account_id=account_id, monthly_amount_cents=amount_cents))
        return provider_id


# For a real integration implement CRMPort/BillingPort, use credential vaults and
# a saga/outbox; a DB transaction CANNOT atomically roll back remote providers.
crm_adapter: CRMPort = SalesforceMockAdapter()
billing_adapter: BillingPort = CbillMockAdapter()
