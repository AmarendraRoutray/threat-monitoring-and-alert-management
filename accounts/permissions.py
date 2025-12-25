from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminPerm(BasePermission):
    """Allows access only to admin users (including superusers)"""
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_admin()
        )


class IsAdminOrReadOnly(BasePermission):
    """
    Admin users have full access.
    Analysts have read-only access.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_admin():
            return True

        return request.method in SAFE_METHODS

    def has_object_permission(self, request, view, obj):
        if request.user.is_admin():
            return True

        return request.method in SAFE_METHODS
