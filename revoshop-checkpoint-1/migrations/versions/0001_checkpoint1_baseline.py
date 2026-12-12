"""Mark the existing Checkpoint 1 schema as the migration baseline.

Revision ID: 0001_checkpoint1
Revises: None
"""

revision = "0001_checkpoint1"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Checkpoint 1 tables are created by schema.sql; do not recreate them here.
    pass


def downgrade():
    # Baseline is intentionally not destructive.
    pass
