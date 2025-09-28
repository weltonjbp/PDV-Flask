"""Adiciona codigo_barras_venda na tabela Venda

Revision ID: e0f1g2h3i4j5
Revises: e5d6f7a8b9c0
Create Date: 2025-09-28 09:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e0f1g2h3i4j5'
down_revision = 'e5d6f7a8b9c0' # Verifique se este é o ID da sua última migração
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('vendas', schema=None) as batch_op:
        batch_op.add_column(sa.Column('codigo_barras_venda', sa.String(length=100), nullable=True))
        batch_op.create_unique_constraint('uq_codigo_barras_venda', ['codigo_barras_venda'])

def downgrade():
    with op.batch_alter_table('vendas', schema=None) as batch_op:
        batch_op.drop_constraint('uq_codigo_barras_venda', type_='unique')
        batch_op.drop_column('codigo_barras_venda')