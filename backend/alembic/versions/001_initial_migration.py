"""Initial migration

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Detect database type
    bind = op.get_bind()
    is_postgres = bind.dialect.name == 'postgresql'
    
    # JSON type - PostgreSQL uses JSONB, SQLite uses TEXT
    if is_postgres:
        json_type = postgresql.JSON(astext_type=sa.Text())
    else:
        json_type = sa.Text()
    
    # ENUM types
    if is_postgres:
        userplan_enum = sa.Enum('FREE', 'PRO', 'ENTERPRISE', name='userplan', create_type=True)
        profiletype_enum = sa.Enum('FRAME', 'TRAVERSE', 'CROSSBAR', 'BOARD', name='profiletype', create_type=True)
        projectstatus_enum = sa.Enum('DRAFT', 'CALCULATED', 'DRAWING_GENERATING', 'COMPLETED', 'ERROR', name='projectstatus', create_type=True)
    else:
        # SQLite uses VARCHAR for ENUM
        userplan_enum = sa.String(20)
        profiletype_enum = sa.String(20)
        projectstatus_enum = sa.String(20)
    
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('plan', userplan_enum, nullable=True, server_default='FREE'),
        sa.Column('is_active', sa.String(length=1), nullable=False, server_default='Y'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    
    # Create profiles table
    op.create_table(
        'profiles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=100), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('type', profiletype_enum, nullable=False),
        sa.Column('max_load_kg', sa.Integer(), nullable=True),
        sa.Column('dimensions_json', json_type, nullable=True),
        sa.Column('material', sa.String(length=100), nullable=True),
        sa.Column('series', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code')
    )
    op.create_index('ix_profiles_code', 'profiles', ['code'], unique=True)
    
    # Create projects table
    op.create_table(
        'projects',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('status', projectstatus_enum, nullable=True, server_default='DRAFT'),
        sa.Column('row_data', json_type, nullable=False),
        sa.Column('calculation_result', json_type, nullable=True),
        sa.Column('excel_url', sa.String(length=500), nullable=True),
        sa.Column('pdf_url', sa.String(length=500), nullable=True),
        sa.Column('dxf_url', sa.String(length=500), nullable=True),
        sa.Column('png_url', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_projects_id', 'projects', ['id'], unique=False)
    
    # Create attachments table
    op.create_table(
        'attachments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('file_type', sa.String(length=20), nullable=True),
        sa.Column('s3_url', sa.String(length=500), nullable=False),
        sa.Column('file_name', sa.String(length=255), nullable=True),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_attachments_id', 'attachments', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_attachments_id', table_name='attachments')
    op.drop_table('attachments')
    op.drop_index('ix_projects_id', table_name='projects')
    op.drop_table('projects')
    op.drop_index('ix_profiles_code', table_name='profiles')
    op.drop_table('profiles')
    op.drop_index('ix_users_email', table_name='users')
    op.drop_table('users')
    
    # Drop ENUM types for PostgreSQL
    bind = op.get_bind()
    if bind.dialect.name == 'postgresql':
        op.execute('DROP TYPE IF EXISTS projectstatus')
        op.execute('DROP TYPE IF EXISTS profiletype')
        op.execute('DROP TYPE IF EXISTS userplan')
