"""Inputs are validated at trust boundaries, not only in browser JavaScript."""
import re
from typing import Literal
from pydantic import BaseModel, Field, field_validator

Plan = Literal["basic", "pro", "enterprise"]


class AccountCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(max_length=254)
    plan: Plan

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, v: str):
        name = v.strip()
        if len(name) < 2:
            raise ValueError("name must contain at least 2 visible characters")
        return name

    @field_validator("email")
    @classmethod
    def clean_email(cls, v: str):
        email = v.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValueError("invalid email format")
        return email


class AccountResponse(BaseModel):
    id: str
    full_name: str
    email: str
    plan: Plan
    status: str
    crm_record_id: str
    billing_record_id: str
    invoice_id: str
    amount_cents: int


class InvoiceResponse(BaseModel):
    id: str
    account_id: str
    amount_cents: int
    status: str
