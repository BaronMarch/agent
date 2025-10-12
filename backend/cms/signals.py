"""Signal handlers for CMS content events."""

from __future__ import annotations

import logging
from typing import Any

from django.core.cache import cache

from .events import (
    contact_info_changed_signal,
    content_archived_signal,
    content_published_signal,
)

logger = logging.getLogger(__name__)

_HANDLERS_REGISTERED = False


def _invalidate_cache(keys: list[str]):
    if not keys:
        return
    cache.delete_many(keys)


def _handle_content_published(sender: Any, event, **kwargs):
    cache_keys = [
        "content:pages",
        f"content:{event.content_type}:list",
        f"content:{event.content_type}:{event.object_id}",
    ]
    _invalidate_cache(cache_keys)
    logger.info("Content published: %s", event)


def _handle_content_archived(sender: Any, event, **kwargs):
    cache_keys = [
        "content:pages",
        f"content:{event.content_type}:list",
        f"content:{event.content_type}:{event.object_id}",
    ]
    _invalidate_cache(cache_keys)
    logger.info("Content archived: %s", event)


def _handle_contact_info_changed(sender: Any, event, **kwargs):
    cache_keys = ["content:contact:list"]
    _invalidate_cache(cache_keys)
    logger.info("Contact info changed: %s", event)


def register_handlers():
    global _HANDLERS_REGISTERED
    if _HANDLERS_REGISTERED:
        return

    content_published_signal.connect(_handle_content_published, dispatch_uid="cms_content_published")
    content_archived_signal.connect(_handle_content_archived, dispatch_uid="cms_content_archived")
    contact_info_changed_signal.connect(_handle_contact_info_changed, dispatch_uid="cms_contact_info_changed")

    _HANDLERS_REGISTERED = True
