"""Importable targets for the deferred-schema tests (never imported eagerly)."""

from pydantic import BaseModel
from pydantic.dataclasses import dataclass


class Item(BaseModel):
    """Small model with a typed field and a required field."""

    name: str
    value: float


class Other(BaseModel):
    """Sibling model, for union tests."""

    label: str


@dataclass
class Rec:
    """Small pydantic dataclass."""

    n: int
