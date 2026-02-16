from pydantic import BaseModel, EmailStr, Field
from datetime import date
from app.models.entities import CaseStatus, PartyKind, TradeStatus


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    email: EmailStr
    name: str
    role: str

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10)
    name: str
    role: str


class PartyCreate(BaseModel):
    kind: PartyKind
    display_name: str
    address: str
    representative_name: str
    business_number: str
    resident_id: str
    phone: str
    email: EmailStr
    internal_owner: str
    client_contact: str
    memo: str = ""
    trade_status: TradeStatus


class PartyOut(BaseModel):
    id: int
    kind: PartyKind
    display_name: str
    address: str
    representative_name: str
    business_number: str
    resident_id_masked: str
    phone: str
    email: EmailStr
    internal_owner: str
    client_contact: str
    memo: str
    trade_status: TradeStatus

    class Config:
        from_attributes = True


class CaseCreate(BaseModel):
    case_title: str
    client_party_id: int
    opponent_party_id: int
    case_type: str
    work_type: str
    assigned_partner_id: int
    assigned_lawyer_id: int
    retention_date: date
    close_date: date | None = None
    status: CaseStatus
    jurisdiction: str
    external_case_number: str
    internal_memo: str = ""


class CaseOut(BaseModel):
    id: int
    internal_case_number: str
    case_number_locked: bool
    case_title: str
    assigned_partner_id: int
    assigned_lawyer_id: int
    status: CaseStatus

    class Config:
        from_attributes = True
