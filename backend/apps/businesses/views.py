from rest_framework import viewsets

from apps.accounts.permissions import IsBusiness
from .models import Business
from .serializers import BusinessSerializer


class BusinessViewSet(viewsets.ModelViewSet):
    serializer_class = BusinessSerializer
    permission_classes = [IsBusiness]

    def get_queryset(self):
        
        return Business.objects.filter(owner=self.request.user).order_by("created_at")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)