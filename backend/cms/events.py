from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from django.dispatch import Signal


@dataclass(frozen=True)
class ContentPublished:
    content_type: str
    object_id: str
    published_at: datetime
    published_by: Any


@dataclass(frozen=True)
class ContentArchived:
    content_type: str
    object_id: str
    archived_at: datetime
    archived_by: Any
    reason: str | None = None


@dataclass(frozen=True)
class ContactInfoChanged:
    object_id: str
    changed_at: datetime
    changed_by: Any
    fields: list[str]


content_published_signal = Signal()
content_archived_signal = Signal()
contact_info_changed_signal = Signal()
