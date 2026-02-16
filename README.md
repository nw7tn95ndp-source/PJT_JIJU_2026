# Law Firm Case Management + Timesheet MVP (Stage 1)

## 포함 범위
- 인증(JWT + bcrypt)
- 고객/상대방(통합 테이블) + 주민번호 암호화 저장 및 전체 열람 감사로그
- 사건 생성/담당자/ACL(기본 비공개) + 내부 사건번호 자동생성
- Conflict Check + 검색어 해시 감사로그 + 열람권한 요청
- OpenAPI 문서(`/docs`), Alembic 마이그레이션, seed, 테스트, Docker Compose
- 이메일/스토리지 추상화 스캐폴딩

## 로컬 실행
```bash
docker compose up --build
```
- API: http://localhost:8000/docs
- Frontend: http://localhost:5173

## 개발 실행(백엔드)
```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload
```

## 테스트
```bash
cd backend
PYTHONPATH=. pytest -q
```

## 주요 환경변수
- `DATABASE_URL`
- `JWT_SECRET`
- `ENCRYPTION_KEY` (Fernet key)

## 운영 배포 가이드
### 온프레미스
- Docker Compose 기반 단일 노드부터 시작
- `ENCRYPTION_KEY`, `JWT_SECRET`를 Vault/HSM/OS keyring으로 외부 주입
- 파일 첨부는 `LocalStorageProvider`로 시작

### 클라우드
- DB는 managed PostgreSQL
- S3 호환 storage provider 구현 교체
- SendGrid provider 구현 교체

## 다음 단계(TimeSheet)
- 타임 입력/승인 워크플로우(Submitted/Approved/Rejected)
- 주간 제출 및 토 18시 독촉 스케줄러
- 수정/삭제 요청 + 파트너 승인 + 마감 후 Admin 재오픈
- 통계/엑셀 다운로드 권한 및 감사로그
