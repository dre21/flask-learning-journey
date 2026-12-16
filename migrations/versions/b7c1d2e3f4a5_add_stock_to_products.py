"""add stock to products

Revision ID: b7c1d2e3f4a5
Revises: 989059fee965
Create Date: 2026-12-16 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b7c1d2e3f4a5'
down_revision = '989059fee965'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('products', sa.Column('stock', sa.Integer(), nullable=False, server_default='0'))
    # existing rows flagged in_stock keep a usable quantity of 0 until updated;
    # keep the flag consistent with the new column
    op.execute("UPDATE products SET in_stock = FALSE")


def downgrade():
    op.drop_column('products', 'stock')
