
"""add generic import history fields

Revision ID: 8a45056bbd22
Revises: 58c40da627bf
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "8a45056bbd22"
down_revision: Union[str, Sequence[str], None] = "58c40da627bf"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add generic record identifier to import errors.
    op.add_column(
        "import_batch_errors",
        sa.Column(
            "record_identifier",
            sa.String(length=255),
            nullable=True,
        ),
    )

    # 2. Add total_records as nullable initially.
    op.add_column(
        "import_batches",
        sa.Column(
            "total_records",
            sa.Integer(),
            nullable=True,
        ),
    )

    # 3. Backfill existing records from legacy total_orders.
    op.execute(
        """
        UPDATE import_batches
        SET total_records = total_orders
        """
    )

    # 4. Make total_records non-nullable.
    op.alter_column(
        "import_batches",
        "total_records",
        existing_type=sa.Integer(),
        nullable=False,
    )


def downgrade() -> None:
    op.drop_column(
        "import_batches",
        "total_records",
    )

    op.drop_column(
        "import_batch_errors",
        "record_identifier",
    )
