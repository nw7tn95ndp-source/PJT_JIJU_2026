import os
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///./test.db"
os.environ["ENCRYPTION_KEY"] = "Q0gwQ0owY2RsQ3hzNUxwMmtIa2ZsRzdvM25pRW5CT0N1YjE0SkxLVT0="

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def register_user(email: str, role: str):
    return client.post("/auth/register", json={"email": email, "password": "Password123!", "name": role, "role": role}).json()


def token(email: str):
    response = client.post("/auth/login", data={"username": email, "password": "Password123!"})
    return response.json()["access_token"]


def test_party_permissions_and_case_conflict_flow():
    admin = register_user("admin@test.com", "Admin")
    register_user("partner@test.com", "Partner")
    register_user("assoc@test.com", "Associate")
    register_user("staff@test.com", "Staff")

    assoc_token = token("assoc@test.com")
    create_party = client.post(
        "/parties",
        headers={"Authorization": f"Bearer {assoc_token}"},
        json={
            "kind": "개인", "display_name": "홍길동", "address": "서울", "representative_name": "홍길동",
            "business_number": "111", "resident_id": "900101-1234567", "phone": "010", "email": "h@test.com",
            "internal_owner": "내부", "client_contact": "담당", "memo": "", "trade_status": "진행"
        },
    )
    assert create_party.status_code == 403

    admin_token = token("admin@test.com")
    p1 = client.post("/parties", headers={"Authorization": f"Bearer {admin_token}"}, json={
        "kind": "법인", "display_name": "의뢰사", "address": "서울", "representative_name": "대표",
        "business_number": "123", "resident_id": "900101-1234567", "phone": "010", "email": "c@test.com",
        "internal_owner": "내부", "client_contact": "담당", "memo": "", "trade_status": "진행"
    }).json()
    p2 = client.post("/parties", headers={"Authorization": f"Bearer {admin_token}"}, json={
        "kind": "법인", "display_name": "상대사", "address": "부산", "representative_name": "상대대표",
        "business_number": "456", "resident_id": "910101-1234567", "phone": "010", "email": "o@test.com",
        "internal_owner": "내부", "client_contact": "담당", "memo": "", "trade_status": "진행"
    }).json()

    case = client.post("/cases", headers={"Authorization": f"Bearer {admin_token}"}, json={
        "case_title": "손해배상", "client_party_id": p1["id"], "opponent_party_id": p2["id"], "case_type": "송무",
        "work_type": "CIV", "assigned_partner_id": 2, "assigned_lawyer_id": 3, "retention_date": "2026-01-02",
        "status": "진행", "jurisdiction": "서울중앙지법", "external_case_number": "2026가합1", "internal_memo": ""
    })
    assert case.status_code == 200

    conflict = client.post("/conflicts/check", headers={"Authorization": f"Bearer {assoc_token}"}, params={"query": "의뢰"})
    assert conflict.status_code == 200
    assert len(conflict.json()) == 1

    full_rrn = client.get(f"/parties/{p1['id']}/resident-id/full", headers={"Authorization": f"Bearer {admin_token}"})
    assert full_rrn.status_code == 200
    assert full_rrn.json()["resident_id"].startswith("900101")
