from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.entities import CaseCounter


def generate_internal_case_number(db: Session, work_type: str, today: date | None = None) -> str:
    today = today or date.today()
    year = today.year
    counter = db.execute(select(CaseCounter).where(CaseCounter.year == year, CaseCounter.work_type == work_type)).scalar_one_or_none()
    if not counter:
        counter = CaseCounter(year=year, work_type=work_type, last_sequence=0)
        db.add(counter)
        db.flush()
    counter.last_sequence += 1
    return f"{year}-{work_type}-{counter.last_sequence:03d}"
