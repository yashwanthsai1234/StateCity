"""Data models for parsed municipal code sections and bill provisions."""

from dataclasses import dataclass, field, asdict
from typing import Optional
import json


@dataclass
class MunicipalSection:
    """A single section from the Mountain View municipal code."""
    id: str
    title: str
    subtitle: str
    chapter: str
    division: str
    domain: str
    content: str
    url: str
    word_count: int

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "MunicipalSection":
        return cls(**d)

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_json(cls, s: str) -> "MunicipalSection":
        return cls.from_dict(json.loads(s))


@dataclass
class BillProvision:
    """A single provision from a state bill."""
    id: str
    bill: str
    section_ref: str
    type: str  # MANDATE | PROHIBITION | PREEMPTION | DEFINITION | FINDING
    text: str
    keywords: list = field(default_factory=list)
    gov_code_section: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "BillProvision":
        return cls(**d)

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_json(cls, s: str) -> "BillProvision":
        return cls.from_dict(json.loads(s))

    @property
    def is_operative(self) -> bool:
        """Returns True if this provision creates legal obligations."""
        return self.type in ("MANDATE", "PROHIBITION", "PREEMPTION")
