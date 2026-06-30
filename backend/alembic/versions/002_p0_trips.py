"""P0 trips and itinerary_plans tables

Revision ID: 002_p0_trips
Revises: 6b076595a486
Create Date: 2026-06-19

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "002_p0_trips"
down_revision: Union[str, Sequence[str], None] = "6b076595a486"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Extend users table
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(sa.Column("name", sa.String(), nullable=True))
        batch_op.add_column(sa.Column("email_verified", sa.Boolean(), server_default="0", nullable=True))

    op.create_table(
        "trips",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("destination", sa.String(), nullable=False),
        sa.Column("budget_inr", sa.Integer(), nullable=True),
        sa.Column("days", sa.Integer(), nullable=False),
        sa.Column("original_query", sa.Text(), nullable=False),
        sa.Column("parsed_query", sa.JSON(), nullable=True),
        sa.Column("travel_intelligence", sa.JSON(), nullable=True),
        sa.Column("selected_plan_type", sa.String(), server_default="balanced", nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_trips_id"), "trips", ["id"], unique=False)

    op.create_table(
        "itinerary_plans",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("trip_id", sa.Integer(), nullable=False),
        sa.Column("plan_type", sa.String(), nullable=False),
        sa.Column("itinerary_data", sa.JSON(), nullable=False),
        sa.Column("cost_breakdown", sa.JSON(), nullable=True),
        sa.Column("weather_data", sa.JSON(), nullable=True),
        sa.Column("is_selected", sa.Boolean(), server_default="1", nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=True),
        sa.ForeignKeyConstraint(["trip_id"], ["trips.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_itinerary_plans_id"), "itinerary_plans", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_itinerary_plans_id"), table_name="itinerary_plans")
    op.drop_table("itinerary_plans")
    op.drop_index(op.f("ix_trips_id"), table_name="trips")
    op.drop_table("trips")

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_column("email_verified")
        batch_op.drop_column("name")
