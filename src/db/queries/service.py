from sqlalchemy import select
from db import models, queries
from db.queries.filters import LocationFilter, location_filter_clauses

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy import Select


class Service(queries.Identity):
    def __init__(self, *ids: int):
        super().__init__(*ids)
        self._join_targets.append(models.Service)
