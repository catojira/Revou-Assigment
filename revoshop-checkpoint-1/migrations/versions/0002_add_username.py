"""Add unique usernames and backfill existing users from email.

Revision ID: 0002_add_username
Revises: 0001_checkpoint1
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_add_username"
down_revision = "0001_checkpoint1"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("username", sa.String(length=80), nullable=True))
    op.execute("UPDATE users SET username = split_part(email, '@', 1) || '_' || user_id WHERE username IS NULL")
    op.create_unique_constraint("users_username_key", "users", ["username"])
    op.alter_column("users", "username", nullable=False)


def downgrade():
    op.drop_constraint("users_username_key", "users", type_="unique")
    op.drop_column("users", "username")
