from rest_framework.permissions import BasePermission

def is_business(BasePermission):
    def has_permission(self, request,view):
        return(
            request.user.is_authenticated and request.user.role == "business"
        )

def is_inspector(BasePermission):
    def has_permission(self, request,view):
        return(
                request.user.is_authenticated and request.user.role == "inspector"
            )

def is_admin(BasePermission):
    def has_permission(self, request,view):
        return(
                request.user.is_authenticated and request.user.role == "admin"
            )