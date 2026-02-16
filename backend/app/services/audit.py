from sqlalchemy.orm import Session
from app.models.entities import AuditLog


def write_audit(db: Session, action: str, target_type: str, target_id: str, actor_id: int | None, metadata: str = ""):
    db.add(AuditLog(action=action, target_type=target_type, target_id=target_id, actor_id=actor_id, metadata=metadata))
