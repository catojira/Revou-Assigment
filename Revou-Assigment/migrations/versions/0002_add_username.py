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
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("users")}
    if "username" not in columns:
        op.add_column("users", sa.Column("username", sa.String(length=80), nullable=True))
    op.execute("UPDATE users SET username = split_part(email, '@', 1) || '_' || user_id WHERE username IS NULL")
    unique_columns = {tuple(item["column_names"]) for item in sa.inspect(bind).get_unique_constraints("users")}
    if ("username",) not in unique_columns:
        op.create_unique_constraint("users_username_key", "users", ["username"])
    username = next(column for column in sa.inspect(bind).get_columns("users") if column["name"] == "username")
    if username["nullable"]:
        op.alter_column("users", "username", nullable=False)


def downgrade():
    op.drop_constraint("users_username_key", "users", type_="unique")
    op.drop_column("users", "username")
