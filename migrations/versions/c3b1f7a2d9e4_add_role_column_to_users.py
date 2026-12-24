"""add role column to users

Revision ID: c3b1f7a2d9e4
Revises: 9e708f0af855
Create Date: 2026-12-24 22:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c3b1f7a2d9e4'
down_revision = '9e708f0af855'
branch_labels = None
depends_on = None


def upgrade():
    # server_default membuat semua baris lama otomatis berisi 'customer'
    op.add_column(
        'users',
        sa.Column('role', sa.String(length=20), server_default='customer', nullable=False),
    )


def downgrade():
    op.drop_column('users', 'role')
