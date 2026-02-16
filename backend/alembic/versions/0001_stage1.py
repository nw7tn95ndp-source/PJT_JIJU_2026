"""stage1 tables

Revision ID: 0001
Revises:
Create Date: 2026-01-01
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def run_migrations() -> None:
    pass


def upgrade() -> None:
    op.create_table("users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("role", sa.Enum("ADMIN", "PARTNER", "ASSOCIATE", "STAFF", name="role"), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true"))
    )
    op.create_table("parties",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("kind", sa.Enum("COMPANY", "PERSON", name="partykind"), nullable=False),
        sa.Column("display_name", sa.String(255), nullable=False),
        sa.Column("address", sa.String(255), nullable=False),
        sa.Column("representative_name", sa.String(120), nullable=False),
        sa.Column("business_number", sa.String(30), nullable=False),
        sa.Column("resident_id_encrypted", sa.Text(), nullable=False),
        sa.Column("phone", sa.String(50), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("internal_owner", sa.String(120), nullable=False),
        sa.Column("client_contact", sa.String(120), nullable=False),
        sa.Column("memo", sa.Text(), nullable=False, server_default=""),
        sa.Column("trade_status", sa.Enum("ACTIVE", "CLOSED", "HOLD", name="tradestatus"), nullable=False),
    )
    op.create_table("case_counters",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("work_type", sa.String(20), nullable=False),
        sa.Column("last_sequence", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("year", "work_type", name="uq_case_counter_year_type"),
    )
    op.create_table("cases",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("internal_case_number", sa.String(30), nullable=False, unique=True),
        sa.Column("case_number_locked", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("case_title", sa.String(255), nullable=False),
        sa.Column("client_party_id", sa.Integer(), sa.ForeignKey("parties.id"), nullable=False),
        sa.Column("opponent_party_id", sa.Integer(), sa.ForeignKey("parties.id"), nullable=False),
        sa.Column("case_type", sa.String(30), nullable=False),
        sa.Column("work_type", sa.String(20), nullable=False),
        sa.Column("assigned_partner_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("assigned_lawyer_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("retention_date", sa.Date(), nullable=False),
        sa.Column("close_date", sa.Date(), nullable=True),
        sa.Column("status", sa.Enum("OPEN", "PAUSED", "CLOSED", name="casestatus"), nullable=False),
        sa.Column("jurisdiction", sa.String(120), nullable=False),
        sa.Column("external_case_number", sa.String(120), nullable=False),
        sa.Column("internal_memo", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_by_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.UniqueConstraint("jurisdiction", "external_case_number", name="uq_external_case"),
    )
    op.create_table("case_acl",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("case_id", sa.Integer(), sa.ForeignKey("cases.id"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.UniqueConstraint("case_id", "user_id", name="uq_case_acl"),
    )
    op.create_table("access_requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("case_id", sa.Integer(), sa.ForeignKey("cases.id"), nullable=False),
        sa.Column("requester_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_table("audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("target_type", sa.String(60), nullable=False),
        sa.Column("target_id", sa.String(60), nullable=False),
        sa.Column("metadata", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("access_requests")
    op.drop_table("case_acl")
    op.drop_table("cases")
    op.drop_table("case_counters")
    op.drop_table("parties")
    op.drop_table("users")
