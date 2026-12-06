from sqlalchemy import select

from .base import Base
from db import models
from db.queries.filters import LocationFilter, location_filter_clauses

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Self
    from sqlalchemy import Select


class Identity(Base[models.Identity]):
    def __init__(self, *ids: int):
        super().__init__(models.Identity, *ids)

    def filter_by_location(self, location_filter: dict) -> Self:
        if not location_filter:
            raise ValueError("Missing location filter.")

        self._join_targets.append(models.Location)
        self._filters.extend(location_filter_clauses(LocationFilter(**location_filter)))
        return self

    def locations(self, location_filter={}) -> Select[models.Location]:
        return (
            select(models.Location)
            .join(models.Identity)
            .where(
                models.Identity.id.in_(self.select(["id"])),
                *location_filter_clauses(LocationFilter(**location_filter)),
                models.Location.is_public,
            )
        )
