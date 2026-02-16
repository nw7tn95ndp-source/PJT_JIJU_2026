from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.security import create_access_token, get_fernet, hash_password, verify_password
from app.db.session import Base, engine, get_db
from app.models.entities import AccessRequest, Case, CaseACL, Party, Role, User
from app.schemas.common import CaseCreate, CaseOut, PartyCreate, PartyOut, TokenOut, UserCreate, UserOut
from app.services.audit import write_audit
from app.services.case_number import generate_internal_case_number
from app.services.conflict import hash_query, normalize_text

app = FastAPI(title="Lawfirm MVP API", version="0.1.0")
Base.metadata.create_all(bind=engine)


def _mask_rrn(value: str) -> str:
    return value[:6] + "-*******"


@app.post("/auth/register", response_model=UserOut)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if db.execute(select(User).where(User.email == payload.email)).scalar_one_or_none():
        raise HTTPException(400, "email exists")
    user = User(email=payload.email, password_hash=hash_password(payload.password), name=payload.name, role=payload.role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.execute(select(User).where(User.email == form.username)).scalar_one_or_none()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "invalid credentials")
    return TokenOut(access_token=create_access_token(str(user.id)))


@app.post("/parties", response_model=PartyOut)
def create_party(payload: PartyCreate, user: User = Depends(require_roles(Role.ADMIN, Role.PARTNER, Role.STAFF)), db: Session = Depends(get_db)):
    encrypted = get_fernet().encrypt(payload.resident_id.encode()).decode()
    party = Party(**payload.model_dump(exclude={"resident_id"}), resident_id_encrypted=encrypted)
    db.add(party)
    db.commit()
    db.refresh(party)
    write_audit(db, "party.create", "party", str(party.id), user.id)
    db.commit()
    return PartyOut(**party.__dict__, resident_id_masked=_mask_rrn(payload.resident_id))


@app.get("/parties", response_model=list[PartyOut])
def list_parties(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    parties = db.execute(select(Party)).scalars().all()
    out = []
    fernet = get_fernet()
    for p in parties:
        rrn = fernet.decrypt(p.resident_id_encrypted.encode()).decode()
        out.append(PartyOut(**p.__dict__, resident_id_masked=_mask_rrn(rrn)))
    return out


@app.get("/parties/{party_id}/resident-id/full")
def reveal_resident_id(party_id: int, user: User = Depends(require_roles(Role.ADMIN, Role.PARTNER)), db: Session = Depends(get_db)):
    party = db.get(Party, party_id)
    if not party:
        raise HTTPException(404, "not found")
    rrn = get_fernet().decrypt(party.resident_id_encrypted.encode()).decode()
    write_audit(db, "party.resident_id.full_view", "party", str(party_id), user.id)
    db.commit()
    return {"resident_id": rrn}


@app.post("/cases", response_model=CaseOut)
def create_case(payload: CaseCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    duplicate = db.execute(select(Case).where(Case.jurisdiction == payload.jurisdiction, Case.external_case_number == payload.external_case_number)).scalar_one_or_none()
    if duplicate:
        raise HTTPException(400, "external case already exists")
    case = Case(**payload.model_dump(), internal_case_number=generate_internal_case_number(db, payload.work_type), created_by_id=user.id)
    db.add(case)
    db.flush()

    acl_user_ids = {user.id, payload.assigned_partner_id, payload.assigned_lawyer_id}
    for uid in db.execute(select(User.id).where(User.role.in_([Role.ADMIN, Role.STAFF]))).scalars().all():
        acl_user_ids.add(uid)
    for uid in acl_user_ids:
        db.add(CaseACL(case_id=case.id, user_id=uid))

    write_audit(db, "case.create", "case", str(case.id), user.id)
    db.commit()
    db.refresh(case)
    return case


@app.patch("/cases/{case_id}/assign")
def change_assignment(case_id: int, assigned_partner_id: int, assigned_lawyer_id: int, user: User = Depends(require_roles(Role.ADMIN)), db: Session = Depends(get_db)):
    case = db.get(Case, case_id)
    if not case:
        raise HTTPException(404, "not found")
    case.assigned_partner_id = assigned_partner_id
    case.assigned_lawyer_id = assigned_lawyer_id
    for uid in [assigned_partner_id, assigned_lawyer_id]:
        exists = db.execute(select(CaseACL).where(CaseACL.case_id == case_id, CaseACL.user_id == uid)).scalar_one_or_none()
        if not exists:
            db.add(CaseACL(case_id=case_id, user_id=uid))
    write_audit(db, "case.assign.change", "case", str(case_id), user.id)
    db.commit()
    return {"ok": True}


@app.post("/cases/{case_id}/confirm")
def confirm_case_number(case_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    case = db.get(Case, case_id)
    if not case:
        raise HTTPException(404, "not found")
    acl = db.execute(select(CaseACL).where(CaseACL.case_id == case_id, CaseACL.user_id == user.id)).scalar_one_or_none()
    if not acl:
        raise HTTPException(403, "forbidden")
    case.case_number_locked = True
    db.commit()
    return {"ok": True}


@app.post("/conflicts/check")
def conflict_check(query: str, user: User = Depends(require_roles(Role.ADMIN, Role.PARTNER, Role.ASSOCIATE)), db: Session = Depends(get_db)):
    normalized = normalize_text(query)
    parties = db.execute(
        select(Party.id).where(
            or_(
                Party.display_name.ilike(f"%{query}%"),
                Party.representative_name.ilike(f"%{query}%"),
                Party.business_number == query,
            )
        )
    ).scalars().all()
    rows = []
    if parties:
        rows = db.execute(
            select(Case).where(or_(Case.client_party_id.in_(parties), Case.opponent_party_id.in_(parties)))
        ).scalars().all()
    write_audit(db, "conflict.check", "conflict", normalized[:32], user.id, metadata=f"query_hash={hash_query(query)};count={len(rows)}")
    db.commit()
    return [{"case_number": c.internal_case_number, "case_title": c.case_title, "partner_id": c.assigned_partner_id, "lawyer_id": c.assigned_lawyer_id} for c in rows]


@app.post("/cases/{case_id}/access-requests")
def request_access(case_id: int, reason: str = "", user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    req = AccessRequest(case_id=case_id, requester_id=user.id, reason=reason)
    db.add(req)
    write_audit(db, "case.access.request", "case", str(case_id), user.id)
    db.commit()
    return {"ok": True}
