from db import models, queries


class Roaster(queries.Identity):
    def __init__(self, *ids: int):
        super().__init__(*ids)
        self._join_targets.append(models.Roaster)
