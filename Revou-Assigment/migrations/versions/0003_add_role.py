"""Add role to users while preserving existing rows.

Revision ID: 0003_add_role
Revises: 0002_add_username
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_add_role"
down_revision = "0002_add_username"
branch_labels = None
depends_on = None


def upgrade():
    columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("users")}
    if "role" not in columns:
        op.add_column(
            "users",
            sa.Column("role", sa.String(length=30), server_default="customer", nullable=False),
        )
        op.alter_column("users", "role", server_default=None)


def downgrade():
    op.drop_column("users", "role")
