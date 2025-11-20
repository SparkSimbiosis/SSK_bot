"""Add comment fields to clients and projects

Revision ID: 003_add_comment_fields
Revises: 002_add_clients
Create Date: 2025-01-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "003_add_comment_fields"
down_revision = "002_add_clients"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add comment field to clients table
    op.add_column("clients", sa.Column("comment", sa.String(length=2000), nullable=True))
    
    # Add comment field to projects table
    op.add_column("projects", sa.Column("comment", sa.String(length=2000), nullable=True))


def downgrade() -> None:
    # Remove comment field from projects table
    op.drop_column("projects", "comment")
    
    # Remove comment field from clients table
    op.drop_column("clients", "comment")

