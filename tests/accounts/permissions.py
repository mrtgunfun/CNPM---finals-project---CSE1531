from rest_framework.permissions import BasePermission
from .models import StaffPermission


class IsAuthenticatedUser(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and getattr(request.user, 'user_id', None))


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and getattr(request.user, 'user_id', None)
            and request.user.role == 'Admin'
        )


class IsStaffOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and getattr(request.user, 'user_id', None)
            and request.user.role in ('Staff', 'Admin')
        )


def check_staff_permission(user, perm_field: str) -> bool:
    if not user or not getattr(user, 'user_id', None):
        return False
    if user.role == 'Admin':
        return True
    if user.role != 'Staff':
        return False
    perms = StaffPermission.objects.filter(user=user).first()
    if not perms:
        return False
    return bool(getattr(perms, perm_field, False))