BEGIN;

INSERT INTO roles (code, name)
VALUES
    ('ADMIN', 'Admin'),
    ('PARTNER', 'Partner'),
    ('ASSOCIATE', 'Associate'),
    ('STAFF', 'Staff')
ON CONFLICT (code) DO UPDATE
SET
    name = EXCLUDED.name,
    updated_at = NOW();

INSERT INTO users (email, full_name, role_id, is_active)
SELECT 'admin.sample@firm.local', 'Admin Sample', r.id, TRUE
FROM roles r
WHERE r.code = 'ADMIN'
ON CONFLICT (email) DO UPDATE
SET
    full_name = EXCLUDED.full_name,
    role_id = EXCLUDED.role_id,
    is_active = EXCLUDED.is_active,
    updated_at = NOW();

INSERT INTO users (email, full_name, role_id, is_active)
SELECT 'partner.sample@firm.local', 'Partner Sample', r.id, TRUE
FROM roles r
WHERE r.code = 'PARTNER'
ON CONFLICT (email) DO UPDATE
SET
    full_name = EXCLUDED.full_name,
    role_id = EXCLUDED.role_id,
    is_active = EXCLUDED.is_active,
    updated_at = NOW();

INSERT INTO users (email, full_name, role_id, is_active)
SELECT 'associate.sample@firm.local', 'Associate Sample', r.id, TRUE
FROM roles r
WHERE r.code = 'ASSOCIATE'
ON CONFLICT (email) DO UPDATE
SET
    full_name = EXCLUDED.full_name,
    role_id = EXCLUDED.role_id,
    is_active = EXCLUDED.is_active,
    updated_at = NOW();

INSERT INTO users (email, full_name, role_id, is_active)
SELECT 'staff.sample@firm.local', 'Staff Sample', r.id, TRUE
FROM roles r
WHERE r.code = 'STAFF'
ON CONFLICT (email) DO UPDATE
SET
    full_name = EXCLUDED.full_name,
    role_id = EXCLUDED.role_id,
    is_active = EXCLUDED.is_active,
    updated_at = NOW();

COMMIT;
