"""TelecomFlow: a local system-under-test for the reusable QA framework."""
import hashlib
import json
import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .db import Base, engine, get_db
from .models import Account, BillingRecord, Invoice, IdempotencyRecord, AuditEvent, CRMRecord
from .schemas import AccountCreate, AccountResponse, InvoiceResponse
from .integrations import crm_adapter, billing_adapter

PRICES_CENTS = {"basic": 4900, "pro": 9900, "enterprise": 19900}
STATIC = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="TelecomFlow - QA Demo API", version="1.0.0", lifespan=lifespan,
              description="Training-only system with MOCK Salesforce/Cbill adapters; not a real vendor API.")


def require_key(x_api_key: str | None = Header(default=None)):
    expected = os.getenv("DEMO_API_KEY", "demo-local-key")
    if x_api_key != expected:
        raise HTTPException(401, detail="Invalid API key")


def to_response(account: Account, crm_id: str, billing_id: str, invoice_id: str, amount: int):
    return AccountResponse(id=account.id, full_name=account.full_name, email=account.email,
                           plan=account.plan, status=account.status, crm_record_id=crm_id,
                           billing_record_id=billing_id, invoice_id=invoice_id,
                           amount_cents=amount)


def replay_account(db: Session, key: str | None, body_hash: str) -> JSONResponse | None:
    if not key:
        return None
    record = db.get(IdempotencyRecord, key)
    if record is None:
        return None
    if record.request_hash != body_hash:
        raise HTTPException(409, detail="Idempotency key reused with different payload")
    return JSONResponse(status_code=200, content=json.loads(record.response_json))


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC / "index.html")


@app.get("/app.css", include_in_schema=False)
def css():
    return FileResponse(STATIC / "app.css", media_type="text/css")


@app.get("/app.js", include_in_schema=False)
def js():
    return FileResponse(STATIC / "app.js", media_type="application/javascript")


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "service": "telecomflow-demo", "integrations": "mock"}


@app.post("/api/v1/accounts", response_model=AccountResponse, status_code=201,
          dependencies=[Depends(require_key)], tags=["accounts"])
def create_account(payload: AccountCreate, db: Session = Depends(get_db),
                   idempotency_key: str | None = Header(default=None, max_length=120),
                   x_demo_fault: str | None = Header(default=None)):
    body = payload.model_dump()
    body_hash = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    replay = replay_account(db, idempotency_key, body_hash)
    if replay is not None:
        return replay
    account = Account(id=str(uuid.uuid4()), **body)
    amount = PRICES_CENTS[payload.plan]
    try:
        db.add(account)
        db.flush()
        crm_id = crm_adapter.provision(db, account.id, x_demo_fault)
        billing_id = billing_adapter.subscribe(db, account.id, amount, x_demo_fault)
        invoice_id = str(uuid.uuid4())
        db.add(Invoice(id=invoice_id, account_id=account.id, amount_cents=amount))
        # Intentionally defective scenario; useful as a positive control for QA.
        if os.getenv("TEST_MODE") == "1" and x_demo_fault == "duplicate_invoice":
            db.flush()
            db.add(Invoice(id=str(uuid.uuid4()), account_id=account.id, amount_cents=amount))
        db.add(AuditEvent(id=str(uuid.uuid4()), account_id=account.id, event_type="account.created"))
        result = to_response(account, crm_id, billing_id, invoice_id, amount)
        if idempotency_key:
            db.add(IdempotencyRecord(key=idempotency_key, request_hash=body_hash,
                                     response_json=result.model_dump_json()))
        db.commit()
        return result
    except IntegrityError:
        db.rollback()
        replay = replay_account(db, idempotency_key, body_hash)
        if replay is not None:
            return replay
        if db.scalar(select(Account.id).where(Account.email == payload.email)) is not None:
            raise HTTPException(409, detail="Account email already exists")
        raise HTTPException(409, detail="Unique constraint violation")
    except Exception:
        db.rollback()
        raise


@app.get("/api/v1/accounts", dependencies=[Depends(require_key)], tags=["accounts"])
def list_accounts(db: Session = Depends(get_db), limit: int = Query(25, ge=1, le=100)):
    accounts = db.scalars(select(Account).order_by(Account.created_at.desc()).limit(limit)).all()
    return [{"id": a.id, "full_name": a.full_name, "email": a.email,
             "plan": a.plan, "status": a.status} for a in accounts]


@app.get("/api/v1/accounts/{account_id}", dependencies=[Depends(require_key)], tags=["accounts"])
def get_account(account_id: str, db: Session = Depends(get_db)):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(404, detail="Account not found")
    crm = db.scalar(select(CRMRecord).where(CRMRecord.account_id == account_id))
    billing = db.scalar(select(BillingRecord).where(BillingRecord.account_id == account_id))
    invoice = db.scalar(select(Invoice).where(Invoice.account_id == account_id)
                        .order_by(Invoice.created_at, Invoice.id).limit(1))
    if crm is None or billing is None or invoice is None:
        raise HTTPException(409, detail="Account provisioning is incomplete")
    return to_response(account, crm.id, billing.id, invoice.id, billing.monthly_amount_cents)


@app.get("/api/v1/accounts/{account_id}/invoices", response_model=list[InvoiceResponse],
         dependencies=[Depends(require_key)], tags=["billing"])
def invoices(account_id: str, db: Session = Depends(get_db)):
    if not db.get(Account, account_id):
        raise HTTPException(404, detail="Account not found")
    rows = db.scalars(select(Invoice).where(Invoice.account_id == account_id)
                            .order_by(Invoice.created_at, Invoice.id)).all()
    return [InvoiceResponse(id=i.id, account_id=i.account_id,
                            amount_cents=i.amount_cents, status=i.status) for i in rows]


@app.get("/api/v1/metrics", dependencies=[Depends(require_key)], tags=["observability"])
def metrics(db: Session = Depends(get_db)):
    return {"accounts": db.scalar(select(func.count()).select_from(Account)),
            "invoices": db.scalar(select(func.count()).select_from(Invoice)),
            "billing_total_cents": db.scalar(select(func.coalesce(func.sum(Invoice.amount_cents), 0)))}


@app.get("/api/v1/mock/salesforce/accounts/{account_id}",
         dependencies=[Depends(require_key)], tags=["integration-mocks"])
def mock_salesforce(account_id: str, db: Session = Depends(get_db)):
    rec = db.scalar(select(CRMRecord).where(CRMRecord.account_id == account_id))
    if not rec:
        raise HTTPException(404, detail="Mock CRM record not found")
    return {"Id": rec.id, "AccountId": rec.account_id, "_mock": True}


@app.get("/api/v1/mock/cbill/subscriptions/{account_id}",
         dependencies=[Depends(require_key)], tags=["integration-mocks"])
def mock_cbill(account_id: str, db: Session = Depends(get_db)):
    rec = db.scalar(select(BillingRecord).where(BillingRecord.account_id == account_id))
    if not rec:
        raise HTTPException(404, detail="Mock billing record not found")
    return {"id": rec.id, "account_id": rec.account_id, "amount_cents": rec.monthly_amount_cents,
            "_mock": True}
