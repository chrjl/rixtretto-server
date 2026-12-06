from sqlalchemy import select, Select
from db import models
from db.queries.filters import NameFilter, name_filter_clauses

from typing import TYPE_CHECKING, TypeVar, Type, Generic, Sequence, cast, NamedTuple

if TYPE_CHECKING:
    from typing import Self
    from sqlalchemy import ColumnElement


T = TypeVar("T", bound=models.Base)


class JoinArgs(NamedTuple):
    target: type[models.Base]
    onclause: ColumnElement[bool] | None = None
    isouter: bool = False
    full: bool = False


class Base(Generic[T]):
    def __init__(
        self,
        model: Type[T],
        *ids: tuple[str | int] | str | int,
        pkey: str = "id",
    ):
        self._model = model
        self._filters: list[ColumnElement] = []
        self._join_targets: list[type[models.Base] | tuple] = []
        self._pkey: str = pkey

        if ids:
            self.filter_by_pkey(ids, pkey=pkey)

    def select(
        self,
        columns: list[str] | None = None,
    ) -> Select[T]:
        query = (
            select(self._model)
            if columns is None
            else cast(Select[T], (select(*[getattr(self._model, c) for c in columns])))
        )

        for join_target in self._join_targets:
            if isinstance(join_target, tuple):
                query = query.join(**JoinArgs(*join_target)._asdict())
            else:
                query = query.join(join_target)

        return query.group_by(getattr(self._model, self._pkey)).where(*self._filters)

    def get(self, attribute: str, cols: list[str] | None = None):
        if cols is not None:
            return getattr(self, attribute)(cols)

        return getattr(self, attribute)()

    def filter_by_pkey(
        self,
        ids: Sequence[tuple[str | int] | str | int] | Select[tuple[T]],
        pkey: str = "id",
    ) -> Self:
        self._filters.append(getattr(self._model, pkey).in_(ids))

        return self

    def filter_by_name(
        self,
        name_filter,
        name_column: str = "normalized_name",
        normalize: bool = True,
    ) -> Self:
        self._filters.extend(
            name_filter_clauses(
                model=self._model,
                name_filter=NameFilter(**name_filter),
                name_column=name_column,
                normalize=normalize,
            )
        )

        return self
