"""add role to user

Revision ID: 1cb282759436
Revises: 38a74e016854
Create Date: 2026-12-30 14:16:43.170641

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '1cb282759436'
down_revision = '38a74e016854'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('role', sa.String(length=20), server_default='user', nullable=False))

def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('role')
    # ### end Alembic commands ###
