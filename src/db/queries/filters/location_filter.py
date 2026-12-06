from sqlalchemy import func
from api.types import BaseModel
from pydantic import MISSING

from db import models
from db.utilities import normalized_text

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy import ColumnElement


class LocationFilter(BaseModel):
    neighborhood: str | MISSING = MISSING
    city: str | MISSING = MISSING
    state: str | MISSING = MISSING
    country_id: str | MISSING = MISSING


def location_filter_clauses(location_filter: LocationFilter) -> list[ColumnElement]:
    filter_clauses: list[ColumnElement] = []

    if (neighborhood := location_filter.neighborhood) is not MISSING:
        filter_clauses.append(
            func.lower(models.Location.neighborhood).like(
                normalized_text(neighborhood, remove_spaces=False) + "%"
            ),
        )

    if (city := location_filter.city) is not MISSING:
        filter_clauses.append(
            func.lower(models.Location.city).like(
                normalized_text(city, remove_spaces=False) + "%"
            ),
        )

    if (state := location_filter.state) is not MISSING:
        filter_clauses.append(
            func.lower(models.Location.state).like(
                normalized_text(state, remove_spaces=False) + "%"
            ),
        )

    if (country_id := location_filter.country_id) is not MISSING:
        filter_clauses.append(
            func.lower(models.Location.country_id).like(
                normalized_text(country_id, remove_spaces=False) + "%"
            ),
        )

    return filter_clauses
