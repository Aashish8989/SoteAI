"""initial schema

Revision ID: 001
Revises: 
Create Date: 2024-05-18 12:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    pass  # We use SQLAlchemy create_all for SQLite so Alembic here is just a stub for now. If this were a real postgres deployment we'd define the tables.
    
def downgrade() -> None:
    pass
