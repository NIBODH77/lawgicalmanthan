"""Create consultation_inquiries and newsletter_subscribers tables.

Revision ID: 0001_initial_tables
Revises:
Create Date: 2026-12-28 16:52:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0001_initial_tables"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "consultation_inquiries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("phone", sa.String(length=30), nullable=False),
        sa.Column("address", sa.String(length=300), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("source_page", sa.String(length=60), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_consultation_inquiries_id"),
        "consultation_inquiries",
        ["id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_consultation_inquiries_email"),
        "consultation_inquiries",
        ["email"],
        unique=False,
    )
    op.create_index(
        op.f("ix_consultation_inquiries_status"),
        "consultation_inquiries",
        ["status"],
        unique=False,
    )

    op.create_table(
        "newsletter_subscribers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("subscribed_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_newsletter_subscribers_id"),
        "newsletter_subscribers",
        ["id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_newsletter_subscribers_email"),
        "newsletter_subscribers",
        ["email"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_newsletter_subscribers_email"), table_name="newsletter_subscribers")
    op.drop_index(op.f("ix_newsletter_subscribers_id"), table_name="newsletter_subscribers")
    op.drop_table("newsletter_subscribers")

    op.drop_index(op.f("ix_consultation_inquiries_status"), table_name="consultation_inquiries")
    op.drop_index(op.f("ix_consultation_inquiries_email"), table_name="consultation_inquiries")
    op.drop_index(op.f("ix_consultation_inquiries_id"), table_name="consultation_inquiries")
    op.drop_table("consultation_inquiries")
