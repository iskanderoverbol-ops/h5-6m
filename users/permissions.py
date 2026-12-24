from rest_framework.permissions import SAFE_METHODS, BasePermission

from users.models import User


class IsTeacherOrReadOnly(BasePermission):
    """
    GET/HEAD/OPTIONS: любой авторизованный пользователь.
    POST/PUT/PATCH/DELETE: только role == 'teacher'.
    Аноним не допускается.
    """
    message = "Изменять данные могут только преподаватели."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.role == User.Role.TEACHER