"""Store ordered attachment keys for posts."""

import sqlalchemy as sa

from alembic import op

revision = "d81c3d73b124"
down_revision = "c8269eb7b10f"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("posts", sa.Column("media", sa.JSON(), nullable=True))


def downgrade():
    op.drop_column("posts", "media")
