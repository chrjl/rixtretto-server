from sqlalchemy import select
from db import models, queries
from db.queries.subqueries import suborigins_cte
from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy import Select


class Country(Base[models.Country]):
    def __init__(self, *ids: str):
        super().__init__(models.Country, *ids)

    def filter_by_name(
        self, name_filter, name_column: str = "name", normalize: bool = False
    ):
        return super().filter_by_name(name_filter, name_column, normalize=False)

    def origin(self):
        """List of `Origin` objects directly corresponding to `Country`.

        See also: `suborigins`
        """

        return select(models.Origin).where(
            models.Origin.id.in_(self.select(["origin_id"]))
        )

    def suborigins(self):
        """List of suborigin `Origin` objects of a `Country`, inclusive."""
        pass

    def roasters(self) -> Select[models.Identity]:
        return (
            select(models.Identity)
            .join_from(
                models.Identity,
                models.Country,
                models.Identity.country_id == models.Country.id,
            )
            .join_from(
                models.Identity,
                models.Roaster,
                models.Roaster.id == models.Identity.id
            )
            .where(models.Country.id.in_(self.select(["id"])))
        )

    def roasted_coffees(self) -> Select[tuple[models.RoastedCoffee]]:
        """
        List of `RoastedCoffee` objects that have components from a `Country`,
        including its subregions.

        Resolves both generic origin components (unknown specific green coffee)
        and origins of known green coffee components.
        """

        return (
            queries.Origin()
            .filter_by_pkey(select(suborigins_cte(self.select(["origin_id"]))))
            .get("roasted_coffees")
        )

    def green_coffees(self) -> Select[tuple[models.GreenCoffee]]:
        """List of `GreenCoffee` objects of a `Country`, including its suborigins."""

        return (
            queries.Origin()
            .filter_by_pkey(select(suborigins_cte(self.select(["origin_id"]))))
            .get("green_coffees")
        )
