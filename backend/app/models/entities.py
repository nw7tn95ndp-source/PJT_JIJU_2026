from datetime import date, datetime
from enum import Enum
from sqlalchemy import Boolean, Date, DateTime, Enum as SQLEnum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class Role(str, Enum):
    ADMIN = "Admin"
    PARTNER = "Partner"
    ASSOCIATE = "Associate"
    STAFF = "Staff"


class TradeStatus(str, Enum):
    ACTIVE = "진행"
    CLOSED = "종결"
    HOLD = "보류"


class PartyKind(str, Enum):
    COMPANY = "법인"
    PERSON = "개인"


class CaseStatus(str, Enum):
    OPEN = "진행"
    PAUSED = "보류"
    CLOSED = "종결"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[Role] = mapped_column(SQLEnum(Role), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Party(Base):
    __tablename__ = "parties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kind: Mapped[PartyKind] = mapped_column(SQLEnum(PartyKind), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    representative_name: Mapped[str] = mapped_column(String(120), nullable=False)
    business_number: Mapped[str] = mapped_column(String(30), nullable=False)
    resident_id_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    phone: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    internal_owner: Mapped[str] = mapped_column(String(120), nullable=False)
    client_contact: Mapped[str] = mapped_column(String(120), nullable=False)
    memo: Mapped[str] = mapped_column(Text, default="")
    trade_status: Mapped[TradeStatus] = mapped_column(SQLEnum(TradeStatus), nullable=False)


class CaseCounter(Base):
    __tablename__ = "case_counters"
    __table_args__ = (UniqueConstraint("year", "work_type", name="uq_case_counter_year_type"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    work_type: Mapped[str] = mapped_column(String(20), nullable=False)
    last_sequence: Mapped[int] = mapped_column(Integer, default=0)


class Case(Base):
    __tablename__ = "cases"
    __table_args__ = (UniqueConstraint("jurisdiction", "external_case_number", name="uq_external_case"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    internal_case_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    case_number_locked: Mapped[bool] = mapped_column(Boolean, default=False)
    case_title: Mapped[str] = mapped_column(String(255), nullable=False)
    client_party_id: Mapped[int] = mapped_column(ForeignKey("parties.id"), nullable=False)
    opponent_party_id: Mapped[int] = mapped_column(ForeignKey("parties.id"), nullable=False)
    case_type: Mapped[str] = mapped_column(String(30), nullable=False)
    work_type: Mapped[str] = mapped_column(String(20), nullable=False)
    assigned_partner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    assigned_lawyer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    retention_date: Mapped[date] = mapped_column(Date, nullable=False)
    close_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[CaseStatus] = mapped_column(SQLEnum(CaseStatus), nullable=False)
    jurisdiction: Mapped[str] = mapped_column(String(120), nullable=False)
    external_case_number: Mapped[str] = mapped_column(String(120), nullable=False)
    internal_memo: Mapped[str] = mapped_column(Text, default="")
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)


class CaseACL(Base):
    __tablename__ = "case_acl"
    __table_args__ = (UniqueConstraint("case_id", "user_id", name="uq_case_acl"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)


class AccessRequest(Base):
    __tablename__ = "access_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), nullable=False)
    requester_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    reason: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    target_type: Mapped[str] = mapped_column(String(60), nullable=False)
    target_id: Mapped[str] = mapped_column(String(60), nullable=False)
    metadata: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
