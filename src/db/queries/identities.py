from .base import Base
from db import models


class Identity(Base[models.Identity]):
    def __init__(self, *ids: int):
        super().__init__(models.Identity, *ids)
