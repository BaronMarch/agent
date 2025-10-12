"""Lazy exports for content workflow services."""

from __future__ import annotations

from importlib import import_module
from typing import Any, List

from django import setup as django_setup
from django.apps import apps

_CONTENT_MODULE = None
_EXPORTED_NAMES = [
    "ContentWorkflowError",
    "WorkflowContext",
    "submit_for_review",
    "approve_content",
    "reject_content",
    "publish_content",
    "archive_content",
    "contact_info_changed",
]

__all__ = list(_EXPORTED_NAMES)


def _load_content_module():
    global _CONTENT_MODULE
    if _CONTENT_MODULE is None:
        if not apps.ready:
            django_setup()
        _CONTENT_MODULE = import_module("cms.services.content")
    return _CONTENT_MODULE


def __getattr__(name: str) -> Any:
    if name in _EXPORTED_NAMES:
        module = _load_content_module()
        return getattr(module, name)
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")


def __dir__() -> List[str]:
    return sorted(set(__all__))
