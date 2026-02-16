from sqlalchemy import select
from app.db.session import SessionLocal
from app.core.security import hash_password
from app.models.entities import Role, User

USERS = [
    ("admin@law.local", "Admin User", Role.ADMIN),
    ("partner@law.local", "Partner User", Role.PARTNER),
    ("associate@law.local", "Associate User", Role.ASSOCIATE),
    ("staff@law.local", "Staff User", Role.STAFF),
]


def run():
    db = SessionLocal()
    for email, name, role in USERS:
        if db.execute(select(User).where(User.email == email)).scalar_one_or_none():
            continue
        db.add(User(email=email, name=name, role=role, password_hash=hash_password("Password123!")))
    db.commit()
    db.close()


if __name__ == "__main__":
    run()
