"""create tables identities, location_associations

Revision ID: 30c532253f25
Revises: d519f4fd67ea
Create Date: 2026-11-23 05:41:39.940103

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlalchemy.sql as sql

# revision identifiers, used by Alembic.
revision: str = "30c532253f25"
down_revision: Union[str, Sequence[str], None] = "d519f4fd67ea"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    identities_table = op.create_table(
        "identities",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("city", sa.String(), nullable=True),
        sa.Column("country_id", sa.String(length=2), nullable=False),
        sa.Column(
            "details",
            sa.JSON(),
            server_default="{}",
            nullable=True,
            comment="Can include contact information, website, socials profiles, location details, etc.",
        ),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column(
            "normalized_name",
            sa.String(),
            nullable=False,
            comment="`name` column normalized to remove case, accents, punctuation",
        ),
        sa.ForeignKeyConstraint(["country_id"], ["countries.id"]),
        sa.PrimaryKeyConstraint("id"),
        comment="List of identities of coffee-related companies or people.",
    )

    op.create_table(
        "location_associations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("identity_id", sa.Integer(), nullable=False),
        sa.Column(
            "type",
            sa.String(),
            nullable=True,
            comment="type of location (e.g. roastery, coffeeshop, popup, restaurant)",
        ),
        sa.Column("is_public", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("name", sa.String(), nullable=True),
        sa.Column("address", sa.String(), nullable=True),
        sa.Column("address_detail", sa.String(), nullable=True),
        sa.Column("neighborhood", sa.String(), nullable=True),
        sa.Column("city", sa.String(), nullable=True),
        sa.Column("state", sa.String(), nullable=True),
        sa.Column("country_id", sa.String(length=2), nullable=False),
        sa.Column("date_opened", sa.DateTime(), nullable=True),
        sa.Column("date_closed", sa.DateTime(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=False, server_default="{}"),
        sa.ForeignKeyConstraint(["country_id"], ["countries.id"]),
        sa.ForeignKeyConstraint(["identity_id"], ["identities.id"], onupdate="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_location_associations")),
    )

    op.drop_column("roasters", "equipment_model")
    op.drop_column("roasters", "equipment_brand")
    op.drop_column("roasters", "equipment_capacity")
    op.drop_column("roasters", "city")
    op.drop_column("roasters", "state")
    op.drop_column("roasters", "country")
    op.drop_column("roasters", "details")
    op.drop_column("roasters", "name")
    op.drop_column("roasters", "normalized_name")
    op.create_foreign_key(
        None, "roasters", "identities", ["id"], ["id"], onupdate="CASCADE"
    )

    op.drop_column("service", "name")
    op.drop_column("service", "normalized_name")
    op.create_foreign_key(
        None, "service", "identities", ["id"], ["id"], onupdate="CASCADE"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column("roasters", sa.Column("name", sa.String))
    op.add_column("roasters", sa.Column("normalized_name", sa.String))
    op.add_column("roasters", sa.Column("city", sa.String))
    op.add_column("roasters", sa.Column("state", sa.String))
    op.add_column("roasters", sa.Column("country", sa.String))
    op.add_column("roasters", sa.Column("equipment_brand", sa.String))
    op.add_column("roasters", sa.Column("equipment_capacity", sa.Float))
    op.add_column("roasters", sa.Column("equipment_model", sa.String))
    op.add_column("roasters", sa.Column("details", sa.JSON))

    op.drop_constraint("fk_roasters_id_identities", "roasters")

    op.add_column("service", sa.Column("name", sa.String))
    op.add_column("service", sa.Column("normalized_name", sa.String))
    op.drop_constraint("fk_service_id_identities", "service")

    op.drop_table("location_associations")
    op.drop_table("identities")
