"""Content permissions for workflow actions."""

from rest_framework.permissions import BasePermission


EDITOR_ROLES = {"editor", "superadmin"}
PUBLISHER_ROLES = {"superadmin"}


class IsContentEditor(BasePermission):
    """Allows authenticated editor/superadmin to manage drafts."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role in EDITOR_ROLES)


class IsContentReviewer(BasePermission):
    """Allows reviewer (editor/superadmin) to approve or reject content."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role in EDITOR_ROLES)


class IsContentPublisher(BasePermission):
    """Allows publisher (superadmin) to publish or archive content."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role in PUBLISHER_ROLES)
