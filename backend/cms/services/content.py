from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional, TypeVar

from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from django.utils import timezone

from ..models import (
    About,
    ContactInfo,
    ContentAuditLog,
    ContentStatus,
    HomeContent,
    Page,
)
from ..events import (
    ContactInfoChanged,
    ContentArchived,
    ContentPublished,
    contact_info_changed_signal,
    content_archived_signal,
    content_published_signal,
)

ContentModelT = TypeVar(
    "ContentModelT", Page, About, HomeContent, ContactInfo
)


@dataclass
class WorkflowContext:
    content: ContentModelT
    actor: Any
    notes: str = ""


class ContentWorkflowError(Exception):
    """Raised when workflow state transition is invalid."""


def _log_action(
    *,
    content: ContentModelT,
    actor,
    action: str,
    from_status: Optional[str],
    to_status: Optional[str],
    notes: str = "",
) -> ContentAuditLog:
    content_type = ContentType.objects.get_for_model(content.__class__)
    return ContentAuditLog.objects.create(
        content_type=f"{content_type.app_label}.{content_type.model}",
        object_id=str(content.pk),
        action=action,
        from_status=from_status or "",
        to_status=to_status or "",
        performed_by=actor,
        notes=notes,
    )


@transaction.atomic
def submit_for_review(context: WorkflowContext) -> ContentModelT:
    content = context.content
    actor = context.actor

    if content.status not in {ContentStatus.DRAFT, ContentStatus.APPROVED}:
        raise ContentWorkflowError("当前状态不可提交审核")

    previous_status = content.status
    content.status = ContentStatus.IN_REVIEW
    content.submitted_by = actor
    content.reviewed_at = None
    content.reject_reason = ""
    content.save(update_fields=[
        "status",
        "submitted_by",
        "reviewed_at",
        "reject_reason",
        "updated_at",
    ])

    _log_action(
        content=content,
        actor=actor,
        action="submit_for_review",
        from_status=previous_status,
        to_status=content.status,
        notes=context.notes,
    )
    return content


@transaction.atomic
def approve_content(context: WorkflowContext) -> ContentModelT:
    content = context.content
    actor = context.actor

    if content.status != ContentStatus.IN_REVIEW:
        raise ContentWorkflowError("仅审核中的内容可以批准")

    previous_status = content.status
    content.status = ContentStatus.APPROVED
    content.approved_by = actor
    content.reviewed_at = timezone.now()
    content.reject_reason = ""
    content.save(update_fields=[
        "status",
        "approved_by",
        "reviewed_at",
        "reject_reason",
        "updated_at",
    ])

    _log_action(
        content=content,
        actor=actor,
        action="approve",
        from_status=previous_status,
        to_status=content.status,
        notes=context.notes,
    )

    return content


@transaction.atomic
def reject_content(context: WorkflowContext) -> ContentModelT:
    content = context.content
    actor = context.actor

    if content.status != ContentStatus.IN_REVIEW:
        raise ContentWorkflowError("仅审核中的内容可以驳回")

    if not context.notes:
        raise ContentWorkflowError("驳回需要提供原因")

    previous_status = content.status
    content.status = ContentStatus.DRAFT
    content.approved_by = None
    content.reviewed_at = timezone.now()
    content.reject_reason = context.notes
    content.save(update_fields=[
        "status",
        "approved_by",
        "reviewed_at",
        "reject_reason",
        "updated_at",
    ])

    _log_action(
        content=content,
        actor=actor,
        action="reject",
        from_status=previous_status,
        to_status=content.status,
        notes=context.notes,
    )

    return content


@transaction.atomic
def publish_content(context: WorkflowContext) -> ContentModelT:
    content = context.content
    actor = context.actor

    if content.status not in {ContentStatus.APPROVED, ContentStatus.PUBLISHED}:
        raise ContentWorkflowError("仅已批准内容可以发布")

    previous_status = content.status
    now = timezone.now()

    content.status = ContentStatus.PUBLISHED
    content.is_published = True
    content.approved_by = content.approved_by or actor
    content.published_at = now
    content.reject_reason = ""
    content.save(update_fields=[
        "status",
        "is_published",
        "approved_by",
        "published_at",
        "reject_reason",
        "updated_at",
    ])

    _log_action(
        content=content,
        actor=actor,
        action="publish",
        from_status=previous_status,
        to_status=content.status,
        notes=context.notes,
    )

    content_type = ContentType.objects.get_for_model(content.__class__)
    event = ContentPublished(
        content_type=f"{content_type.app_label}.{content_type.model}",
        object_id=str(content.pk),
        published_at=now,
        published_by=actor,
    )
    content_published_signal.send(sender=content.__class__, event=event)

    return content


@transaction.atomic
def archive_content(context: WorkflowContext) -> ContentModelT:
    content = context.content
    actor = context.actor

    if content.status != ContentStatus.PUBLISHED:
        raise ContentWorkflowError("仅已发布内容可以归档")

    previous_status = content.status
    content.status = ContentStatus.ARCHIVED
    content.is_published = False
    content.approved_by = content.approved_by
    content.archived_at = timezone.now()
    content.save(update_fields=[
        "status",
        "is_published",
        "archived_at",
        "updated_at",
    ])

    _log_action(
        content=content,
        actor=actor,
        action="archive",
        from_status=previous_status,
        to_status=content.status,
        notes=context.notes,
    )

    content_type = ContentType.objects.get_for_model(content.__class__)
    event = ContentArchived(
        content_type=f"{content_type.app_label}.{content_type.model}",
        object_id=str(content.pk),
        archived_at=content.archived_at,
        archived_by=actor,
        reason=context.notes or None,
    )
    content_archived_signal.send(sender=content.__class__, event=event)

    return content


@transaction.atomic
def contact_info_changed(context: WorkflowContext) -> ContentModelT:
    content = context.content
    actor = context.actor
    previous_status = content.status

    if content.status != ContentStatus.PUBLISHED:
        raise ContentWorkflowError("请先发布联系信息再同步")

    _log_action(
        content=content,
        actor=actor,
        action="contact_sync",
        from_status=previous_status,
        to_status=content.status,
        notes=context.notes,
    )

    event = ContactInfoChanged(
        object_id=str(content.pk),
        changed_at=timezone.now(),
        changed_by=actor,
        fields=list(context.notes.split(',')) if context.notes else [],
    )
    contact_info_changed_signal.send(sender=content.__class__, event=event)

    return content
