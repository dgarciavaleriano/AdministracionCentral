"""anadir metadatos a documents"""

from alembic import op
import sqlalchemy as sa


revision = 'b6d3e7a91f20'
down_revision = 'e0bce9482ba2'


def upgrade():
    op.add_column('documents', sa.Column('file_path', sa.String(), nullable=True))
    op.add_column('documents', sa.Column('fecha_boe', sa.String(), nullable=True))
    op.add_column('documents', sa.Column('tipo', sa.String(), nullable=True))
    op.add_column('documents', sa.Column('tamaño', sa.String(), nullable=True))
    op.add_column('documents', sa.Column('estado', sa.String(), nullable=True))


def downgrade():
    op.drop_column('documents', 'estado')
    op.drop_column('documents', 'tamaño')
    op.drop_column('documents', 'tipo')
    op.drop_column('documents', 'fecha_boe')
    op.drop_column('documents', 'file_path')
