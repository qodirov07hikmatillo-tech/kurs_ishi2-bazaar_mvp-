from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsSellerOrReadOnly(BasePermission):
    """GET/HEAD/OPTIONS hamma uchun ochiq; yozish/o'zgartirish/o'chirish faqat seller yoki staff uchun."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return bool(user.is_staff or getattr(user, "role", None) == "seller")