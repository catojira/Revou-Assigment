"""Replace the legacy password column with password_hash.

Revision ID: 0004_password_to_hash
Revises: 0003_add_role
"""
from alembic import op
import sqlalchemy as sa
from werkzeug.security import generate_password_hash


revision = "0004_password_to_hash"
down_revision = "0003_add_role"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("users")}

    # Some Checkpoint 1 databases already use password_hash. Leave that column
    # intact; the public Checkpoint 1 SQL has the older `password` name.
    if "password_hash" in columns:
        return
    if "password" not in columns:
        raise RuntimeError("users must contain either password or password_hash")

    op.add_column("users", sa.Column("password_hash", sa.Text(), nullable=True))

    rows = bind.execute(sa.text("SELECT user_id, password FROM users")).mappings().all()
    update_hash = sa.text(
        "UPDATE users SET password_hash = :password_hash WHERE user_id = :user_id"
    )

    for row in rows:
        old_value = row["password"]
        # Keep an existing Werkzeug hash as-is; hash legacy plaintext values.
        if old_value.startswith(("scrypt:", "pbkdf2:")):
            password_hash = old_value
        else:
            password_hash = generate_password_hash(old_value, method="pbkdf2:sha256")
        bind.execute(
            update_hash,
            {"password_hash": password_hash, "user_id": row["user_id"]},
        )

    op.alter_column("users", "password_hash", nullable=False)
    op.drop_column("users", "password")


def downgrade():
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("users")}
    if "password" in columns:
        return
    if "password_hash" not in columns:
        raise RuntimeError("users must contain password_hash before downgrade")

    op.add_column("users", sa.Column("password", sa.Text(), nullable=True))
    op.execute("UPDATE users SET password = password_hash")
    op.alter_column("users", "password", nullable=False)
    op.drop_column("users", "password_hash")
