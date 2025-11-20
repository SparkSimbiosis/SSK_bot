"""Add clients table and project->client relation

Revision ID: 002_add_clients
Revises: 001_initial
Create Date: 2025-11-08 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import json


# revision identifiers, used by Alembic.
revision = "002_add_clients"
down_revision = "001_initial"
branch_labels = None
depends_on = None


def _json_type(bind):
    if bind.dialect.name == "postgresql":
        return postgresql.JSON(astext_type=sa.Text())
    return sa.Text()


def upgrade() -> None:
    bind = op.get_bind()
    json_type = _json_type(bind)

    # Create clients table
    op.create_table(
        "clients",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("contact_person", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=100), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_clients_id", "clients", ["id"], unique=False)
    op.create_index("ix_clients_user_id", "clients", ["user_id"], unique=False)

    # Add client_id to projects
    op.add_column("projects", sa.Column("client_id", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_projects_client_id_clients",
        "projects",
        "clients",
        ["client_id"],
        ["id"],
        ondelete="CASCADE",
    )

    # Create default client for existing users and bind projects
    users_table = sa.table(
        "users",
        sa.column("id", sa.Integer),
        sa.column("full_name", sa.String),
        sa.column("email", sa.String),
    )
    clients_table = sa.table(
        "clients",
        sa.column("id", sa.Integer),
        sa.column("user_id", sa.Integer),
        sa.column("name", sa.String),
        sa.column("contact_person", sa.String),
        sa.column("phone", sa.String),
        sa.column("email", sa.String),
    )
    projects_table = sa.table(
        "projects",
        sa.column("id", sa.Integer),
        sa.column("user_id", sa.Integer),
        sa.column("client_id", sa.Integer),
        sa.column("row_data", json_type),
    )

    conn = op.get_bind()
    users = list(conn.execute(sa.select(users_table.c.id, users_table.c.full_name)))
    for user_id, full_name in users:
        client_name = full_name or "Default Client"
        result = conn.execute(
            clients_table.insert().returning(clients_table.c.id),
            {
                "user_id": user_id,
                "name": client_name,
                "contact_person": None,
                "phone": None,
                "email": None,
            },
        )
        client_id = result.scalar()
        conn.execute(
            projects_table.update()
            .where(projects_table.c.user_id == user_id)
            .values(client_id=client_id)
        )

    # Ensure all projects have a client
    op.execute(
        """
        UPDATE projects
        SET client_id = (
            SELECT c.id FROM clients c
            WHERE c.user_id = projects.user_id
            ORDER BY c.id ASC
            LIMIT 1
        )
        WHERE client_id IS NULL
        """
    )

    # Set client_id to NOT NULL
    op.alter_column("projects", "client_id", nullable=False)

    # Normalize row_data to list format
    projects_stmt = sa.select(projects_table.c.id, projects_table.c.row_data)
    projects = list(conn.execute(projects_stmt))
    for project_id, row_data in projects:
        raw_value = row_data
        if isinstance(raw_value, str):
            try:
                raw_value = json.loads(raw_value)
            except json.JSONDecodeError:
                raw_value = None

        if raw_value is None:
            normalized = {"rows": []}
        elif isinstance(raw_value, list):
            normalized = {"rows": raw_value}
        elif isinstance(raw_value, dict) and "rows" in raw_value:
            normalized = raw_value
        else:
            normalized = {"rows": [raw_value]}
        conn.execute(
            projects_table.update()
            .where(projects_table.c.id == project_id)
            .values(row_data=normalized)
        )


def downgrade() -> None:
    # Drop foreign key and column
    op.drop_constraint("fk_projects_client_id_clients", "projects", type_="foreignkey")
    op.drop_column("projects", "client_id")

    # Drop clients table
    op.drop_index("ix_clients_user_id", table_name="clients")
    op.drop_index("ix_clients_id", table_name="clients")
    op.drop_table("clients")


