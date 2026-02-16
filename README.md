# PJT_JIJU_2026

## DB 1단계 스키마/시드 적용 방법

아래 SQL은 PostgreSQL 기준으로 작성되었습니다.

- 마이그레이션: `db/migrations/001_stage1_schema.sql`
- 시드: `db/seeds/001_seed_roles_and_sample_users.sql`

### 1) 마이그레이션 실행

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/migrations/001_stage1_schema.sql
```

### 2) 시드 실행 (Admin/Partner/Associate/Staff 샘플 계정)

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/seeds/001_seed_roles_and_sample_users.sql
```

### 3) 확인 쿼리 예시

```sql
SELECT r.code, r.name, u.email, u.full_name
FROM users u
JOIN roles r ON r.id = u.role_id
ORDER BY r.id;
```

## 생성된 테이블

- `roles`
- `users`
- `parties`
- `cases`
- `case_acl`
- `conflict_logs`
- `audit_logs`
- `access_requests`
