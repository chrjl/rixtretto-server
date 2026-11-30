from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .utilities import representation, getdeepattr

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .identities import Location, Identity
    from .coffees import RoastedCoffee


class Roaster(Base):
    """Objects from the `roasters` table.

    Required attributes:
        id: PK, FK (identities.id)
        name(str): name of the roaster

    Relationships:
        identity(Identity)
        locations(list[Location]): via association
        coffees(list[RoastedCoffee])

    """

    __tablename__ = "roasters"
    __table_args__ = {
        "comment": "Identity information of companies, people, or users that roast coffees."
    }

    id: Mapped[int] = mapped_column(
        ForeignKey("identities.id", onupdate="CASCADE"), primary_key=True
    )

    identity: Mapped[Identity] = relationship(back_populates="roaster")
    locations: Mapped[list[Location]] = relationship(
        secondary="identities", viewonly=True
    )
    coffees: Mapped[list["RoastedCoffee"]] = relationship(back_populates="roaster")

    def __repr__(self):
        fields = {
            "id": getattr(self, "id", None),
            "name": getdeepattr(self, "identity.name", None),
        }

        return representation("Roaster", fields)
